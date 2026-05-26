import json
import os
from pathlib import Path

DATA_DIR = Path(__file__).parent / "data"


def _load_all_topics() -> list[dict]:
    topics = []
    for f in sorted(DATA_DIR.iterdir()):
        if not f.name.endswith(".json") or f.name == "_index.json":
            continue
        with open(f, "r", encoding="utf-8") as fh:
            topics.append(json.load(fh))
    return topics


def get_index() -> list[dict]:
    index_path = DATA_DIR / "_index.json"
    if index_path.exists():
        with open(index_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def get_topics_list() -> list[str]:
    return [t["name"] for t in _load_all_topics()]


def get_topic(name: str) -> dict | None:
    for topic in _load_all_topics():
        if topic["name"] == name:
            return topic
    return None


def search_knowledge(query: str) -> list[dict]:
    query = query.lower()
    results = []
    for topic in _load_all_topics():
        for mod in topic.get("modules", []):
            for kp in mod.get("knowledge_points", []):
                if query in kp["name"].lower() or query in kp.get("content", "").lower():
                    results.append({
                        "topic": topic["name"],
                        "module": mod["name"],
                        "knowledge_point": kp["name"],
                        "content": kp.get("content", "")[:200],
                    })
    return results


def get_prerequisites(topic_name: str) -> list[str]:
    """Return prerequisite topics for a given topic."""
    PREREQ_MAP = {
        "专题01 数与式": [],
        "专题02  方程与不等式": ["专题01 数与式"],
        "专题03 平面直角坐标系与函数": ["专题01 数与式"],
        "专题04  一次函数": ["专题03 平面直角坐标系与函数"],
        "专题05 反比例函数": ["专题04  一次函数"],
        "专题06  二次函数": ["专题04  一次函数"],
        "专题07  图形的初步认识": [],
        "专题08 三角形及全等三角形": ["专题07  图形的初步认识"],
        "专题09 特殊三角形(含勾股定理)": ["专题08 三角形及全等三角形"],
        "专题10 相似三角形": ["专题09 特殊三角形(含勾股定理)"],
        "专题11 锐角三角函数": ["专题09 特殊三角形(含勾股定理)", "专题10 相似三角形"],
        "专题12  多边形与平行四边形": ["专题08 三角形及全等三角形"],
        "专题13 特殊平行四边形": ["专题12  多边形与平行四边形"],
        "专题14  圆的概念及性质": ["专题12  多边形与平行四边形"],
        "专题15  与圆有关的位置关系": ["专题14  圆的概念及性质"],
        "专题16  与圆有关的计算": ["专题14  圆的概念及性质"],
        "专题17  图形的平移，旋转与轴对称": ["专题07  图形的初步认识"],
        "专题18 投影与视图": ["专题17  图形的平移，旋转与轴对称"],
        "专题19统计与概率": ["专题01 数与式"],
    }
    return PREREQ_MAP.get(topic_name, [])
