from __future__ import annotations

from datetime import date, datetime
from typing import TypedDict

from app.db.connection import mysql_connection


class DatasetStatistics(TypedDict):
    record_count: int
    user_count: int
    item_count: int
    category_count: int
    start_time: datetime
    end_time: datetime


class OverviewStatistics(TypedDict):
    pv_count: int
    fav_count: int
    cart_count: int
    buy_count: int
    active_users: int
    purchase_users: int
    purchase_user_rate: float


class DailyDateRange(TypedDict):
    start_date: date
    end_date: date


class DailyTrendStatistics(TypedDict):
    event_date: date
    total_events: int
    pv_count: int
    fav_count: int
    cart_count: int
    buy_count: int
    active_users: int
    purchase_users: int
    purchase_user_rate: float


class HourlyTrendStatistics(TypedDict):
    event_hour: int
    total_events: int
    pv_count: int
    fav_count: int
    cart_count: int
    buy_count: int
    active_users: int


class CategoryRankingStatistics(TypedDict):
    category_id: int
    pv_count: int
    fav_count: int
    cart_count: int
    buy_count: int
    view_users: int
    purchase_users: int
    purchase_user_rate: float | None


class UserSummaryStatistics(TypedDict):
    total_users: int
    purchase_users: int
    non_purchase_users: int
    purchase_user_rate: float
    avg_active_days: float
    avg_pv_count: float
    avg_fav_count: float
    avg_cart_count: float
    avg_buy_count: float


class UserBucketStatistics(TypedDict):
    bucket_code: str
    bucket_name: str
    user_count: int


DATASET_STATISTICS_SQL = """
SELECT
    COUNT(*) AS record_count,
    COUNT(DISTINCT user_id) AS user_count,
    COUNT(DISTINCT item_id) AS item_count,
    COUNT(DISTINCT category_id) AS category_count,
    MIN(event_time) AS start_time,
    MAX(event_time) AS end_time
FROM fact_user_behavior
"""

OVERVIEW_STATISTICS_SQL = """
SELECT
    SUM(pv_count) AS pv_count,
    SUM(fav_count) AS fav_count,
    SUM(cart_count) AS cart_count,
    SUM(buy_count) AS buy_count,
    COUNT(*) AS active_users,
    SUM(has_purchase) AS purchase_users,
    ROUND(SUM(has_purchase) * 100.0 / COUNT(*), 4) AS purchase_user_rate
FROM agg_user_profile
"""

DAILY_DATE_RANGE_SQL = """
SELECT
    MIN(event_date) AS start_date,
    MAX(event_date) AS end_date
FROM agg_daily_behavior
"""

DAILY_TRENDS_SQL = """
SELECT
    event_date,
    total_events,
    pv_count,
    fav_count,
    cart_count,
    buy_count,
    active_users,
    purchase_users,
    purchase_user_rate
FROM agg_daily_behavior
WHERE event_date BETWEEN %s AND %s
ORDER BY event_date
"""

HOURLY_BEHAVIOR_SQL = """
SELECT
    event_hour,
    SUM(pv_count) AS pv_count,
    SUM(fav_count) AS fav_count,
    SUM(cart_count) AS cart_count,
    SUM(buy_count) AS buy_count
FROM agg_hourly_behavior
GROUP BY event_hour
ORDER BY event_hour
"""

HOURLY_ACTIVE_USERS_SQL = """
SELECT
    event_hour,
    COUNT(DISTINCT user_id) AS active_users
FROM fact_user_behavior
GROUP BY event_hour
ORDER BY event_hour
"""

CATEGORY_RANKING_COLUMNS = {
    "pv_count": "pv_count",
    "cart_count": "cart_count",
    "buy_count": "buy_count",
    "purchase_users": "purchase_users",
}

CATEGORY_RANKING_SQL = """
SELECT
    category_id,
    SUM(behavior_type = 'pv') AS pv_count,
    SUM(behavior_type = 'fav') AS fav_count,
    SUM(behavior_type = 'cart') AS cart_count,
    SUM(behavior_type = 'buy') AS buy_count,
    COUNT(DISTINCT CASE WHEN behavior_type = 'pv' THEN user_id END) AS view_users,
    COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END) AS purchase_users,
    ROUND(
        COUNT(DISTINCT CASE WHEN behavior_type = 'buy' THEN user_id END)
        * 100.0
        / NULLIF(
            COUNT(DISTINCT CASE WHEN behavior_type = 'pv' THEN user_id END),
            0
        ),
        4
    ) AS purchase_user_rate
FROM fact_user_behavior
WHERE event_date BETWEEN %s AND %s
GROUP BY category_id
ORDER BY {order_column} DESC, category_id ASC
LIMIT %s
"""

