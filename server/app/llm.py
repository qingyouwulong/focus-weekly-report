"""大模型调用封装。

安全边界（对应要求 R6）：
- API Key 只从后端环境变量读，只出现在发给 DeepSeek 的请求头里；
- 前端、小程序代码、Git 仓库历史里都不会出现真实 key。
"""
import json

import httpx

from .config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_TIMEOUT_SECONDS


class LLMError(Exception):
    """大模型调用失败（未配置密钥、网络超时、上游报错、返回格式异常）。"""


SYSTEM_PROMPT = (
    "你是一名备考学习助手。根据用户提供的一周专注打卡记录，生成一份简洁的中文周报，"
    "包含四个部分：1.本周概览（总时长、坚持情况）；2.各科投入情况；"
    "3.亮点与不足；4.下周建议。分点输出，语气客观鼓励，不要编造记录里没有的数据，"
    "篇幅控制在 400 字以内。"
)


def call_weekly_review(payload: dict) -> str:
    """把一周记录发给 DeepSeek，返回周报正文。失败统一抛 LLMError。"""
    if not LLM_API_KEY:
        raise LLMError("未配置大模型密钥")

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
    ]

    try:
        resp = httpx.post(
            f"{LLM_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {LLM_API_KEY}",
                "content-type": "application/json",
            },
            json={
                "model": LLM_MODEL,
                "messages": messages,
                "temperature": 0.7,
                "max_tokens": 600,
            },
            timeout=LLM_TIMEOUT_SECONDS,
        )
    except httpx.HTTPError as exc:
        raise LLMError("大模型网络请求失败，请稍后重试") from exc

    if resp.status_code != 200:
        raise LLMError(f"大模型返回错误（{resp.status_code}）")

    try:
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except (KeyError, IndexError, ValueError) as exc:
        raise LLMError("大模型返回格式异常") from exc
