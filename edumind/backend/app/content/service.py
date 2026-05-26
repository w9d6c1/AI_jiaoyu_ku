import json
import uuid
import random

from ..common.config import settings
from ..kg.service import search_knowledge, get_topic
from .prompts import QUIZ_SYSTEM_PROMPT, QUIZ_USER_TEMPLATE, READING_SYSTEM_PROMPT, READING_USER_TEMPLATE

MOCK_QUESTIONS = {
    "数与式": [
        {
            "type": "choice",
            "difficulty": "easy",
            "stem": "计算 (-3) + 5 的结果是：\nA. -8\nB. -2\nC. 2\nD. 8",
            "options": ["-8", "-2", "2", "8"],
            "answer": "C",
            "explanation": "异号两数相加，取绝对值较大的符号，用较大的绝对值减去较小的绝对值：5-3=2，符号取正。"
        },
        {
            "type": "blank",
            "difficulty": "medium",
            "stem": "若 |x| = 5，则 x = ______。",
            "options": None,
            "answer": "±5",
            "explanation": "绝对值的定义：数轴上表示一个数的点到原点的距离。到原点距离为5的点有两个：5和-5。"
        },
        {
            "type": "essay",
            "difficulty": "hard",
            "stem": "已知 a、b 互为相反数，c、d 互为倒数，m 的绝对值是 2，求 (a+b) + m² - cd 的值。",
            "options": None,
            "answer": "3",
            "explanation": "由题意：a+b=0，cd=1，|m|=2 即 m²=4，代入得 0+4-1=3。"
        },
    ],
    "方程与不等式": [
        {
            "type": "choice",
            "difficulty": "easy",
            "stem": "方程 2x + 3 = 7 的解是：\nA. x=1\nB. x=2\nC. x=3\nD. x=4",
            "options": ["x=1", "x=2", "x=3", "x=4"],
            "answer": "B",
            "explanation": "移项得 2x = 7-3 = 4，两边同除以 2 得 x = 2。"
        },
        {
            "type": "blank",
            "difficulty": "medium",
            "stem": "不等式 2x - 1 > 5 的解集是 ______。",
            "options": None,
            "answer": "x > 3",
            "explanation": "移项得 2x > 6，两边同除以 2（正数不改变不等号方向）得 x > 3。"
        },
    ],
}


def _build_knowledge_context(chapter: str) -> str:
    results = search_knowledge(chapter)
    if results:
        lines = []
        seen = set()
        for r in results[:5]:
            key = r["knowledge_point"]
            if key in seen:
                continue
            seen.add(key)
            content = (r.get("content") or "")[:200]
            lines.append(f"- {key}: {content}")
        return "\n".join(lines)

    topic = get_topic(chapter)
    if topic:
        module_names = [m["name"] for m in topic.get("modules", [])]
        return f"该章节包含以下模块：{'、'.join(module_names)}"
    return ""


def _mock_quiz(chapter: str, tier: str, count: int) -> list[dict]:
    pool = []
    for kw, questions in MOCK_QUESTIONS.items():
        if kw in chapter:
            pool.extend(questions)
    if not pool:
        pool = [
            {
                "type": "choice",
                "difficulty": "easy",
                "stem": f"关于「{chapter}」下列说法正确的是：\nA. 概念一\nB. 概念二\nC. 概念三\nD. 概念四",
                "options": ["概念一", "概念二", "概念三", "概念四"],
                "answer": "A",
                "explanation": f"本题考查「{chapter}」的基础概念。"
            }
        ]
    random.shuffle(pool)
    return pool[:count]


async def _call_llm_generate(subject: str, chapter: str, qtype: str, tier: str, count: int, context: str) -> list[dict]:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )

    user_content = QUIZ_USER_TEMPLATE.format(
        subject=subject,
        chapter=chapter,
        question_type=qtype,
        tier=tier,
        count=count,
        knowledge_context=context,
    )

    response = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": QUIZ_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.8,
        max_tokens=2000,
        timeout=60,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()
    return json.loads(raw)


