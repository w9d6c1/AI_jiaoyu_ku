import json
import uuid
import random

from ..common.config import settings
from .prompts import ESSAY_GRADING_SYSTEM_PROMPT, ESSAY_GRADING_USER_TEMPLATE


def _mock_grade(essay: str, topic: str) -> dict:
    word_count = len(essay)
    has_title = any(kw in essay[:100] for kw in ["记", "论", "我的", "难忘", "—", "——", "《"])
    has_paragraphs = essay.count("\n\n") >= 2 or essay.count("\n") >= 4

    dimensions = {
        "立意": {
            "score": round(random.uniform(14, 22), 1),
            "comment": "中心基本明确，能围绕主题展开。",
            "suggestion": "尝试在开头或结尾点明中心思想，让主题更加突出。",
        },
        "结构": {
            "score": round(random.uniform(13, 21), 1),
            "comment": "结构基本完整，有开头、主体和结尾。" if has_paragraphs else "结构较松散，段落划分不明显。",
            "suggestion": "建议使用'首先'、'其次'、'最后'等过渡词，让文章更有层次感。" if has_paragraphs else "写作前先列提纲，确保有开头-主体-结尾三部分。",
        },
        "语言": {
            "score": round(random.uniform(12, 20), 1),
            "comment": "语言通顺，用词基本准确。" if word_count > 300 else "语言较为简单，缺乏修饰。",
            "suggestion": "多运用比喻、拟人等修辞手法，让语言更生动。" if word_count > 300 else "多积累好词好句，尝试用更丰富的词汇表达。",
        },
        "规范": {
            "score": round(random.uniform(15, 23), 1),
            "comment": "标点使用基本正确，无明显错别字。" if not has_title else "格式规范，标题位置正确。",
            "suggestion": "注意区分逗号和句号的使用场景。" if not has_title else "注意段落首行缩进，保持卷面整洁。",
        },
    }

    total = round(sum(d["score"] for d in dimensions.values()), 1)

    return {
        "dimensions": {
            k: {"score": v["score"], "comment": v["comment"], "suggestion": v["suggestion"]}
            for k, v in dimensions.items()
        },
        "overall_comment": f"你的作文总分 {total} 分。整体来看，你能够围绕主题展开写作，"
        f"结构基本完整。建议在立意深度和语言生动性上多下功夫，"
        f"多阅读优秀范文，积累表达方式。继续加油！",
    }


async def _call_llm_grade(essay: str, topic: str, grade: str, genre: str) -> dict:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )

    user_content = ESSAY_GRADING_USER_TEMPLATE.format(
        topic=topic,
        grade=grade,
        genre=genre,
        essay=essay,
    )

    response = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": ESSAY_GRADING_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.3,
        max_tokens=1500,
        timeout=60,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()
    return json.loads(raw)


async def grade_essay(
    essay: str,
    topic: str,
    grade: str = "初一",
    genre: str = "记叙文",
) -> dict:
    trace_id = uuid.uuid4().hex[:12]

    if settings.llm_api_key and settings.llm_api_key != "your-api-key":
        try:
            result = await _call_llm_grade(essay, topic, grade, genre)
        except Exception:
            result = _mock_grade(essay, topic)
    else:
        result = _mock_grade(essay, topic)

    total = round(sum(d["score"] for d in result["dimensions"].values()), 1)

    return {
        "trace_id": trace_id,
        "total_score": total,
        "dimensions": result["dimensions"],
        "overall_comment": result["overall_comment"],
    }
