import uuid
from pathlib import Path

from ..common.config import settings
from ..kg.service import search_knowledge
from .prompts import RELEVANT_KNOWLEDGE_TEMPLATE, SOCRATIC_SYSTEM_PROMPT

DATA_DIR = Path(__file__).parent.parent / "kg" / "data"

# Simple in-memory session store (对话历史)
_sessions: dict[str, list[dict]] = {}

SAFETY_BLOCKED = [
    "答案是什么", "直接告诉我", "给我答案", "抄答案",
    "考试作弊", "帮我做题",
]


def _content_safe(text: str) -> bool:
    """内容安全审核：拦截违规请求"""
    for kw in SAFETY_BLOCKED:
        if kw in text:
            return False
    return True


def _pick_relevant_topic(question: str) -> str | None:
    keyword_topic_map = [
        (["一次方程", "一元一次", "二元一次", "方程组", "不等式"], "专题02  方程与不等式"),
        (["实数", "有理数", "无理数", "平方根", "立方根"], "专题01 数与式"),
        (["一次函数", "正比例"], "专题04  一次函数"),
        (["反比例"], "专题05 反比例函数"),
        (["二次函数", "抛物线"], "专题06  二次函数"),
        (["二次根式", "化简"], "专题01 数与式"),
        (["三角形", "全等", "相似", "勾股"], "专题08 三角形及全等三角形"),
        (["平行四边形", "矩形", "菱形", "正方形"], "专题13 特殊平行四边形"),
        (["圆", "圆周角", "圆心角"], "专题14  圆的概念及性质"),
        (["统计", "概率", "平均数", "方差"], "专题19统计与概率"),
        (["三角函数", "sin", "cos", "tan"], "专题11 锐角三角函数"),
    ]
    for keywords, topic in keyword_topic_map:
        if any(kw in question for kw in keywords):
            return topic
    return None


def build_knowledge_context(question: str) -> str:
    results = search_knowledge(question)
    if not results:
        topic = _pick_relevant_topic(question)
        if topic:
            return f"该问题属于「{topic}」范畴。"
        return ""
    lines = []
    seen = set()
    for r in results[:5]:
        key = r["knowledge_point"]
        if key in seen:
            continue
        seen.add(key)
        content = (r.get("content") or "")[:150]
        lines.append(f"- {r['knowledge_point']}: {content}")
    return "\n".join(lines)


def mock_socratic_response(question: str, context: str) -> str:
    topic_hints = {
        "方程": ["你设未知数了吗？", "等式两边同时做什么操作能抵消这个项？"],
        "函数": ["你知道这个函数是什么类型的吗？先看看它的表达式。", "变量之间是什么关系？"],
        "三角形": ["题目中给了哪些边和角的条件？", "你能在图上标出已知量吗？"],
        "圆": ["圆心角和圆周角有什么关系？", "直径所对的圆周角是多少度？"],
        "实数": ["你能先把题目中的数分类吗？", "先想想这个数在数轴上的位置。"],
        "概率": ["总共有多少种等可能结果？", "满足条件的结果有几种？"],
    }
    for keyword, hints in topic_hints.items():
        if keyword in question:
            import random
            return random.choice(hints)
    return "你能先说说题目给了哪些已知条件吗？"


async def _call_llm(question: str, context: str, history: list[dict]) -> str:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )

    messages = [{"role": "system", "content": SOCRATIC_SYSTEM_PROMPT}]
    messages.extend(history[-6:])

    if context:
        user_content = RELEVANT_KNOWLEDGE_TEMPLATE.format(
            knowledge_context=context, question=question
        )
    else:
        user_content = question
    messages.append({"role": "user", "content": user_content})

    response = await client.chat.completions.create(
        model=settings.llm_model,
        messages=messages,
        temperature=0.7,
        max_tokens=300,
        timeout=30,
    )

    return response.choices[0].message.content.strip()


async def ask_tutor(
    question: str, subject: str = "math", session_id: str | None = None
) -> dict:
    trace_id = uuid.uuid4().hex[:12]

    # 内容安全审核
    if not _content_safe(question):
        return {
            "trace_id": trace_id,
            "reply": "作为学习助手，我不能直接给出答案。你能告诉我你目前想到了哪些解题思路吗？",
            "hint_topic": None,
            "session_id": session_id,
        }

    # 会话管理
    if session_id and session_id in _sessions:
        history = _sessions[session_id]
    else:
        session_id = session_id or uuid.uuid4().hex[:8]
        history = []
        _sessions[session_id] = history

    # 知识上下文
    context = build_knowledge_context(question)
    hint_topic = _pick_relevant_topic(question)

    # LLM 调用（带 fallback）
    if settings.llm_api_key and settings.llm_api_key != "your-api-key":
        try:
            reply = await _call_llm(question, context, history)
        except Exception:
            reply = mock_socratic_response(question, context)
    else:
        reply = mock_socratic_response(question, context)

    # 记录到会话历史
    history.append({"role": "user", "content": question})
    history.append({"role": "assistant", "content": reply})

    return {
        "trace_id": trace_id,
        "reply": reply,
        "hint_topic": hint_topic,
        "session_id": session_id,
    }
