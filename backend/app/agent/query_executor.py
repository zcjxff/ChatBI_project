from __future__ import annotations

import logging
from datetime import date, datetime, time
from decimal import Decimal
from time import perf_counter
from typing import TypeAlias

import mysql.connector
from pydantic import BaseModel

from app.agent.sql_validator import ValidatedSQL
from app.db.connection import chatbi_mysql_connection


logger = logging.getLogger(__name__)

JSONScalar: TypeAlias = str | int | float | bool | None
QUERY_TIMEOUT_ERROR_CODES = frozenset({3024})
PERMISSION_ERROR_CODES = frozenset({1044, 1045, 1142, 1143})
INVALID_QUERY_ERROR_CODES = frozenset({1054, 1064, 1146})
CONNECTION_ERROR_CODES = frozenset({2002, 2003, 2006, 2013})


class QueryExecutionError(RuntimeError):
    """表示只读查询执行失败。"""

    def __init__(
        self,
        error_type: str,
        message: str,
        mysql_errno: int | None,
        elapsed_ms: float,
    ) -> None:
        super().__init__(message)
        self.error_type = error_type
        self.mysql_errno = mysql_errno
        self.elapsed_ms = elapsed_ms


class QueryExecutionResult(BaseModel):
    sql: str
    tables: list[str]
    columns: list[str]
    rows: list[list[JSONScalar]]
    row_count: int
    row_limit: int
    elapsed_ms: float


def serialize_mysql_value(value: object) -> JSONScalar:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, (datetime, date, time)):
        return value.isoformat()
    raise QueryExecutionError(
        error_type="serialization_error",
        message=f"查询结果包含不支持的类型：{type(value).__name__}",
        mysql_errno=None,
        elapsed_ms=0.0,
    )


def classify_mysql_error(error: mysql.connector.Error) -> str:
    if error.errno in QUERY_TIMEOUT_ERROR_CODES:
        return "timeout"
    if error.errno in PERMISSION_ERROR_CODES:
        return "permission_denied"
    if error.errno in INVALID_QUERY_ERROR_CODES:
        return "invalid_query"
    if error.errno in CONNECTION_ERROR_CODES:
        return "connection_error"
    return "database_error"


def execute_validated_query(validated_sql: ValidatedSQL) -> QueryExecutionResult:
    if not isinstance(validated_sql, ValidatedSQL):
        raise TypeError("查询执行器只接受 ValidatedSQL")

    started_at = perf_counter()
    try:
        with chatbi_mysql_connection() as connection:
            cursor = connection.cursor()
            try:
                cursor.execute(validated_sql.sql)
                if not cursor.with_rows or cursor.description is None:
                    raise QueryExecutionError(
                        error_type="invalid_result",
                        message="只读查询没有返回结果集",
                        mysql_errno=None,
                        elapsed_ms=round((perf_counter() - started_at) * 1000, 3),
                    )
                columns = [column[0] for column in cursor.description]
                raw_rows = cursor.fetchall()
            finally:
                cursor.close()
    except mysql.connector.Error as exc:
        elapsed_ms = round((perf_counter() - started_at) * 1000, 3)
        error_type = classify_mysql_error(exc)
        logger.warning(
            "ChatBI 查询失败 error_type=%s mysql_errno=%s elapsed_ms=%s tables=%s",
            error_type,
            exc.errno,
            elapsed_ms,
            ",".join(validated_sql.tables),
        )
        raise QueryExecutionError(
            error_type=error_type,
            message="ChatBI 只读查询执行失败",
            mysql_errno=exc.errno,
            elapsed_ms=elapsed_ms,
        ) from exc

    rows = [
        [serialize_mysql_value(value) for value in row]
        for row in raw_rows
    ]
    return QueryExecutionResult(
        sql=validated_sql.sql,
        tables=list(validated_sql.tables),
        columns=columns,
        rows=rows,
        row_count=len(rows),
        row_limit=validated_sql.row_limit,
        elapsed_ms=round((perf_counter() - started_at) * 1000, 3),
    )
