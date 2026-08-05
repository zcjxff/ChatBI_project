from __future__ import annotations

from dataclasses import dataclass

from sqlglot import exp, parse
from sqlglot.errors import ParseError

from app.agent.semantic_context import ALLOWED_TABLES


MAX_QUERY_ROWS = 200
BLOCKED_FUNCTIONS = frozenset({"BENCHMARK", "LOAD_FILE", "SLEEP"})


class SQLValidationError(ValueError):
    """表示 ChatBI SQL 不满足只读安全规则。"""


@dataclass(frozen=True)
class ValidatedSQL:
    sql: str
    tables: tuple[str, ...]
    row_limit: int


def validate_sql(sql: str) -> ValidatedSQL:
    if not sql.strip():
        raise SQLValidationError("SQL 不能为空")

    try:
        statements = [statement for statement in parse(sql, read="mysql") if statement]
    except ParseError as exc:
        raise SQLValidationError("SQL 语法无法解析") from exc

    if len(statements) != 1:
        raise SQLValidationError("只允许执行单条 SQL")

    statement = statements[0]
    if not isinstance(statement, exp.Query):
        raise SQLValidationError("只允许 SELECT 或 WITH ... SELECT 查询")

    if statement.find(exp.Into):
        raise SQLValidationError("禁止使用 SELECT INTO")

    if statement.find(exp.Lock):
        raise SQLValidationError("禁止使用锁定读取")

    for function in statement.find_all(exp.Anonymous):
        if function.name.upper() in BLOCKED_FUNCTIONS:
            raise SQLValidationError(f"禁止使用函数：{function.name.upper()}")

    cte_names = {
        cte.alias_or_name.lower()
        for cte in statement.find_all(exp.CTE)
        if cte.alias_or_name
    }
    tables = []
    for table in statement.find_all(exp.Table):
        table_name = table.name.lower()
        database_name = table.db.lower() if table.db else ""
        if not database_name and table_name in cte_names:
            continue
        if database_name and database_name != "commerce_lens":
            raise SQLValidationError("禁止访问 commerce_lens 之外的数据库")
        if table_name not in ALLOWED_TABLES:
            raise SQLValidationError(f"禁止访问非白名单表：{table_name}")
        tables.append(table_name)

    if not tables:
        raise SQLValidationError("查询必须访问至少一张白名单表")

    limit_expression = statement.args.get("limit")
    row_limit = MAX_QUERY_ROWS
    if limit_expression is not None:
        limit_value = limit_expression.expression
        if not isinstance(limit_value, exp.Literal) or not limit_value.is_int:
            raise SQLValidationError("LIMIT 必须是固定正整数")
        requested_limit = int(limit_value.this)
        if requested_limit <= 0:
            raise SQLValidationError("LIMIT 必须大于0")
        row_limit = min(requested_limit, MAX_QUERY_ROWS)

    normalized_statement = statement.limit(row_limit)
    return ValidatedSQL(
        sql=normalized_statement.sql(dialect="mysql"),
        tables=tuple(sorted(set(tables))),
        row_limit=row_limit,
    )
