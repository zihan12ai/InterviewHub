from __future__ import annotations

import asyncio
import json
import os
from typing import AsyncGenerator, Optional

import httpx

# ── Config ──────────────────────────────────────────────────────────────

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "120"))


# ── Provider detection ──────────────────────────────────────────────────

def _use_anthropic() -> bool:
    return bool(ANTHROPIC_API_KEY)


# ── Sync completion ─────────────────────────────────────────────────────

async def chat_completion(
    messages: list[dict],
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> str:
    if _use_anthropic():
        return await _anthropic_completion(messages, model, temperature, max_tokens)
    return await _openai_completion(messages, model, temperature, max_tokens)


async def _openai_completion(
    messages: list[dict],
    model: Optional[str],
    temperature: float,
    max_tokens: int,
) -> str:
    model = model or OPENAI_MODEL
    async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
        resp = await client.post(
            f"{OPENAI_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


async def _anthropic_completion(
    messages: list[dict],
    model: Optional[str],
    temperature: float,
    max_tokens: int,
) -> str:
    model = model or ANTHROPIC_MODEL
    system_msg = ""
    chat_messages = []
    for m in messages:
        if m["role"] == "system":
            system_msg = m["content"]
        else:
            chat_messages.append(m)

    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": chat_messages,
    }
    if system_msg:
        body["system"] = system_msg

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
        resp = await client.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=body,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["content"][0]["text"]


# ── Streaming completion ────────────────────────────────────────────────

async def chat_completion_stream(
    messages: list[dict],
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 4096,
) -> AsyncGenerator[str, None]:
    if _use_anthropic():
        async for chunk in _anthropic_stream(messages, model, temperature, max_tokens):
            yield chunk
    else:
        async for chunk in _openai_stream(messages, model, temperature, max_tokens):
            yield chunk


async def _openai_stream(
    messages: list[dict],
    model: Optional[str],
    temperature: float,
    max_tokens: int,
) -> AsyncGenerator[str, None]:
    model = model or OPENAI_MODEL
    async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
        async with client.stream(
            "POST",
            f"{OPENAI_BASE_URL}/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json={
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": True,
            },
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    break
                try:
                    data = json.loads(data_str)
                    delta = data["choices"][0].get("delta", {})
                    content = delta.get("content", "")
                    if content:
                        yield content
                except (json.JSONDecodeError, KeyError, IndexError):
                    continue


async def _anthropic_stream(
    messages: list[dict],
    model: Optional[str],
    temperature: float,
    max_tokens: int,
) -> AsyncGenerator[str, None]:
    model = model or ANTHROPIC_MODEL
    system_msg = ""
    chat_messages = []
    for m in messages:
        if m["role"] == "system":
            system_msg = m["content"]
        else:
            chat_messages.append(m)

    headers = {
        "x-api-key": ANTHROPIC_API_KEY,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    body: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "messages": chat_messages,
        "stream": True,
    }
    if system_msg:
        body["system"] = system_msg

    async with httpx.AsyncClient(timeout=LLM_TIMEOUT) as client:
        async with client.stream(
            "POST",
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json=body,
        ) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                try:
                    data = json.loads(line[6:])
                    if data.get("type") == "content_block_delta":
                        text = data.get("delta", {}).get("text", "")
                        if text:
                            yield text
                except (json.JSONDecodeError, KeyError):
                    continue


# ── Extract questions from interview text ────────────────────────────────

EXTRACT_SYSTEM = """你是一个面试题提取专家。从用户提供的面试经验文本中，提取所有面试题目。

对于每道题，请返回以下 JSON 格式：
```json
{
  "questions": [
    {
      "question": "面试题的内容",
      "type": "theory|coding|system_design|behavioral|project|experience",
      "difficulty": 1|2|3,
      "answer": "根据面试文本中的信息，给出一个结构化的参考答案（Markdown 格式）"
    }
  ]
}
```

规则：
1. 只提取真正的面试题目，不要提取背景描述
2. type 分类：theory=理论知识, coding=编程题, system_design=系统设计, behavioral=行为面试, project=项目经验, experience=经验分享
3. difficulty: 1=基础, 2=中等, 3=困难
4. answer 要结构化、有条理，如果面试文本中没有足够信息，基于你的知识补充
5. 返回纯 JSON，不要添加额外解释"""


async def extract_questions(text: str, company: Optional[str] = None, role: Optional[str] = None) -> list[dict]:
    user_msg = f"请从以下面试文本中提取所有面试题目：\n\n{text}"
    if company:
        user_msg += f"\n\n公司：{company}"
    if role:
        user_msg += f"\n岗位：{role}"

    messages = [
        {"role": "system", "content": EXTRACT_SYSTEM},
        {"role": "user", "content": user_msg},
    ]

    result = await chat_completion(messages, temperature=0.3, max_tokens=8192)

    # Extract JSON from response (handle markdown code blocks)
    json_str = result
    if "```json" in result:
        json_str = result.split("```json")[1].split("```")[0].strip()
    elif "```" in result:
        json_str = result.split("```")[1].split("```")[0].strip()

    try:
        data = json.loads(json_str)
        return data.get("questions", [])
    except json.JSONDecodeError:
        return []


# ── Generate answer ─────────────────────────────────────────────────────

ANSWER_SYSTEM = """你是一个面试辅导专家。请为给定的面试题生成一个高质量的参考答案。

要求：
1. 使用 Markdown 格式，结构清晰
2. 如果是编程题，包含代码示例
3. 如果是理论题，分点阐述核心概念
4. 如果是系统设计题，从需求分析、架构设计、技术选型等角度展开
5. 答案要实用，能帮助面试者在真实面试中脱颖而出"""


async def generate_answer(question: str, question_type: str = "theory") -> str:
    messages = [
        {"role": "system", "content": ANSWER_SYSTEM},
        {"role": "user", "content": f"题目类型：{question_type}\n\n题目：{question}"},
    ]
    return await chat_completion(messages, temperature=0.5, max_tokens=4096)


# ── AI coaching chat ────────────────────────────────────────────────────

COACH_SYSTEM = """你是一个面试辅导 AI 助手。用户会给你一道面试题，你可以帮他们：

1. **analyze** - 分析这道题的考点和考察意图
2. **explain** - 详细解释相关知识点
3. **optimize** - 优化用户的答案
4. **followup** - 预测面试官可能的追问
5. **practice** - 模拟面试场景，进行追问

请根据用户的需求提供有针对性的帮助。回答要专业、实用、有深度。"""


async def coach_chat(
    question: str,
    user_message: str,
    action: Optional[str] = None,
    history: list[dict] | None = None,
) -> AsyncGenerator[str, None]:
    messages = [{"role": "system", "content": COACH_SYSTEM}]

    # Add context about the question
    messages.append({
        "role": "user",
        "content": f"当前面试题：{question}",
    })
    messages.append({
        "role": "assistant",
        "content": "好的，我已了解这道面试题。请问你需要什么帮助？",
    })

    if history:
        messages.extend(history)

    if action:
        action_prompts = {
            "analyze": "请分析这道题的考点和考察意图",
            "explain": "请详细解释这道题涉及的知识点",
            "optimize": "请帮我优化答案",
            "followup": "请预测面试官可能的追问",
            "practice": "请模拟面试场景，对我进行追问",
        }
        prompt = action_prompts.get(action, user_message)
        if user_message and action in action_prompts:
            prompt = f"{action_prompts[action]}：\n{user_message}"
        messages.append({"role": "user", "content": prompt})
    else:
        messages.append({"role": "user", "content": user_message})

    async for chunk in chat_completion_stream(messages, temperature=0.7):
        yield chunk
