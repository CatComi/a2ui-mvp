"""
A2UI MVP Server - FastAPI 后端服务

提供：
- SSE 流式响应
- 静态文件服务
- CORS 支持
"""

import os
import json
import logging
from typing import Optional
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from a2ui_agent import A2UIAgent, get_restaurant_booking_example, get_login_form_example, get_survey_form_example

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# FastAPI 应用
app = FastAPI(
    title="A2UI MVP Server",
    description="Agent-to-UI 最小可行实现后端",
    version="0.1.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境应限制
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Agent 实例
agent: Optional[A2UIAgent] = None


# ============ 数据模型 ============

class ChatRequest(BaseModel):
    """聊天请求"""
    message: str
    session_id: Optional[str] = None
    use_example: Optional[str] = None  # 预设示例名称


class ChatResponse(BaseModel):
    """聊天响应"""
    status: str
    message: str


# ============ API 端点 ============

@app.on_event("startup")
async def startup():
    """启动时初始化"""
    global agent
    
    api_key = os.getenv("LLM_API_KEY", "")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4o-mini")
    
    agent = A2UIAgent(
        api_key=api_key,
        base_url=base_url,
        model=model
    )
    
    logger.info(f"A2UI Agent 初始化完成")
    logger.info(f"  - API URL: {base_url}")
    logger.info(f"  - Model: {model}")
    logger.info(f"  - API Key: {'已配置' if api_key else '未配置（将使用预设示例）'}")


@app.get("/")
async def root():
    """根路径"""
    return {
        "name": "A2UI MVP Server",
        "version": "0.1.0",
        "status": "running",
        "endpoints": {
            "chat": "/api/chat",
            "examples": "/api/examples",
            "health": "/health"
        }
    }


@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy"}


@app.get("/api/examples")
async def get_examples():
    """获取预设示例列表"""
    return {
        "examples": [
            {
                "id": "restaurant_booking",
                "name": "餐厅预订表单",
                "description": "包含日期、时间、人数的预订表单"
            },
            {
                "id": "login_form",
                "name": "登录表单",
                "description": "包含邮箱、密码的登录界面"
            },
            {
                "id": "survey_form",
                "name": "调查问卷",
                "description": "包含多选、滑块的满意度调查"
            }
        ]
    }


@app.post("/api/chat")
async def chat(request: ChatRequest):
    """
    处理聊天请求，返回 A2UI 消息流
    
    使用 Server-Sent Events (SSE) 返回流式响应
    """
    async def generate():
        try:
            # 检查是否使用预设示例
            if request.use_example:
                example_map = {
                    "restaurant_booking": get_restaurant_booking_example(),
                    "login_form": get_login_form_example(),
                    "survey_form": get_survey_form_example()
                }
                
                if request.use_example in example_map:
                    messages = example_map[request.use_example]
                    for msg in messages:
                        yield f"data: {json.dumps(msg, ensure_ascii=False)}\n\n"
                    yield "data: [DONE]\n\n"
                    return
                else:
                    yield f"data: {json.dumps({'error': 'Unknown example'}, ensure_ascii=False)}\n\n"
                    return
            
            # 使用 Agent 生成
            if not agent or not agent.api_key:
                # 未配置 API key，返回提示
                from a2ui_schema import A2UIBuilder
                builder = A2UIBuilder(surface_id="main")
                builder.add_column("root", ["title", "message", "hint"])
                builder.add_text("title", "⚠️ 未配置 LLM", usage_hint="h2")
                builder.add_text("message", "请配置环境变量 LLM_API_KEY 以启用 AI 生成功能")
                builder.add_text("hint", "提示：可以使用 /api/examples 的预设示例进行测试", usage_hint="caption")
                
                for msg in builder.build_messages("root"):
                    yield f"data: {json.dumps(msg, ensure_ascii=False)}\n\n"
                yield "data: [DONE]\n\n"
                return
            
            # 调用 Agent
            async for msg in agent.chat(request.message):
                yield f"data: {json.dumps(msg, ensure_ascii=False)}\n\n"
            
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            logger.error(f"处理请求失败: {e}", exc_info=True)
            error_msg = {
                "error": str(e),
                "type": type(e).__name__
            }
            yield f"data: {json.dumps(error_msg, ensure_ascii=False)}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


# ============ 开发服务器 ============

if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "3000"))
    
    logger.info(f"🚀 A2UI MVP Server 启动中...")
    logger.info(f"📍 http://localhost:{port}")
    logger.info(f"📖 API 文档: http://localhost:{port}/docs")
    
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=port,
        reload=True,
        log_level="info"
    )
