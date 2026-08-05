from __future__ import annotations

import argparse
import csv
import os
from pathlib import Path

import mysql.connector
from dotenv import load_dotenv


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="将清洗后的淘宝用户行为数据导入 MySQL")
    parser.add_argument("--input", type=Path, required=True, help="清洗后的 CSV 文件路径")
    parser.add_argument(
        "--batch-size",
        type=int,
        default=10_000,
        help="每批参数化插入的记录数",
    )
    return parser.parse_args()


def required_env(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"缺少环境变量：{name}")
    return value


def load_data(input_path: Path, batch_size: int) -> int:
    if not input_path.is_file():
        raise FileNotFoundError(f"找不到清洗后的数据文件：{input_path}")
    if batch_size < 1:
        raise ValueError("batch-size 必须大于或等于 1")

    connection = mysql.connector.connect(
        host=required_env("MYSQL_HOST"),
        port=int(required_env("MYSQL_PORT")),
        user=required_env("MYSQL_USER"),
        password=required_env("MYSQL_PASSWORD"),
        database=required_env("MYSQL_DATABASE"),
        autocommit=False,
    )

    try:
        cursor = connection.cursor()
        cursor.execute("TRUNCATE TABLE fact_user_behavior")
        insert_sql = """
            INSERT INTO fact_user_behavior (
                user_id,
                item_id,
                category_id,
                behavior_type,
                event_time,
                event_date,
                event_hour
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        imported_rows = 0
        batch: list[tuple[str, ...]] = []

        with input_path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.reader(source)
            for row in reader:
                if len(row) != 7:
                    raise ValueError(f"清洗后数据字段数量异常，记录位置：{imported_rows + len(batch) + 1}")
                batch.append(tuple(row))
                if len(batch) >= batch_size:
                    cursor.executemany(insert_sql, batch)
                    connection.commit()
                    imported_rows += len(batch)
                    batch.clear()
                    print(f"已导入记录数：{imported_rows}", flush=True)

            if batch:
                cursor.executemany(insert_sql, batch)
                connection.commit()
                imported_rows += len(batch)

        return imported_rows
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def main() -> None:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    args = parse_args()
    imported_rows = load_data(args.input, args.batch_size)
    print(f"成功导入记录数：{imported_rows}")


if __name__ == "__main__":
    main()
