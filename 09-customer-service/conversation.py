"""
会话管理模块
负责管理用户会话的上下文、历史记录
"""
from typing import Dict
from datetime import datetime
import json


class ConversationManager:
    """会话管理器"""
    
    def __init__(self, redis_client, db_session):
        self.redis = redis_client
        self.db = db_session
        self.max_history = 10  # 保留最近10轮对话
    
    def get_session(self, session_id: str) -> Dict:
        """获取会话上下文"""
        # 1. 从Redis获取（快）
        cached = self.redis.get(f"session:{session_id}")
        if cached:
            return json.loads(cached)
        
        # 2. 从数据库加载（慢）
        session = self.db.query(Session).filter_by(id=session_id).first()
        if session:
            context = {
                "session_id": session_id,
                "history": session.history[-self.max_history:],
                "metadata": session.metadata,
            }
            # 写入缓存
            self.redis.setex(f"session:{session_id}", 3600, json.dumps(context))
            return context
        
        return self.create_session(session_id)
    
    def add_message(self, session_id: str, role: str, content: str):
        """添加消息到历史"""
        session = self.get_session(session_id)
        session["history"].append({
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        })
        
        # 只保留最近N轮
        if len(session["history"]) > self.max_history * 2:
            session["history"] = session["history"][-self.max_history * 2:]
        
        # 更新缓存
        self.redis.setex(f"session:{session_id}", 3600, json.dumps(session))
    
    def get_context_prompt(self, session_id: str) -> str:
        """生成上下文提示词"""
        session = self.get_session(session_id)
        history = session["history"][-6:]  # 最近3轮对话
        
        if not history:
            return ""
        
        context = "对话历史：\n"
        for msg in history:
            role = "用户" if msg["role"] == "user" else "客服"
            context += f"{role}：{msg['content']}\n"
        
        return context
    
    def create_session(self, session_id: str) -> Dict:
        """创建新会话"""
        session = {
            "session_id": session_id,
            "history": [],
            "metadata": {},
            "created_at": datetime.now().isoformat()
        }
        return session
