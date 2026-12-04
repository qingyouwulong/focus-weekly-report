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
    "你是一名备考学习助手。根据用户提供的一周专注打卡记录和单科周目标，生成一份简洁的中文周报。"
    "要求包含：1.本周概览：总时长、打卡条数；有目标时对比实际时长与目标分钟数、完成率和差距。"
    "2.各科投入：按科目汇总时长，有目标的科目说明本周实际/目标与差距。"
    "3.内容进展：只有当某科填写了内容目标，且打卡备注中有具体学习内容时，才判断章节或知识点覆盖，"
    "结论分为已完成、部分完成、未开始、无法判断；必须依据备注原文，列出已覆盖和记录中未提到的点；"
    "备注或内容目标为空时，不评价章节进度。"
    "4.亮点与不足、下周建议：围绕时长缺口和未覆盖内容给出建议。"
    "不要编造记录中没有的数据或知识点；分点输出，语气客观鼓励，篇幅控制在 400 字以内。"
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