USER_SUMMARY_SQL = """
SELECT
    COUNT(*) AS total_users,
    SUM(has_purchase) AS purchase_users,
    COUNT(*) - SUM(has_purchase) AS non_purchase_users,
    ROUND(SUM(has_purchase) * 100.0 / COUNT(*), 4) AS purchase_user_rate,
    ROUND(AVG(active_days), 4) AS avg_active_days,
    ROUND(AVG(pv_count), 4) AS avg_pv_count,
    ROUND(AVG(fav_count), 4) AS avg_fav_count,
    ROUND(AVG(cart_count), 4) AS avg_cart_count,
    ROUND(AVG(buy_count), 4) AS avg_buy_count
FROM agg_user_profile
"""

ACTIVE_DAY_DISTRIBUTION_SQL = """
SELECT
    CASE
        WHEN active_days = 1 THEN '1_day'
        WHEN active_days BETWEEN 2 AND 3 THEN '2_3_days'
        WHEN active_days BETWEEN 4 AND 6 THEN '4_6_days'
        ELSE '7_9_days'
    END AS bucket_code,
    CASE
        WHEN active_days = 1 THEN '1天'
        WHEN active_days BETWEEN 2 AND 3 THEN '2-3天'
        WHEN active_days BETWEEN 4 AND 6 THEN '4-6天'
        ELSE '7-9天'
    END AS bucket_name,
    COUNT(*) AS user_count
FROM agg_user_profile
GROUP BY bucket_code, bucket_name
ORDER BY FIELD(bucket_code, '1_day', '2_3_days', '4_6_days', '7_9_days')
"""

PURCHASE_FREQUENCY_DISTRIBUTION_SQL = """
SELECT
    CASE
        WHEN buy_count = 0 THEN '0_times'
        WHEN buy_count = 1 THEN '1_time'
        WHEN buy_count BETWEEN 2 AND 3 THEN '2_3_times'
        WHEN buy_count BETWEEN 4 AND 9 THEN '4_9_times'
        ELSE '10_plus_times'
    END AS bucket_code,
    CASE
        WHEN buy_count = 0 THEN '0次'
        WHEN buy_count = 1 THEN '1次'
        WHEN buy_count BETWEEN 2 AND 3 THEN '2-3次'
        WHEN buy_count BETWEEN 4 AND 9 THEN '4-9次'
        ELSE '10次及以上'
    END AS bucket_name,
    COUNT(*) AS user_count
FROM agg_user_profile
GROUP BY bucket_code, bucket_name
ORDER BY FIELD(
    bucket_code,
    '0_times',
    '1_time',
    '2_3_times',
    '4_9_times',
    '10_plus_times'
)
"""


def fetch_dataset_statistics() -> DatasetStatistics:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(DATASET_STATISTICS_SQL)
            row = cursor.fetchone()
        finally:
            cursor.close()

    if row is None or row["start_time"] is None or row["end_time"] is None:
        raise RuntimeError("事实表中没有可用于统计的行为数据")

    return DatasetStatistics(
        record_count=int(row["record_count"]),
        user_count=int(row["user_count"]),
        item_count=int(row["item_count"]),
        category_count=int(row["category_count"]),
        start_time=row["start_time"],
        end_time=row["end_time"],
    )


def fetch_overview_statistics() -> OverviewStatistics:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(OVERVIEW_STATISTICS_SQL)
            row = cursor.fetchone()
        finally:
            cursor.close()

    if row is None or int(row["active_users"]) == 0:
        raise RuntimeError("用户画像汇总表中没有可用于统计的数据")

    return OverviewStatistics(
        pv_count=int(row["pv_count"]),
        fav_count=int(row["fav_count"]),
        cart_count=int(row["cart_count"]),
        buy_count=int(row["buy_count"]),
        active_users=int(row["active_users"]),
        purchase_users=int(row["purchase_users"]),
        purchase_user_rate=float(row["purchase_user_rate"]),
    )


def fetch_daily_date_range() -> DailyDateRange:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(DAILY_DATE_RANGE_SQL)
            row = cursor.fetchone()
        finally:
            cursor.close()

    if row is None or row["start_date"] is None or row["end_date"] is None:
        raise RuntimeError("每日行为汇总表中没有可用于统计的数据")

    return DailyDateRange(
        start_date=row["start_date"],
        end_date=row["end_date"],
    )