async def generate_quiz(
    subject: str,
    chapter: str,
    question_type: str,
    difficulty: str,
    tier: str,
    count: int,
) -> dict:
    trace_id = uuid.uuid4().hex[:12]
    context = _build_knowledge_context(chapter)

    if settings.llm_api_key and settings.llm_api_key != "your-api-key":
        try:
            questions = await _call_llm_generate(subject, chapter, question_type, tier, count, context)
        except Exception:
            questions = _mock_quiz(chapter, tier, count)
    else:
        questions = _mock_quiz(chapter, tier, count)

    for i, q in enumerate(questions, 1):
        q["id"] = i
        q["type"] = q.get("type", "choice")
        q["difficulty"] = q.get("difficulty", "medium")

    return {
        "trace_id": trace_id,
        "subject": subject,
        "chapter": chapter,
        "tier": tier,
        "questions": questions[:count],
    }


MOCK_READING_POOL = [
    {
        "passage": {
            "title": "母亲的背影",
            "content": (
                "在我的记忆里，母亲的背影总是忙碌的。\n\n"
                "天还没亮，厨房里就传来锅碗瓢盆的声响。我揉着惺忪的睡眼趴在门边，"
                "看见母亲弓着腰在灶台前忙碌，微弱的灯光把她的影子拉得很长。她转身时"
                '看见我，笑着说："再睡会儿，饭好了叫你。"那背影又转过去，融进了腾腾的热气里。\n\n'
                '上初中后，我开始住校。每次返校，母亲都要送我到村口的车站。'
                '她背着我的书包走在前面，步子不快，却走得很稳。我忽然发现，'
                '她的背不像以前那么直了，头发里也悄悄钻出了几根银丝。'
                '车来了，她把书包递给我，叮嘱道："好好念书，别惦记家。"'
                "我上了车，透过车窗看她的背影，她一直站在那里，直到车拐过弯，看不见了。\n\n"
                "后来我才懂得，母亲的背影里，藏着这世间最深的爱。"
                "它不像言语那样热烈，却如春雨般润物无声。"
                "每一个清晨的忙碌，每一次车站的目送，都是她用行动写下的诗。\n\n"
                "如今，我已经比母亲高了。偶尔和她并肩走的时候，我会下意识地放慢脚步。"
                "因为我知道，这个背影曾经为我撑起过整片天空。"
            ),
        },
        "questions": [
            {
                "type": "choice",
                "stem": "文章主要记叙了母亲的哪两个场景？",
                "options": ["A. 做饭和送别", "B. 洗衣和做饭", "C. 送别和缝补", "D. 做饭和种地"],
                "answer": "A",
                "explanation": "文章通过'天没亮在厨房做饭'和'送我到村口车站'两个场景来表现母爱。",
            },
            {
                "type": "choice",
                "stem": '"那背影又转过去，融进了腾腾的热气里"一句，\"热气\"主要指的是什么？',
                "options": ["A. 厨房里的水蒸气", "B. 母亲忙碌的身影", "C. 家的温暖感觉", "D. 饭菜的香味"],
                "answer": "C",
                "explanation": "这里的'热气'不仅指厨房的水蒸气，更象征着母亲带来的温暖和家的温馨。",
            },
            {
                "type": "essay",
                "stem": "文章结尾说'这个背影曾经为我撑起过整片天空'，请谈谈你对这句话的理解。",
                "options": None,
                "answer": "表达了母亲用辛勤付出为子女创造美好成长环境的深沉母爱，体现了作者的感恩之情。",
                "explanation": "这句话运用了夸张和比喻的手法，'撑起整片天空'形象地写出母亲的无私付出。",
            },
        ],
    },
    {
        "passage": {
            "title": "乡村的四季",
            "content": (
                "乡村的四季，各有各的脾性。\n\n"
                "春天是被燕子衔来的。当第一缕春风拂过田野，沉睡了一冬的土地便开始苏醒。"
                "小草探出嫩绿的脑袋，柳树抽出鹅黄的芽苞。农人们扛着锄头下地，"
                "吆喝声在田埂上此起彼伏。空气里弥漫着泥土的清香，深吸一口，"
                "能尝出春天的甜味。\n\n"
                "夏天是热闹的。蝉在枝头不知疲倦地叫着，池塘里的荷花开了，"
                "红的像火，白的像雪。傍晚时分，家家户户搬出竹椅在院子里纳凉，"
                "大人们摇着蒲扇聊天，孩子们追逐着萤火虫。"
                "夜空中的星星格外明亮，仿佛一伸手就能够到。\n\n"
                "秋天是金色的。稻子熟了，沉甸甸的稻穗弯下了腰。"
                "田野里收割机的轰鸣声和人们的欢笑声交织在一起，奏响了一曲丰收的乐章。"
                "晒谷场上铺满了金黄的谷粒，在阳光下闪着光。"
                "院墙边的柿子树挂满了红灯笼似的果实。\n\n"
                "冬天是安静的。一场大雪过后，整个世界都白了。"
                "屋顶上、树枝上、远处的山峦，都盖上了厚厚的棉被。"
                "孩子们在雪地里堆雪人、打雪仗，笑声震落了树枝上的积雪。"
                "屋里，炉火烧得正旺，一家人围坐在一起，说着闲话，等着过年。\n\n"
                "乡村的四季，是一首永远写不完的诗。"
            ),
        },
        "questions": [
            {
                "type": "choice",
                "stem": "文章按照什么顺序描写乡村的四季？",
                "options": ["A. 时间顺序", "B. 空间顺序", "C. 逻辑顺序", "D. 倒叙顺序"],
                "answer": "A",
                "explanation": "文章按春、夏、秋、冬的时间顺序描写乡村四季的景色和人们的生活。",
            },
            {
                "type": "essay",
                "stem": "请从修辞角度赏析'院墙边的柿子树挂满了红灯笼似的果实'这句话。",
                "options": None,
                "answer": "运用比喻的修辞手法，将柿子比作红灯笼，生动形象地写出了柿子颜色鲜红、挂满枝头的丰收景象。",
                "explanation": "比喻的赏析要点：找本体和喻体，分析形象效果，体会情感。",
            },
        ],
    },
]


