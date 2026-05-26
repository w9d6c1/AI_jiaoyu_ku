# EduMind

初中 AI 智能学习平台 — 教会学生如何思考，而不是替他们完成思考。

## 技术栈

- 后端：FastAPI (Python)
- 前端：Vue 3
- 数据库：PostgreSQL + Neo4j + Redis
- AI：DeepSeek / GPT-4o

## 快速开始

```bash
# 后端
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

## 项目结构

```
edumind/
├── backend/
│   ├── app/
│   │   ├── auth/       # 鉴权模块
│   │   ├── common/     # 公共工具
│   │   └── main.py     # 入口
│   ├── requirements.txt
│   └── .env.example
├── frontend/
├── docker-compose.yml
└── README.md
```
