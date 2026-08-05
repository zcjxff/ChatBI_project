from __future__ import annotations

import logging

from app.agent.query_executor import QueryExecutionError, execute_validated_query
from app.agent.result_interpreter import (
    ResultInterpretationError,
    interpret_query_result,
)
from app.agent.sql_generator import SQLGenerationError, generate_sql
from app.agent.sql_validator import SQLValidationError, validate_sql
from app.llm.client import LLMServiceError
from app.models.chat import (
    ChatQueryFailure,
    ChatQueryOutcome,
    ChatQuerySuccess,
    ChatQueryUnsupported,
)


logger = logging.getLogger(__name__)


def run_chat_query(question: str) -> ChatQueryOutcome:
    normalized_question = question.strip()

    try:
        generation = generate_sql(normalized_question)
    except SQLGenerationError as exc:
        logger.warning("ChatBI SQL 生成失败 error_type=sql_generation_error")
        return ChatQueryFailure(
            question=normalized_question,
            error_type="sql_generation_error",
            message=str(exc),
        )
    except LLMServiceError:
        logger.warning("ChatBI 模型调用失败 error_type=model_error")
        return ChatQueryFailure(
            question=normalized_question,
            error_type="model_error",
            message="大模型服务调用失败",
        )
    except RuntimeError:
        logger.warning("ChatBI 模型返回失败 error_type=model_response_error")
        return ChatQueryFailure(
            question=normalized_question,
            error_type="model_response_error",
            message="大模型没有返回可用结果",
        )

    if generation.status == "unsupported":
        logger.info("ChatBI 问题超出数据范围 status=unsupported")
        return ChatQueryUnsupported(
            question=generation.question,
            explanation=generation.explanation,
            provider=generation.provider,
            model=generation.model,
            prompt_tokens=generation.prompt_tokens,
            completion_tokens=generation.completion_tokens,
        )

    try:
        validated_sql = validate_sql(generation.sql or "")
    except SQLValidationError as exc:
        logger.warning("ChatBI 二次 SQL 校验失败 error_type=sql_validation_error")
        return ChatQueryFailure(
            question=generation.question,
            error_type="sql_validation_error",
            message=str(exc),
            provider=generation.provider,
            model=generation.model,
        )

    try:
        query_result = execute_validated_query(validated_sql)
    except QueryExecutionError as exc:
        logger.warning(
            "ChatBI 只读执行失败 error_type=%s mysql_errno=%s",
            exc.error_type,
            exc.mysql_errno,
        )
        return ChatQueryFailure(
            question=generation.question,
            error_type=exc.error_type,
            message=str(exc),
            mysql_errno=exc.mysql_errno,
            elapsed_ms=exc.elapsed_ms,
            provider=generation.provider,
            model=generation.model,
        )

    try:
        interpretation = interpret_query_result(
            question=generation.question,
            query_result=query_result,
        )
    except ResultInterpretationError as exc:
        logger.warning(
            "ChatBI 结果解释失败 error_type=result_interpretation_error"
        )
        return ChatQueryFailure(
            question=generation.question,
            error_type="result_interpretation_error",
            message=str(exc),
            elapsed_ms=query_result.elapsed_ms,
            provider=generation.provider,
            model=generation.model,
        )
    except LLMServiceError:
        logger.warning("ChatBI 结果解释模型调用失败 error_type=model_error")
        return ChatQueryFailure(
            question=generation.question,
            error_type="model_error",
            message="大模型服务调用失败",
            elapsed_ms=query_result.elapsed_ms,
            provider=generation.provider,
            model=generation.model,
        )
    except RuntimeError:
        logger.warning(
            "ChatBI 结果解释模型返回失败 error_type=model_response_error"
        )
        return ChatQueryFailure(
            question=generation.question,
            error_type="model_response_error",
            message="大模型没有返回可用结果",
            elapsed_ms=query_result.elapsed_ms,
            provider=generation.provider,
            model=generation.model,
        )

    logger.info(
        "ChatBI 查询成功 tables=%s row_count=%s elapsed_ms=%s model=%s",
        ",".join(query_result.tables),
        query_result.row_count,
        query_result.elapsed_ms,
        generation.model,
    )
    return ChatQuerySuccess(
        question=generation.question,
        explanation=generation.explanation,
        answer=interpretation.answer,
        chart=interpretation.chart,
        sql=query_result.sql,
        tables=query_result.tables,
        columns=query_result.columns,
        rows=query_result.rows,
        row_count=query_result.row_count,
        row_limit=query_result.row_limit,
        query_elapsed_ms=query_result.elapsed_ms,
        provider=generation.provider,
        model=generation.model,
        prompt_tokens=generation.prompt_tokens,
        completion_tokens=generation.completion_tokens,
        interpretation_prompt_tokens=interpretation.prompt_tokens,
        interpretation_completion_tokens=interpretation.completion_tokens,
    )
