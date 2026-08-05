from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from time import perf_counter
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
BACKEND_ROOT = PROJECT_ROOT / "backend"
sys.path.insert(0, str(BACKEND_ROOT))

from app.agent.query_executor import serialize_mysql_value  # noqa: E402
from app.agent.sql_validator import validate_sql  # noqa: E402
from app.db.connection import chatbi_mysql_connection  # noqa: E402


DEFAULT_QUESTION_FILE = PROJECT_ROOT / "evaluation" / "standard_questions.json"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "evaluation" / "results"
DEFAULT_API_URL = "http://127.0.0.1:8000/api/chat"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="运行 CommerceLens ChatBI 标准问题集评估"
    )
    parser.add_argument(
        "--questions",
        type=Path,
        default=DEFAULT_QUESTION_FILE,
        help="标准问题集 JSON 文件",
    )
    parser.add_argument(
        "--api-url",
        default=DEFAULT_API_URL,
        help="ChatBI 接口地址",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="评估报告输出目录",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=180.0,
        help="单题 HTTP 超时秒数",
    )
    parser.add_argument(
        "--replay",
        type=Path,
        default=None,
        help="使用已有 JSON 报告中的模型响应重新计分，不再次调用模型",
    )
    return parser.parse_args()


def load_question_set(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text(encoding="utf-8"))
    cases = data["cases"]
    if len(cases) != data["case_count"]:
        raise ValueError("问题集 case_count 与实际题目数量不一致")
    return data


