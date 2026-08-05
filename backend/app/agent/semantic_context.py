from __future__ import annotations

from typing import Final


ALLOWED_TABLE_SCHEMAS: Final = {
    "agg_daily_behavior": {
        "grain": "每行代表一个日期",
        "description": "每日整体用户行为指标",
        "columns": {
            "event_date": "统计日期",
            "total_events": "全部行为次数",
            "pv_count": "浏览行为次数",
            "fav_count": "收藏行为次数",
            "cart_count": "加购行为次数",
            "buy_count": "购买行为次数，不是订单数",
            "active_users": "当日活跃用户数",
            "view_users": "当日浏览用户数",
            "favorite_users": "当日收藏用户数",
            "cart_users": "当日加购用户数",
            "purchase_users": "当日购买用户数",
            "purchase_user_rate": "当日购买用户数占活跃用户数的百分比",
        },
    },
    "agg_hourly_behavior": {
        "grain": "每行代表一个日期的一个小时",
        "description": "每日分小时用户行为指标",
        "columns": {
            "event_date": "统计日期",
            "event_hour": "行为发生小时，范围为0至23",
            "pv_count": "浏览行为次数",
            "fav_count": "收藏行为次数",
            "cart_count": "加购行为次数",
            "buy_count": "购买行为次数，不是订单数",
            "active_users": "当天该小时的活跃用户数",
        },
    },
    "agg_category_behavior": {
        "grain": "每行代表一个日期的一个脱敏品类",
        "description": "每日品类用户行为指标",
        "columns": {
            "event_date": "统计日期",
            "category_id": "脱敏品类编号",
            "pv_count": "品类浏览行为次数",
            "fav_count": "品类收藏行为次数",
            "cart_count": "品类加购行为次数",
            "buy_count": "品类购买行为次数，不是订单数",
            "view_users": "品类浏览用户数",
            "purchase_users": "品类购买用户数",
            "purchase_user_rate": "购买用户数占浏览用户数的百分比，分母为0时为空",
        },
    },
    "agg_user_profile": {
        "grain": "每行代表一个脱敏用户在完整观察周期内的画像",
        "description": "观察周期用户行为画像",
        "columns": {
            "user_id": "脱敏用户编号",
            "first_event_time": "首次行为时间",
            "last_event_time": "最后行为时间",
            "active_days": "活跃天数",
            "pv_count": "用户浏览行为次数",
            "fav_count": "用户收藏行为次数",
            "cart_count": "用户加购行为次数",
            "buy_count": "用户购买行为次数，不是订单数",
            "has_purchase": "是否产生购买行为，1表示是，0表示否",
        },
    },
}

ALLOWED_TABLES: Final = frozenset(ALLOWED_TABLE_SCHEMAS)

METRIC_DEFINITIONS: Final = {
    "购买次数": "behavior_type为buy的行为事件数，不等于订单数",
    "活跃用户数": "统计范围内产生任意行为的去重用户数",
    "购买用户数": "统计范围内至少产生一次购买行为的去重用户数",
    "每日购买用户率": "每日购买用户数除以每日活跃用户数再乘以100%",
    "观察周期购买用户率": "完整观察周期购买用户数除以全部活跃用户数再乘以100%",
    "品类购买用户率": "品类购买用户数除以品类浏览用户数再乘以100%，分母为0时为空",
}

DATA_SCOPE: Final = {
    "dataset": "淘宝用户购物行为数据集的1%用户级样本",
    "start_date": "2017-11-25",
    "end_date": "2017-12-03",
    "limitations": "没有价格、金额、订单号、支付、物流、退款和商品名称字段",
}


def build_semantic_context() -> str:
    lines = [
        "数据范围：",
        f"- 数据集：{DATA_SCOPE['dataset']}",
        f"- 日期：{DATA_SCOPE['start_date']} 至 {DATA_SCOPE['end_date']}",
        f"- 限制：{DATA_SCOPE['limitations']}",
        "",
        "允许查询的表：",
    ]

    for table_name, table_schema in ALLOWED_TABLE_SCHEMAS.items():
        lines.append(
            f"- {table_name}：{table_schema['description']}；粒度：{table_schema['grain']}"
        )
        for column_name, column_description in table_schema["columns"].items():
            lines.append(f"  - {column_name}：{column_description}")

    lines.extend(["", "核心指标口径："])
    for metric_name, metric_definition in METRIC_DEFINITIONS.items():
        lines.append(f"- {metric_name}：{metric_definition}")

    return "\n".join(lines)
