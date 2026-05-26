import os
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse

from ..auth.deps import get_current_user
from ..common.models import User
from .models import Topic
from .service import (
    get_index,
    get_topic,
    get_topics_list,
    get_prerequisites,
    search_knowledge,
)

router = APIRouter(prefix="/kg", tags=["knowledge-graph"])
IMG_DIR = Path(__file__).parent / "data" / "images"


@router.get("/index")
def index(user: User = Depends(get_current_user)):
    return get_index()


@router.get("/topic/{topic_name:path}")
def topic(topic_name: str, user: User = Depends(get_current_user)):
    data = get_topic(topic_name)
    if not data:
        raise HTTPException(status_code=404, detail="Topic not found")
    return Topic(**data)


@router.get("/topics")
def topics(user: User = Depends(get_current_user)):
    return get_topics_list()


@router.get("/prerequisites/{topic_name:path}")
def prerequisites(topic_name: str, user: User = Depends(get_current_user)):
    prereqs = get_prerequisites(topic_name)
    return {"topic": topic_name, "prerequisites": prereqs}


@router.get("/path")
def path(from_topic: str, to_topic: str, user: User = Depends(get_current_user)):
    """Simple path: returns direct prerequisites chain."""
    prereqs = get_prerequisites(to_topic)
    return {"from": from_topic, "to": to_topic, "requires": prereqs}


@router.get("/search")
def search(q: str, user: User = Depends(get_current_user)):
    if not q:
        return []
    return search_knowledge(q)


@router.get("/images")
def list_images(user: User = Depends(get_current_user)):
    if not IMG_DIR.exists():
        return []
    images = []
    for f in sorted(IMG_DIR.iterdir()):
        if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".bmp"):
            images.append({
                "filename": f.name,
                "size_kb": round(f.stat().st_size / 1024, 1),
            })
    return images


@router.get("/images/{filename:path}")
def get_image(filename: str, user: User = Depends(get_current_user)):
    filepath = IMG_DIR / filename
    if not filepath.exists() or not filepath.is_file():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(str(filepath))
