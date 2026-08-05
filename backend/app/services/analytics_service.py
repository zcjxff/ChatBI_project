from __future__ import annotations

from datetime import date

from app.models.schemas import (
    BehaviorDistributionItem,
    BehaviorDistributionResponse,
    CategoryRankingItem,
    CategoryRankingMetric,
    CategoryRankingResponse,
    DailyTrendItem,
    DailyTrendsResponse,
    DatasetResponse,
    HourlyTrendItem,
    HourlyTrendsResponse,
    OverviewResponse,
    UserBucketItem,
    UserSummaryResponse,
)
from app.repositories.analytics_repository import (
    UserBucketStatistics,
    fetch_daily_date_range,
    fetch_daily_trends,
    fetch_category_ranking,
    fetch_dataset_statistics,
    fetch_hourly_trends,
    fetch_overview_statistics,
    fetch_user_summary,
)


DATASET_NAME = "淘宝用户购物行为数据集"
SAMPLE_RATIO = "1%"
BEHAVIOR_DEFINITIONS = (
    ("pv", "浏览", "pv_count"),
    ("fav", "收藏", "fav_count"),
    ("cart", "加购", "cart_count"),
    ("buy", "购买", "buy_count"),
)


def get_dataset_overview() -> DatasetResponse:
    statistics = fetch_dataset_statistics()
    return DatasetResponse(
        dataset_name=DATASET_NAME,
        sample_ratio=SAMPLE_RATIO,
        **statistics,
    )


def get_overview() -> OverviewResponse:
    statistics = fetch_overview_statistics()
    return OverviewResponse(**statistics)


def get_daily_trends(
    start_date: date | None,
    end_date: date | None,
) -> DailyTrendsResponse:
    available_range = fetch_daily_date_range()
    query_start_date = start_date or available_range["start_date"]
    query_end_date = end_date or available_range["end_date"]

    if query_start_date > query_end_date:
        raise ValueError("开始日期不能晚于结束日期")

    if (
        query_start_date < available_range["start_date"]
        or query_end_date > available_range["end_date"]
    ):
        raise ValueError(
            "日期范围必须在 "
            f"{available_range['start_date']} 至 {available_range['end_date']} 之间"
        )

    statistics = fetch_daily_trends(query_start_date, query_end_date)
    return DailyTrendsResponse(
        start_date=query_start_date,
        end_date=query_end_date,
        day_count=len(statistics),
        data=[DailyTrendItem(**item) for item in statistics],
    )


def get_behavior_distribution() -> BehaviorDistributionResponse:
    statistics = fetch_overview_statistics()
    total_events = sum(
        int(statistics[count_field])
        for _, _, count_field in BEHAVIOR_DEFINITIONS
    )

    if total_events == 0:
        raise RuntimeError("行为汇总数据为空，无法计算行为分布")

    data = [
        BehaviorDistributionItem(
            behavior_type=behavior_type,
            behavior_name=behavior_name,
            count=int(statistics[count_field]),
            percentage=round(int(statistics[count_field]) * 100 / total_events, 4),
        )
        for behavior_type, behavior_name, count_field in BEHAVIOR_DEFINITIONS
    ]

    return BehaviorDistributionResponse(
        total_events=total_events,
        data=data,
    )


def get_hourly_trends() -> HourlyTrendsResponse:
    statistics = fetch_hourly_trends()
    return HourlyTrendsResponse(
        hour_count=len(statistics),
        data=[HourlyTrendItem(**item) for item in statistics],
    )


def get_category_ranking(
    metric: CategoryRankingMetric,
    limit: int,
    start_date: date | None,
    end_date: date | None,
) -> CategoryRankingResponse:
    available_range = fetch_daily_date_range()
    query_start_date = start_date or available_range["start_date"]
    query_end_date = end_date or available_range["end_date"]

    if query_start_date > query_end_date:
        raise ValueError("开始日期不能晚于结束日期")

    if (
        query_start_date < available_range["start_date"]
        or query_end_date > available_range["end_date"]
    ):
        raise ValueError(
            "日期范围必须在 "
            f"{available_range['start_date']} 至 {available_range['end_date']} 之间"
        )

    statistics = fetch_category_ranking(
        metric=metric,
        limit=limit,
        start_date=query_start_date,
        end_date=query_end_date,
    )
    data = [
        CategoryRankingItem(rank=rank, **item)
        for rank, item in enumerate(statistics, start=1)
    ]
    return CategoryRankingResponse(
        metric=metric,
        limit=limit,
        start_date=query_start_date,
        end_date=query_end_date,
        result_count=len(data),
        data=data,
    )


def get_user_summary() -> UserSummaryResponse:
    summary, active_day_buckets, purchase_frequency_buckets = fetch_user_summary()
    total_users = summary["total_users"]

    def build_distribution(
        buckets: list[UserBucketStatistics],
    ) -> list[UserBucketItem]:
        return [
            UserBucketItem(
                bucket_code=str(bucket["bucket_code"]),
                bucket_name=str(bucket["bucket_name"]),
                user_count=int(bucket["user_count"]),
                percentage=round(
                    int(bucket["user_count"]) * 100 / total_users,
                    4,
                ),
            )
            for bucket in buckets
        ]

    return UserSummaryResponse(
        **summary,
        active_day_distribution=build_distribution(active_day_buckets),
        purchase_frequency_distribution=build_distribution(
            purchase_frequency_buckets
        ),
    )