def fetch_daily_trends(
    start_date: date,
    end_date: date,
) -> list[DailyTrendStatistics]:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(DAILY_TRENDS_SQL, (start_date, end_date))
            rows = cursor.fetchall()
        finally:
            cursor.close()

    return [
        DailyTrendStatistics(
            event_date=row["event_date"],
            total_events=int(row["total_events"]),
            pv_count=int(row["pv_count"]),
            fav_count=int(row["fav_count"]),
            cart_count=int(row["cart_count"]),
            buy_count=int(row["buy_count"]),
            active_users=int(row["active_users"]),
            purchase_users=int(row["purchase_users"]),
            purchase_user_rate=float(row["purchase_user_rate"]),
        )
        for row in rows
    ]


def fetch_hourly_trends() -> list[HourlyTrendStatistics]:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(HOURLY_BEHAVIOR_SQL)
            behavior_rows = cursor.fetchall()
            cursor.execute(HOURLY_ACTIVE_USERS_SQL)
            active_user_rows = cursor.fetchall()
        finally:
            cursor.close()

    active_users_by_hour = {
        int(row["event_hour"]): int(row["active_users"])
        for row in active_user_rows
    }

    if not behavior_rows or set(active_users_by_hour) != {
        int(row["event_hour"]) for row in behavior_rows
    }:
        raise RuntimeError("小时行为汇总与活跃用户统计不完整")

    statistics = []
    for row in behavior_rows:
        event_hour = int(row["event_hour"])
        pv_count = int(row["pv_count"])
        fav_count = int(row["fav_count"])
        cart_count = int(row["cart_count"])
        buy_count = int(row["buy_count"])
        statistics.append(
            HourlyTrendStatistics(
                event_hour=event_hour,
                total_events=pv_count + fav_count + cart_count + buy_count,
                pv_count=pv_count,
                fav_count=fav_count,
                cart_count=cart_count,
                buy_count=buy_count,
                active_users=active_users_by_hour[event_hour],
            )
        )

    return statistics


def fetch_category_ranking(
    metric: str,
    limit: int,
    start_date: date,
    end_date: date,
) -> list[CategoryRankingStatistics]:
    if metric not in CATEGORY_RANKING_COLUMNS:
        raise ValueError("不支持的品类排名指标")

    sql = CATEGORY_RANKING_SQL.format(
        order_column=CATEGORY_RANKING_COLUMNS[metric]
    )
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(sql, (start_date, end_date, limit))
            rows = cursor.fetchall()
        finally:
            cursor.close()

    return [
        CategoryRankingStatistics(
            category_id=int(row["category_id"]),
            pv_count=int(row["pv_count"]),
            fav_count=int(row["fav_count"]),
            cart_count=int(row["cart_count"]),
            buy_count=int(row["buy_count"]),
            view_users=int(row["view_users"]),
            purchase_users=int(row["purchase_users"]),
            purchase_user_rate=(
                float(row["purchase_user_rate"])
                if row["purchase_user_rate"] is not None
                else None
            ),
        )
        for row in rows
    ]


def fetch_user_summary() -> tuple[
    UserSummaryStatistics,
    list[UserBucketStatistics],
    list[UserBucketStatistics],
]:
    with mysql_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(USER_SUMMARY_SQL)
            summary_row = cursor.fetchone()
            cursor.execute(ACTIVE_DAY_DISTRIBUTION_SQL)
            active_day_rows = cursor.fetchall()
            cursor.execute(PURCHASE_FREQUENCY_DISTRIBUTION_SQL)
            purchase_frequency_rows = cursor.fetchall()
        finally:
            cursor.close()

    if summary_row is None or int(summary_row["total_users"]) == 0:
        raise RuntimeError("用户画像汇总表中没有可用于统计的数据")

    summary = UserSummaryStatistics(
        total_users=int(summary_row["total_users"]),
        purchase_users=int(summary_row["purchase_users"]),
        non_purchase_users=int(summary_row["non_purchase_users"]),
        purchase_user_rate=float(summary_row["purchase_user_rate"]),
        avg_active_days=float(summary_row["avg_active_days"]),
        avg_pv_count=float(summary_row["avg_pv_count"]),
        avg_fav_count=float(summary_row["avg_fav_count"]),
        avg_cart_count=float(summary_row["avg_cart_count"]),
        avg_buy_count=float(summary_row["avg_buy_count"]),
    )

    def convert_buckets(rows: list[dict]) -> list[UserBucketStatistics]:
        return [
            UserBucketStatistics(
                bucket_code=str(row["bucket_code"]),
                bucket_name=str(row["bucket_name"]),
                user_count=int(row["user_count"]),
            )
            for row in rows
        ]

    return (
        summary,
        convert_buckets(active_day_rows),
        convert_buckets(purchase_frequency_rows),
    )
