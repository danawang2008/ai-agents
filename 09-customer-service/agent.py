"""
智能客服Agent主模块
整合会话管理、路由、知识库、工具调用
"""
import re
from typing import Dict, List, Optional
from openai import ChatOpenAI

from conversation import ConversationManager
from router import SmartRouter
from knowledge_base import KnowledgeBase
from tools import OrderTool


class CustomerServiceAgent:
    """智能客服Agent"""
    
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4-turbo")
        self.conversation_mgr = ConversationManager(redis, db)
        self.router = SmartRouter(self.llm)
        self.knowledge_base = KnowledgeBase("./docs")
        self.order_tool = OrderTool(order_api)
        
        self.system_prompt = """
你是专业的电商客服，友好、耐心、高效。

原则：基于知识库回答，不确定时建议转人工，检测到订单号时主动查询。
禁止：承诺未授权的退款、泄露用户信息、讨论无关话题。
"""
    
    async def chat(self, session_id: str, user_id: str, message: str) -> Dict:
        """处理用户消息"""
        # 1. 获取会话
        session = self.conversation_mgr.get_session(session_id)
        self.conversation_mgr.add_message(session_id, "user", message)
        
        # 2. 智能路由
        route_result = self.router.route(message, session)
        
        # 3. 判断是否转人工
        if route_result["handler"] == "human":
            return {
                "response": "正在为您转接人工客服，请稍候...",
                "handler": "human",
                "reason": route_result["reason"]
            }
        
        # 4. AI处理
        response = await self._handle_with_ai(session_id, message, session)
        self.conversation_mgr.add_message(session_id, "assistant", response)
        
        return {
            "response": response,
            "handler": "ai",
            "suggestions": self._generate_suggestions(route_result["intent"])
        }
    
    async def _handle_with_ai(self, session_id: str, message: str, session: Dict) -> str:
        """AI处理逻辑"""
        # 1. 查询订单（如果有订单号）
        order_info = self._extract_and_query_order(message)
        
        # 2. 检索知识库
        knowledge = self.knowledge_base.search(message)
        
        # 3. 构建提示词
        prompt = self._build_prompt(message, session, order_info, knowledge)
        
        # 4. 调用LLM
        response = await self.llm.acall(prompt)
        return response
    
    def _extract_and_query_order(self, message: str) -> Optional[str]:
        """提取并查询订单信息"""
        # 提取订单号（假设格式：ORD开头+数字）
        order_pattern = r'(ORD\d+)'
        match = re.search(order_pattern, message)
        
        if match:
            order_id = match.group(1)
            result = self.order_tool.search_order(order_id=order_id)
            return self.order_tool.format_result(result)
        
        return None
    
    def _build_prompt(self, message: str, session: Dict, 
                      order_info: Optional[str], knowledge: List[Dict]) -> str:
        """构建完整提示词"""
        prompt = self.system_prompt + "\n\n"
        
        # 对话历史
        history = self.conversation_mgr.get_context_prompt(session["session_id"])
        if history:
            prompt += history + "\n"
        
        # 订单信息
        if order_info:
            prompt += f"订单查询结果：\n{order_info}\n\n"
        
        # 知识库
        if knowledge:
            prompt += "参考知识库：\n"
            for i, k in enumerate(knowledge, 1):
                prompt += f"{i}. {k['content']}\n"
            prompt += "\n"
        
        # 当前问题
        prompt += f"用户问题：{message}\n\n请回答："
        return prompt
    
    def _generate_suggestions(self, intent: str) -> List[str]:
        """生成快捷回复建议"""
        suggestions_map = {
            "订单查询": ["查看物流", "申请退款", "联系人工"],
            "物流查询": ["查看详情", "催促发货", "联系人工"],
            "退换货政策": ["申请退货", "查看订单", "联系人工"],
            "产品咨询": ["查看详情", "相似推荐", "联系人工"],
        }
        return suggestions_map.get(intent, ["联系人工"])


# 使用示例
if __name__ == "__main__":
    import asyncio
    
    async def main():
        agent = CustomerServiceAgent()
        
        # 测试对话
        result = await agent.chat(
            session_id="test_001",
            user_id="user_123",
            message="我的订单ORD123456什么时候发货？"
        )
        
        print(f"响应：{result['response']}")
        print(f"处理方式：{result['handler']}")
        print(f"建议：{result['suggestions']}")
    
    asyncio.run(main())
