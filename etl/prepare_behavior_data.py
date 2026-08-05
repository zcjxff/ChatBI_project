from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo


SHANGHAI_TZ = ZoneInfo("Asia/Shanghai")
MIN_TIMESTAMP = 1_511_539_200
MAX_TIMESTAMP = 1_512_316_799
VALID_BEHAVIORS = {"pv", "fav", "cart", "buy"}


@dataclass
class PrepareStats:
    total_rows: int = 0
    written_rows: int = 0
    filtered_by_sample: int = 0
    invalid_column_count: int = 0
    invalid_number: int = 0
    invalid_behavior: int = 0
    invalid_timestamp: int = 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="清洗淘宝用户行为数据并按用户进行确定性抽样")
    parser.add_argument("--input", type=Path, required=True, help="原始 UserBehavior.csv 路径")
    parser.add_argument("--output", type=Path, required=True, help="清洗后的 CSV 输出路径")
    parser.add_argument(
        "--sample-modulus",
        type=int,
        default=10,
        help="用户抽样模数，10表示约保留十分之一用户，1表示保留全量",
    )
    parser.add_argument(
        "--sample-remainder",
        type=int,
        default=0,
        help="保留 user_id 对抽样模数取余后的指定余数",
    )
    return parser.parse_args()


def validate_sampling(sample_modulus: int, sample_remainder: int) -> None:
    if sample_modulus < 1:
        raise ValueError("sample-modulus 必须大于或等于 1")
    if not 0 <= sample_remainder < sample_modulus:
        raise ValueError("sample-remainder 必须在 0 到 sample-modulus - 1 之间")


def prepare_file(
    input_path: Path,
    output_path: Path,
    sample_modulus: int,
    sample_remainder: int,
) -> PrepareStats:
    validate_sampling(sample_modulus, sample_remainder)
    if not input_path.is_file():
        raise FileNotFoundError(f"找不到原始数据文件：{input_path}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    stats = PrepareStats()

    with input_path.open("r", encoding="utf-8", newline="") as source, output_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as target:
        reader = csv.reader(source)
        writer = csv.writer(target)

        for row in reader:
            stats.total_rows += 1
            if len(row) != 5:
                stats.invalid_column_count += 1
                continue

            try:
                user_id = int(row[0])
                item_id = int(row[1])
                category_id = int(row[2])
                timestamp = int(row[4])
            except ValueError:
                stats.invalid_number += 1
                continue

            behavior_type = row[3]
            if behavior_type not in VALID_BEHAVIORS:
                stats.invalid_behavior += 1
                continue
            if not MIN_TIMESTAMP <= timestamp <= MAX_TIMESTAMP:
                stats.invalid_timestamp += 1
                continue
            if user_id % sample_modulus != sample_remainder:
                stats.filtered_by_sample += 1
                continue

            event_time = datetime.fromtimestamp(timestamp, tz=SHANGHAI_TZ)
            writer.writerow(
                [
                    user_id,
                    item_id,
                    category_id,
                    behavior_type,
                    event_time.strftime("%Y-%m-%d %H:%M:%S"),
                    event_time.strftime("%Y-%m-%d"),
                    event_time.hour,
                ]
            )
            stats.written_rows += 1

    return stats


def print_stats(stats: PrepareStats) -> None:
    print(f"原始记录数：{stats.total_rows}")
    print(f"输出记录数：{stats.written_rows}")
    print(f"抽样过滤数：{stats.filtered_by_sample}")
    print(f"字段数量异常：{stats.invalid_column_count}")
    print(f"数值字段异常：{stats.invalid_number}")
    print(f"行为类型异常：{stats.invalid_behavior}")
    print(f"时间范围异常：{stats.invalid_timestamp}")


def main() -> None:
    args = parse_args()
    stats = prepare_file(
        input_path=args.input.resolve(),
        output_path=args.output.resolve(),
        sample_modulus=args.sample_modulus,
        sample_remainder=args.sample_remainder,
    )
    print_stats(stats)


if __name__ == "__main__":
    main()

