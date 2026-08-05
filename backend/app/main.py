from __future__ import annotations

from datetime import date

import mysql.connector
from fastapi import FastAPI, HTTPException, Query, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.core.config import settings
from app.db.connection import check_database_connection
from app.models.chat import (
    ChatQueryFailure,
    ChatQueryOutcome,
    ChatQueryRequest,
)
from app.models.schemas import (
    BehaviorDistributionResponse,
    CategoryRankingMetric,
    CategoryRankingResponse,
    DailyTrendsResponse,
    DatasetResponse,
    HourlyTrendsResponse,
    OverviewResponse,
    UserSummaryResponse,
)
from app.services.analytics_service import (
    get_behavior_distribution,
    get_category_ranking,
    get_daily_trends,
    get_dataset_overview,
    get_hourly_trends,
    get_overview,
    get_user_summary,
)
from app.services.chat_service import run_chat_query


class HealthResponse(BaseModel):
    status: str
    service: str
    database: str


def chat_error_status_code(error_type: str) -> int:
    if error_type in {
        "model_error",
        "model_response_error",
        "sql_generation_error",
        "sql_validation_error",
        "result_interpretation_error",
    }:
        return status.HTTP_502_BAD_GATEWAY
    if error_type == "timeout":
        return status.HTTP_504_GATEWAY_TIMEOUT
    if error_type in {"connection_error", "database_error"}:
        return status.HTTP_503_SERVICE_UNAVAILABLE
    if error_type in {
        "permission_denied",
        "invalid_query",
        "serialization_error",
        "invalid_result",
    }:
        return status.HTTP_500_INTERNAL_SERVER_ERROR
    raise RuntimeError(f"未知的 ChatBI 错误类型：{error_type}")


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="电商用户行为分析与智能问数平台后端接口",
    )

    @app.get(
        "/api/health",
        response_model=HealthResponse,
        summary="检查后端与数据库连接状态",
    )
    def health() -> HealthResponse:
        try:
            database_connected = check_database_connection()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库连接失败",
            ) from exc

        if not database_connected:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库健康检查未通过",
            )

        return HealthResponse(
            status="ok",
            service="commerce-lens-api",
            database="connected",
        )

    @app.get(
        "/api/dataset",
        response_model=DatasetResponse,
        summary="获取数据集概览",
    )
    def dataset() -> DatasetResponse:
        try:
            return get_dataset_overview()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/overview",
        response_model=OverviewResponse,
        summary="获取观察周期核心指标",
    )
    def overview() -> OverviewResponse:
        try:
            return get_overview()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/trends/daily",
        response_model=DailyTrendsResponse,
        summary="获取每日行为趋势",
    )
    def daily_trends(
        start_date: date | None = Query(default=None, description="开始日期"),
        end_date: date | None = Query(default=None, description="结束日期"),
    ) -> DailyTrendsResponse:
        try:
            return get_daily_trends(start_date, end_date)
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=str(exc),
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/behaviors/distribution",
        response_model=BehaviorDistributionResponse,
        summary="获取用户行为分布",
    )
    def behavior_distribution() -> BehaviorDistributionResponse:
        try:
            return get_behavior_distribution()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/trends/hourly",
        response_model=HourlyTrendsResponse,
        summary="获取小时行为趋势",
    )
    def hourly_trends() -> HourlyTrendsResponse:
        try:
            return get_hourly_trends()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/categories/top",
        response_model=CategoryRankingResponse,
        summary="获取品类指标排名",
    )
    def category_ranking(
        metric: CategoryRankingMetric = Query(
            default="buy_count",
            description="排名指标",
        ),
        limit: int = Query(default=10, ge=1, le=100, description="返回数量"),
        start_date: date | None = Query(default=None, description="开始日期"),
        end_date: date | None = Query(default=None, description="结束日期"),
    ) -> CategoryRankingResponse:
        try:
            return get_category_ranking(
                metric=metric,
                limit=limit,
                start_date=start_date,
                end_date=end_date,
            )
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail=str(exc),
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.get(
        "/api/users/summary",
        response_model=UserSummaryResponse,
        summary="获取用户画像概览",
    )
    def user_summary() -> UserSummaryResponse:
        try:
            return get_user_summary()
        except mysql.connector.Error as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="MySQL 数据库查询失败",
            ) from exc
        except RuntimeError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=str(exc),
            ) from exc

    @app.post(
        "/api/chat",
        response_model=ChatQueryOutcome,
        summary="使用自然语言查询电商用户行为数据",
        responses={
            status.HTTP_500_INTERNAL_SERVER_ERROR: {
                "model": ChatQueryFailure,
                "description": "ChatBI 服务内部错误",
            },
            status.HTTP_502_BAD_GATEWAY: {
                "model": ChatQueryFailure,
                "description": "大模型输出或调用异常",
            },
            status.HTTP_503_SERVICE_UNAVAILABLE: {
                "model": ChatQueryFailure,
                "description": "数据库服务不可用",
            },
            status.HTTP_504_GATEWAY_TIMEOUT: {
                "model": ChatQueryFailure,
                "description": "只读查询执行超时",
            },
        },
    )
    def chat(request: ChatQueryRequest) -> ChatQueryOutcome | JSONResponse:
        result = run_chat_query(request.question)
        if isinstance(result, ChatQueryFailure):
            return JSONResponse(
                status_code=chat_error_status_code(result.error_type),
                content=result.model_dump(mode="json"),
            )
        return result

    return app


app = create_app()