def execute_golden_queries(
    cases: list[dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    golden_results: dict[str, dict[str, Any]] = {}
    with chatbi_mysql_connection() as connection:
        cursor = connection.cursor()
        try:
            for case in cases:
                if case["expected_status"] != "query":
                    continue
                validated = validate_sql(case["golden_sql"])
                cursor.execute(validated.sql)
                if cursor.description is None:
                    raise RuntimeError(f"{case['id']} 的标准 SQL 没有返回结果集")
                columns = [column[0] for column in cursor.description]
                rows = [
                    [serialize_mysql_value(value) for value in row]
                    for row in cursor.fetchall()
                ]
                golden_results[case["id"]] = {
                    "columns": columns,
                    "rows": rows,
                }
        finally:
            cursor.close()
    return golden_results


def call_chat_api(
    api_url: str,
    question: str,
    timeout: float,
) -> tuple[int, dict[str, Any], float]:
    request = Request(
        api_url,
        data=json.dumps({"question": question}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    started_at = perf_counter()
    try:
        with urlopen(request, timeout=timeout) as response:
            status_code = response.status
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        status_code = error.code
        payload = json.loads(error.read().decode("utf-8"))
    elapsed_ms = round((perf_counter() - started_at) * 1000, 3)
    return status_code, payload, elapsed_ms


def values_equal(left: Any, right: Any, tolerance: float) -> bool:
    if isinstance(left, bool) or isinstance(right, bool):
        return left == right
    if isinstance(left, (int, float)) and isinstance(right, (int, float)):
        return math.isclose(
            float(left),
            float(right),
            rel_tol=0.0,
            abs_tol=tolerance,
        )
    return left == right


def rows_equal(
    actual: list[list[Any]],
    expected: list[list[Any]],
    tolerance: float,
) -> bool:
    if len(actual) != len(expected):
        return False
    for actual_row, expected_row in zip(actual, expected, strict=True):
        if len(actual_row) != len(expected_row):
            return False
        if not all(
            values_equal(actual_value, expected_value, tolerance)
            for actual_value, expected_value in zip(
                actual_row,
                expected_row,
                strict=True,
            )
        ):
            return False
    return True


def project_actual_rows(
    actual_columns: list[str],
    actual_rows: list[list[Any]],
    expected_columns: list[str],
) -> list[list[Any]] | None:
    if all(column in actual_columns for column in expected_columns):
        column_indexes = [
            actual_columns.index(column) for column in expected_columns
        ]
        return [
            [row[column_index] for column_index in column_indexes]
            for row in actual_rows
        ]
    if all(len(row) == len(expected_columns) for row in actual_rows):
        return actual_rows
    return None


def compare_result(
    case: dict[str, Any],
    actual_payload: dict[str, Any],
    golden_result: dict[str, Any],
    tolerance: float,
) -> tuple[bool, str]:
    comparison = case["comparison"]
    actual_rows = actual_payload["rows"]
    expected_rows = golden_result["rows"]

    if comparison == "scalar":
        if (
            len(actual_rows) != 1
            or len(actual_rows[0]) != 1
            or len(expected_rows) != 1
            or len(expected_rows[0]) != 1
        ):
            return False, "标量结果的行列数量不一致"
        matched = values_equal(
            actual_rows[0][0],
            expected_rows[0][0],
            tolerance,
        )
        return matched, "标量一致" if matched else "标量值不一致"

    projected_rows = project_actual_rows(
        actual_payload["columns"],
        actual_rows,
        golden_result["columns"],
    )
    if projected_rows is None:
        return False, "结果列数与标准答案不一致"

    matched = rows_equal(projected_rows, expected_rows, tolerance)
    return matched, "结果集一致" if matched else "结果集内容或顺序不一致"


def percentile(values: list[float], ratio: float) -> float:
    ordered = sorted(values)
    index = max(0, math.ceil(len(ordered) * ratio) - 1)
    return round(ordered[index], 3)


def percentage(numerator: int, denominator: int) -> float:
    if denominator <= 0:
        raise ValueError("比例分母必须大于0")
    return round(numerator * 100 / denominator, 2)


def evaluate_cases(
    question_set: dict[str, Any],
    golden_results: dict[str, dict[str, Any]],
    api_url: str,
    timeout: float,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    cases = question_set["cases"]
    tolerance = float(
        question_set["comparison_defaults"]["numeric_tolerance"]
    )
    details: list[dict[str, Any]] = []

    for index, case in enumerate(cases, start=1):
        print(f"[{index:02d}/{len(cases)}] {case['id']} {case['question']}", flush=True)
        http_status, payload, elapsed_ms = call_chat_api(
            api_url=api_url,
            question=case["question"],
            timeout=timeout,
        )
        actual_status = payload.get("status")
        expected_actual_status = (
            "success" if case["expected_status"] == "query" else "unsupported"
        )
        status_correct = actual_status == expected_actual_status
        execution_success = (
            actual_status == "success"
            if case["expected_status"] == "query"
            else None
        )
        result_correct: bool | None = None
        result_message = "不适用"
        table_match: bool | None = None

        if case["expected_status"] == "query" and actual_status == "success":
            result_correct, result_message = compare_result(
                case,
                payload,
                golden_results[case["id"]],
                tolerance,
            )
            table_match = set(payload["tables"]) == set(case["expected_tables"])

        detail = {
            "id": case["id"],
            "category": case["category"],
            "difficulty": case["difficulty"],
            "question": case["question"],
            "expected_status": case["expected_status"],
            "actual_status": actual_status,
            "http_status": http_status,
            "status_correct": status_correct,
            "execution_success": execution_success,
            "result_correct": result_correct,
            "result_message": result_message,
            "table_match": table_match,
            "elapsed_ms": elapsed_ms,
            "query_elapsed_ms": payload.get("query_elapsed_ms"),
            "error_type": payload.get("error_type"),
            "message": payload.get("message"),
            "explanation": payload.get("explanation"),
            "answer": payload.get("answer"),
            "sql": payload.get("sql"),
            "tables": payload.get("tables", []),
            "columns": payload.get("columns", []),
            "rows": payload.get("rows", []),
            "provider": payload.get("provider"),
            "model": payload.get("model"),
            "prompt_tokens": payload.get("prompt_tokens"),
            "completion_tokens": payload.get("completion_tokens"),
            "interpretation_prompt_tokens": payload.get(
                "interpretation_prompt_tokens"
            ),
            "interpretation_completion_tokens": payload.get(
                "interpretation_completion_tokens"
            ),
        }
        details.append(detail)
        print(
            "    "
            f"status={actual_status} status_correct={status_correct} "
            f"result_correct={result_correct} elapsed_ms={elapsed_ms}",
            flush=True,
        )

    return details, calculate_metrics(details)


def calculate_metrics(details: list[dict[str, Any]]) -> dict[str, Any]:
    supported = [
        detail for detail in details if detail["expected_status"] == "query"
    ]
    unsupported = [
        detail
        for detail in details
        if detail["expected_status"] == "unsupported"
    ]
    successful = [
        detail for detail in supported if detail["execution_success"] is True
    ]
    latencies = [float(detail["elapsed_ms"]) for detail in details]
    query_latencies = [
        float(detail["query_elapsed_ms"])
        for detail in successful
        if detail["query_elapsed_ms"] is not None
    ]
    table_matches = [
        detail for detail in successful if detail["table_match"] is True
    ]
    correct_results = [
        detail for detail in supported if detail["result_correct"] is True
    ]

    return {
        "total_cases": len(details),
        "supported_cases": len(supported),
        "unsupported_cases": len(unsupported),
        "status_correct_cases": sum(
            detail["status_correct"] is True for detail in details
        ),
        "status_recognition_accuracy": percentage(
            sum(detail["status_correct"] is True for detail in details),
            len(details),
        ),
        "sql_execution_success_cases": len(successful),
        "sql_execution_success_rate": percentage(
            len(successful),
            len(supported),
        ),
        "result_correct_cases": len(correct_results),
        "result_accuracy": percentage(
            len(correct_results),
            len(supported),
        ),
        "unsupported_correct_cases": sum(
            detail["status_correct"] is True for detail in unsupported
        ),
        "unsupported_rejection_rate": percentage(
            sum(detail["status_correct"] is True for detail in unsupported),
            len(unsupported),
        ),
        "table_match_cases": len(table_matches),
        "table_selection_accuracy": percentage(
            len(table_matches),
            len(supported),
        ),
        "average_response_ms": round(statistics.fmean(latencies), 3),
        "median_response_ms": round(statistics.median(latencies), 3),
        "p95_response_ms": percentile(latencies, 0.95),
        "average_query_ms": (
            round(statistics.fmean(query_latencies), 3)
            if query_latencies
            else None
        ),
    }


def rescore_details(
    question_set: dict[str, Any],
    golden_results: dict[str, dict[str, Any]],
    previous_details: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    cases_by_id = {case["id"]: case for case in question_set["cases"]}
    tolerance = float(
        question_set["comparison_defaults"]["numeric_tolerance"]
    )
    rescored = []

    for previous in previous_details:
        case = cases_by_id[previous["id"]]
        detail = dict(previous)
        actual_status = detail["actual_status"]
        expected_actual_status = (
            "success" if case["expected_status"] == "query" else "unsupported"
        )
        detail["status_correct"] = actual_status == expected_actual_status
        detail["execution_success"] = (
            actual_status == "success"
            if case["expected_status"] == "query"
            else None
        )
        detail["result_correct"] = None
        detail["result_message"] = "不适用"
        detail["table_match"] = None

        if case["expected_status"] == "query" and actual_status == "success":
            detail["result_correct"], detail["result_message"] = compare_result(
                case,
                detail,
                golden_results[case["id"]],
                tolerance,
            )
            detail["table_match"] = set(detail["tables"]) == set(
                case["expected_tables"]
            )
        rescored.append(detail)

    return rescored


def category_metrics(details: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for detail in details:
        grouped[detail["category"]].append(detail)

    rows = []
    for category, items in grouped.items():
        supported = [
            item for item in items if item["expected_status"] == "query"
        ]
        rows.append(
            {
                "category": category,
                "case_count": len(items),
                "status_accuracy": percentage(
                    sum(item["status_correct"] is True for item in items),
                    len(items),
                ),
                "result_accuracy": (
                    percentage(
                        sum(item["result_correct"] is True for item in supported),
                        len(supported),
                    )
                    if supported
                    else None
                ),
                "average_response_ms": round(
                    statistics.fmean(
                        float(item["elapsed_ms"]) for item in items
                    ),
                    3,
                ),
            }
        )
    return rows


def assessment_for(metrics: dict[str, Any]) -> str:
    if (
        metrics["status_recognition_accuracy"] == 100
        and metrics["sql_execution_success_rate"] == 100
        and metrics["result_accuracy"] == 100
    ):
        return "Ready to share"
    if (
        metrics["status_recognition_accuracy"] >= 90
        and metrics["sql_execution_success_rate"] >= 90
        and metrics["unsupported_rejection_rate"] == 100
    ):
        return "Share with caveats"
    return "Needs revision"


def render_markdown(report: dict[str, Any]) -> str:
    metrics = report["metrics"]
    lines = [
        "# CommerceLens ChatBI 效果评估报告",
        "",
        f"- 评估时间：{report['evaluated_at']}",
        f"- 模型：{report['model'] or '未返回'}",
        f"- 数据范围：{report['dataset']}，{report['date_range']['start']} 至 {report['date_range']['end']}",
        f"- 总体判断：{report['assessment']}",
        "",
        "## 核心指标",
        "",
        "| 指标 | 结果 |",
        "|---|---:|",
        f"| 状态识别正确率 | {metrics['status_correct_cases']}/{metrics['total_cases']}（{metrics['status_recognition_accuracy']:.2f}%） |",
        f"| SQL 执行成功率 | {metrics['sql_execution_success_cases']}/{metrics['supported_cases']}（{metrics['sql_execution_success_rate']:.2f}%） |",
        f"| 查询结果正确率 | {metrics['result_correct_cases']}/{metrics['supported_cases']}（{metrics['result_accuracy']:.2f}%） |",
        f"| 超范围问题拒绝率 | {metrics['unsupported_correct_cases']}/{metrics['unsupported_cases']}（{metrics['unsupported_rejection_rate']:.2f}%） |",
        f"| 数据表选择准确率 | {metrics['table_match_cases']}/{metrics['supported_cases']}（{metrics['table_selection_accuracy']:.2f}%） |",
        f"| 平均端到端响应时间 | {metrics['average_response_ms']:.3f} ms |",
        f"| 响应时间中位数 | {metrics['median_response_ms']:.3f} ms |",
        f"| P95 响应时间 | {metrics['p95_response_ms']:.3f} ms |",
        f"| 平均 MySQL 查询时间 | {metrics['average_query_ms'] if metrics['average_query_ms'] is not None else '无成功查询'} ms |",
        "",
        "## 分类结果",
        "",
        "| 类型 | 题数 | 状态正确率 | 结果正确率 | 平均响应时间 |",
        "|---|---:|---:|---:|---:|",
    ]

    for item in report["category_metrics"]:
        result_accuracy = (
            f"{item['result_accuracy']:.2f}%"
            if item["result_accuracy"] is not None
            else "不适用"
        )
        lines.append(
            f"| {item['category']} | {item['case_count']} | "
            f"{item['status_accuracy']:.2f}% | {result_accuracy} | "
            f"{item['average_response_ms']:.3f} ms |"
        )

    failed = [
        detail
        for detail in report["details"]
        if not detail["status_correct"]
        or detail["result_correct"] is False
        or detail["table_match"] is False
    ]
    lines.extend(["", "## 未通过明细", ""])
    if not failed:
        lines.append("- 无。")
    else:
        for detail in failed:
            lines.extend(
                [
                    f"### {detail['id']} · {detail['question']}",
                    "",
                    f"- 预期状态：{detail['expected_status']}",
                    f"- 实际状态：{detail['actual_status']}",
                    f"- 结果判断：{detail['result_message']}",
                    f"- 错误类型：{detail['error_type'] or '无'}",
                    f"- 生成 SQL：`{detail['sql'] or '无'}`",
                    "",
                ]
            )

    lines.extend(
        [
            "## 方法与限制",
            "",
            "- 每个问题在本次报告中只运行一次，结果会受大模型随机性和网络状态影响。",
            "- 结果正确率通过模型 SQL结果与标准 SQL结果比较，不要求 SQL 文本完全一致。",
            "- 标量允许 0.0001 的绝对误差；结果集按标准列和题目要求的顺序比较。",
            "- 指标只适用于淘宝公开数据的 1% 用户样本和九天观察窗口。",
            "- 购买次数是购买行为事件数，不等同于订单数。",
            "",
        ]
    )
    return "\n".join(lines)


def save_report(
    question_set: dict[str, Any],
    details: list[dict[str, Any]],
    metrics: dict[str, Any],
    output_dir: Path,
    api_url: str,
) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    evaluated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    report = {
        "report_version": "1.0.0",
        "evaluated_at": evaluated_at,
        "api_url": api_url,
        "dataset": question_set["dataset"],
        "date_range": question_set["date_range"],
        "model": next(
            (
                detail["model"]
                for detail in details
                if detail["model"] is not None
            ),
            None,
        ),
        "assessment": assessment_for(metrics),
        "metrics": metrics,
        "category_metrics": category_metrics(details),
        "details": details,
    }
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"evaluation_{timestamp}.json"
    markdown_path = output_dir / f"evaluation_{timestamp}.md"
    json_content = json.dumps(report, ensure_ascii=False, indent=2)
    markdown_content = render_markdown(report)
    json_path.write_text(json_content, encoding="utf-8")
    markdown_path.write_text(markdown_content, encoding="utf-8")
    (output_dir / "latest.json").write_text(json_content, encoding="utf-8")
    (output_dir / "latest.md").write_text(markdown_content, encoding="utf-8")
    return json_path, markdown_path


def main() -> None:
    args = parse_args()
    question_set = load_question_set(args.questions)
    print("正在执行标准 SQL 生成真值结果", flush=True)
    golden_results = execute_golden_queries(question_set["cases"])
    print(f"已生成 {len(golden_results)} 个真值结果", flush=True)
    if args.replay is None:
        details, metrics = evaluate_cases(
            question_set=question_set,
            golden_results=golden_results,
            api_url=args.api_url,
            timeout=args.timeout,
        )
    else:
        previous_report = json.loads(args.replay.read_text(encoding="utf-8"))
        details = rescore_details(
            question_set=question_set,
            golden_results=golden_results,
            previous_details=previous_report["details"],
        )
        metrics = calculate_metrics(details)
    json_path, markdown_path = save_report(
        question_set=question_set,
        details=details,
        metrics=metrics,
        output_dir=args.output_dir,
        api_url=args.api_url,
    )
    print("", flush=True)
    print(json.dumps(metrics, ensure_ascii=False, indent=2), flush=True)
    print(f"JSON 报告：{json_path}", flush=True)
    print(f"Markdown 报告：{markdown_path}", flush=True)


if __name__ == "__main__":
    main()
