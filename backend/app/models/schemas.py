from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field


CategoryRankingMetric = Literal[
    "pv_count",
    "cart_count",
    "buy_count",
    "purchase_users",
]


class DatasetResponse(BaseModel):
    dataset_name: str = Field(description="数据集名称")
    sample_ratio: str = Field(description="当前用户级样本比例")
    record_count: int = Field(description="事实表行为记录数")
    user_count: int = Field(description="去重用户数")
    item_count: int = Field(description="去重商品数")
    category_count: int = Field(description="去重品类数")
    start_time: datetime = Field(description="最早行为时间")
    end_time: datetime = Field(description="最晚行为时间")


class OverviewResponse(BaseModel):
    pv_count: int = Field(description="浏览行为次数")
    fav_count: int = Field(description="收藏行为次数")
    cart_count: int = Field(description="加购行为次数")
    buy_count: int = Field(description="购买行为次数，不等同于订单数")
    active_users: int = Field(description="观察周期内的活跃用户数")
    purchase_users: int = Field(description="观察周期内至少购买一次的用户数")
    purchase_user_rate: float = Field(
        description="观察周期购买用户数占活跃用户数的百分比"
    )


class DailyTrendItem(BaseModel):
    event_date: date = Field(description="统计日期")
    total_events: int = Field(description="当日全部行为次数")
    pv_count: int = Field(description="当日浏览行为次数")
    fav_count: int = Field(description="当日收藏行为次数")
    cart_count: int = Field(description="当日加购行为次数")
    buy_count: int = Field(description="当日购买行为次数")
    active_users: int = Field(description="当日活跃用户数")
    purchase_users: int = Field(description="当日购买用户数")
    purchase_user_rate: float = Field(
        description="当日购买用户数占活跃用户数的百分比"
    )


class DailyTrendsResponse(BaseModel):
    start_date: date = Field(description="本次查询的开始日期")
    end_date: date = Field(description="本次查询的结束日期")
    day_count: int = Field(description="返回的日期数量")
    data: list[DailyTrendItem] = Field(description="按日期升序排列的每日指标")


class BehaviorDistributionItem(BaseModel):
    behavior_type: Literal["pv", "fav", "cart", "buy"] = Field(
        description="行为类型代码"
    )
    behavior_name: str = Field(description="行为中文名称")
    count: int = Field(description="行为次数")
    percentage: float = Field(description="该行为占全部行为的百分比")


class BehaviorDistributionResponse(BaseModel):
    total_events: int = Field(description="四类行为总次数")
    data: list[BehaviorDistributionItem] = Field(description="四类行为分布")


class HourlyTrendItem(BaseModel):
    event_hour: int = Field(ge=0, le=23, description="行为发生小时")
    total_events: int = Field(description="该小时四类行为总次数")
    pv_count: int = Field(description="该小时浏览行为次数")
    fav_count: int = Field(description="该小时收藏行为次数")
    cart_count: int = Field(description="该小时加购行为次数")
    buy_count: int = Field(description="该小时购买行为次数")
    active_users: int = Field(description="九天内在该小时活跃的去重用户数")


class HourlyTrendsResponse(BaseModel):
    hour_count: int = Field(description="返回的小时数量")
    data: list[HourlyTrendItem] = Field(description="按小时升序排列的趋势数据")


class CategoryRankingItem(BaseModel):
    rank: int = Field(ge=1, description="当前排名")
    category_id: int = Field(description="脱敏品类编号")
    pv_count: int = Field(description="浏览行为次数")
    fav_count: int = Field(description="收藏行为次数")
    cart_count: int = Field(description="加购行为次数")
    buy_count: int = Field(description="购买行为次数")
    view_users: int = Field(description="产生浏览行为的去重用户数")
    purchase_users: int = Field(description="产生购买行为的去重用户数")
    purchase_user_rate: float | None = Field(
        description="购买用户数占浏览用户数的百分比，浏览用户为零时为空"
    )


class CategoryRankingResponse(BaseModel):
    metric: CategoryRankingMetric = Field(description="当前排名指标")
    limit: int = Field(description="请求的最大返回数量")
    start_date: date = Field(description="本次查询的开始日期")
    end_date: date = Field(description="本次查询的结束日期")
    result_count: int = Field(description="实际返回的品类数量")
    data: list[CategoryRankingItem] = Field(description="品类排名结果")


class UserBucketItem(BaseModel):
    bucket_code: str = Field(description="区间代码")
    bucket_name: str = Field(description="区间名称")
    user_count: int = Field(description="区间内用户数")
    percentage: float = Field(description="区间用户数占全部用户数的百分比")


class UserSummaryResponse(BaseModel):
    total_users: int = Field(description="用户总数")
    purchase_users: int = Field(description="观察周期内至少购买一次的用户数")
    non_purchase_users: int = Field(description="观察周期内没有购买行为的用户数")
    purchase_user_rate: float = Field(description="购买用户数占全部用户数的百分比")
    avg_active_days: float = Field(description="用户平均活跃天数")
    avg_pv_count: float = Field(description="用户平均浏览行为次数")
    avg_fav_count: float = Field(description="用户平均收藏行为次数")
    avg_cart_count: float = Field(description="用户平均加购行为次数")
    avg_buy_count: float = Field(description="用户平均购买行为次数")
    active_day_distribution: list[UserBucketItem] = Field(
        description="按活跃天数划分的用户分布"
    )
    purchase_frequency_distribution: list[UserBucketItem] = Field(
        description="按购买行为次数划分的用户分布"
    )
