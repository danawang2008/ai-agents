"""
API服务器
提供REST和WebSocket接口
"""
from fastapi import FastAPI, WebSocket
from pydantic import BaseModel

from agent import CustomerServiceAgent


app = FastAPI(title="智能客服API")
agent = CustomerServiceAgent()


class ChatRequest(BaseModel):
    """聊天请求"""
    session_id: str
    user_id: str
    message: str


@app.post("/chat")
async def chat(request: ChatRequest):
    """REST接口 - 同步聊天"""
    result = await agent.chat(
        session_id=request.session_id,
        user_id=request.user_id,
        message=request.message
    )
    return result


@app.websocket("/ws/{session_id}")
async def websocket_chat(websocket: WebSocket, session_id: str):
    """WebSocket接口 - 实时聊天"""
    await websocket.accept()
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_json()
            
            # 处理消息
            result = await agent.chat(
                session_id=session_id,
                user_id=data["user_id"],
                message=data["message"]
            )
            
            # 发送响应
            await websocket.send_json(result)
            
    except Exception as e:
        print(f"WebSocket错误：{e}")
    finally:
        await websocket.close()


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