def _mock_reading(genre: str, theme: str) -> dict | None:
    family_kw = ["母亲", "母爱", "亲情", "父爱", "爸爸", "妈妈", "家庭"]
    if any(kw in theme for kw in family_kw):
        return MOCK_READING_POOL[0]
    return MOCK_READING_POOL[1]


async def _call_llm_reading(
    grade: str, genre: str, theme: str, word_count: int, question_count: int
) -> dict:
    from openai import AsyncOpenAI

    client = AsyncOpenAI(
        api_key=settings.llm_api_key,
        base_url=settings.llm_base_url,
    )

    user_content = READING_USER_TEMPLATE.format(
        grade=grade,
        genre=genre,
        theme=theme,
        word_count=word_count,
        question_count=question_count,
    )

    response = await client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": READING_SYSTEM_PROMPT},
            {"role": "user", "content": user_content},
        ],
        temperature=0.7,
        max_tokens=3000,
        timeout=90,
    )

    raw = response.choices[0].message.content.strip()
    if raw.startswith("```"):
        raw = raw.strip("`").strip()
        if raw.startswith("json"):
            raw = raw[4:].strip()
    return json.loads(raw)


async def generate_reading(
    grade: str,
    genre: str,
    theme: str,
    word_count: int = 800,
    question_count: int = 4,
) -> dict:
    trace_id = uuid.uuid4().hex[:12]

    if settings.llm_api_key and settings.llm_api_key != "your-api-key":
        try:
            result = await _call_llm_reading(grade, genre, theme, word_count, question_count)
        except Exception:
            result = _mock_reading(genre, theme)
    else:
        result = _mock_reading(genre, theme)

    passage = result["passage"]
    questions = result["questions"][:question_count]

    for i, q in enumerate(questions, 1):
        q["id"] = i

    return {
        "trace_id": trace_id,
        "passage": {
            "title": passage["title"],
            "content": passage["content"],
            "word_count": len(passage["content"]),
        },
        "questions": questions,
    }
