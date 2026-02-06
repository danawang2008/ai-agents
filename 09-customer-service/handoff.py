"""
人工接管模块
负责AI与人工客服的协同工作
"""
from typing import Dict, List


class HandoffManager:
    """人工接管管理器"""
    
    def should_handoff(self, session: Dict, route: Dict) -> bool:
        """判断是否需要人工接管"""
        # 1. 用户明确要求
        if route["handler"] == "human":
            return True
        
        # 2. AI连续无法回答（2次以上）
        if self._count_consecutive_failures(session) >= 2:
            return True
        
        # 3. 检测到投诉或愤怒情绪
        if self._is_complaint(session):
            return True
        
        return False
    
    def _count_consecutive_failures(self, session: Dict) -> int:
        """统计连续失败次数"""
        history = session["history"][-6:]  # 最近3轮
        
        failures = 0
        for msg in reversed(history):
            if msg["role"] == "assistant":
                if "不确定" in msg["content"] or "转人工" in msg["content"]:
                    failures += 1
                else:
                    break
        
        return failures
    
    def _is_complaint(self, session: Dict) -> bool:
        """检测是否为投诉"""
        complaint_keywords = ["投诉", "不满意", "差评", "退款"]
        recent_messages = [m["content"] for m in session["history"][-3:]]
        
        for msg in recent_messages:
            if any(kw in msg for kw in complaint_keywords):
                return True
        
        return False
    
    def assign_agent(self, session_id: str) -> Dict:
        """分配人工客服（负载均衡）"""
        available_agents = self._get_available_agents()
        
        if not available_agents:
            return {"success": False, "message": "当前无客服在线"}
        
        # 选择接待量最少的客服
        agent = min(available_agents, key=lambda a: a.active_sessions)
        self._assign_session(session_id, agent.id)
        
        return {
            "success": True,
            "agent_id": agent.id,
            "agent_name": agent.name,
            "message": f"已转接客服{agent.name}"
        }
    
    def _get_available_agents(self) -> List:
        """获取在线客服列表"""
        # 实际实现需要查询数据库
        pass
    
    def _assign_session(self, session_id: str, agent_id: str):
        """分配会话给客服"""
        # 实际实现需要更新数据库
        pass


class CollaborativeMode:
    """AI与人工协同"""
    
    def __init__(self, knowledge_base, order_tool):
        self.knowledge_base = knowledge_base
        self.order_tool = order_tool
    
    def assist_human_agent(self, user_message: str) -> Dict:
        """为人工客服提供实时辅助"""
        # 1. 知识库检索
        knowledge = self.knowledge_base.search(user_message)
        
        # 2. 订单信息提取
        order_info = self._extract_and_query_order(user_message)
        
        # 3. 回复建议
        suggestions = self._generate_reply_suggestions(user_message, knowledge)
        
        return {
            "knowledge": knowledge,       # 参考知识
            "suggestions": suggestions,   # 回复建议
            "order_info": order_info,     # 订单信息
        }
    
    def _extract_and_query_order(self, message: str):
        """提取并查询订单"""
        import re
        order_pattern = r'(ORD\d+)'
        match = re.search(order_pattern, message)
        
        if match:
            order_id = match.group(1)
            return self.order_tool.search_order(order_id=order_id)
        
        return None
    
    def _generate_reply_suggestions(self, message: str, knowledge: List[Dict]) -> List[str]:
        """生成回复建议"""
        if not knowledge:
            return ["让我为您详细解答", "请稍等，我帮您查询", "转相关部门处理"]
        
        # 基于知识库生成建议
        suggestions = []
        for k in knowledge[:2]:
            suggestions.append(k['content'][:50] + "...")
        
        return suggestions
