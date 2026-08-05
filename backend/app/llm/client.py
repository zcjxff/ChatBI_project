from __future__ import annotations

from http import HTTPStatus
from typing import TypedDict

from dashscope import MultiModalConversation
from dashscope.common.error import DashScopeException
from requests.exceptions import RequestException

from app.core.config import LLMSettings, load_llm_settings


class LLMCompletion(TypedDict):
    provider: str
    model: str
    content: str
    prompt_tokens: int | None
    completion_tokens: int | None


class LLMServiceError(RuntimeError):
    """表示阿里云百炼服务调用失败。"""

    def __init__(
        self,
        status_code: int | None,
        error_code: str | None,
        request_id: str | None,
    ) -> None:
        super().__init__("阿里云百炼模型调用失败")
        self.status_code = status_code
        self.error_code = error_code
        self.request_id = request_id


def extract_message_content(content: object) -> str:
    if isinstance(content, str):
        normalized = content.strip()
        if not normalized:
            raise RuntimeError("大模型返回内容为空")
        return normalized

    if not isinstance(content, list):
        raise RuntimeError("大模型返回内容格式无效")

    text_parts = []
    for item in content:
        if isinstance(item, dict) and isinstance(item.get("text"), str):
            text_parts.append(item["text"])
    normalized = "".join(text_parts).strip()
    if not normalized:
        raise RuntimeError("大模型返回内容为空")
    return normalized


def call_dashscope(
    system_prompt: str,
    user_prompt: str,
    response_format: dict[str, str] | None,
    llm_settings: LLMSettings | None = None,
) -> LLMCompletion:
    resolved_settings = llm_settings or load_llm_settings()
    call_parameters: dict[str, object] = {
        "api_key": resolved_settings.api_key,
        "model": resolved_settings.model,
        "messages": [
            {
                "role": "system",
                "content": [{"text": system_prompt}],
            },
            {
                "role": "user",
                "content": [{"text": user_prompt}],
            },
        ],
        "result_format": "message",
        "enable_thinking": False,
        "temperature": 0,
        "stream": False,
        "request_timeout": 30,
    }
    if response_format is not None:
        call_parameters["response_format"] = response_format

    try:
        response = MultiModalConversation.call(**call_parameters)
    except (DashScopeException, RequestException) as exc:
        raise LLMServiceError(
            status_code=None,
            error_code=type(exc).__name__,
            request_id=None,
        ) from exc

    if response.status_code != HTTPStatus.OK:
        raise LLMServiceError(
            status_code=int(response.status_code),
            error_code=response.code or None,
            request_id=response.request_id or None,
        )

    choices = response.output.choices
    if not choices or choices[0].message is None:
        raise RuntimeError("大模型没有返回可用结果")
    content = extract_message_content(choices[0].message.content)
    return LLMCompletion(
        provider="dashscope",
        model=resolved_settings.model,
        content=content,
        prompt_tokens=response.usage.input_tokens,
        completion_tokens=response.usage.output_tokens,
    )


def generate_text(
    system_prompt: str,
    user_prompt: str,
    llm_settings: LLMSettings | None = None,
) -> LLMCompletion:
    return call_dashscope(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format=None,
        llm_settings=llm_settings,
    )


def generate_json(
    system_prompt: str,
    user_prompt: str,
    llm_settings: LLMSettings | None = None,
) -> LLMCompletion:
    return call_dashscope(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_format={"type": "json_object"},
        llm_settings=llm_settings,
    )
