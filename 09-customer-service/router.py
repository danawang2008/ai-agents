"""
智能路由模块
负责判断用户问题应该由AI还是人工处理
"""
import json
from typing import Dict


class SmartRouter:
    """智能路由器"""
    
    def __init__(self, llm):
        self.llm = llm
        
        # 直接转人工的关键词
        self.human_keywords = [
            "人工", "转人工", "投诉", "退款",
            "经理", "客服", "不满意"
        ]
        
        # AI可以处理的意图
        self.ai_intents = [
            "订单查询", "物流查询", "退换货政策",
            "产品咨询", "使用教程", "常见问题"
        ]
    
    def route(self, query: str, session: Dict) -> Dict:
        """
        路由决策
        
        Returns:
            {
                "handler": "ai" | "human",
                "intent": str,
                "confidence": float,
                "reason": str
            }
        """
        # 1. 快速规则判断
        if any(kw in query for kw in self.human_keywords):
            return {
                "handler": "human",
                "intent": "human_request",
                "confidence": 1.0,
                "reason": "用户明确要求人工"
            }
        
        # 2. 情绪检测
        emotion = self._detect_emotion(query)
        if emotion in ["angry", "urgent"]:
            return {
                "handler": "human",
                "intent": "emotion_escalation",
                "confidence": 0.9,
                "reason": f"检测到{emotion}情绪"
            }
        
        # 3. 意图识别
        intent_result = self._classify_intent(query)
        
        # 4. 置信度判断
        if intent_result["confidence"] < 0.6:
            return {
                "handler": "human",
                "intent": "low_confidence",
                "confidence": intent_result["confidence"],
                "reason": "AI置信度不足"
            }
        
        # 5. AI处理
        return {
            "handler": "ai",
            "intent": intent_result["intent"],
            "confidence": intent_result["confidence"],
            "reason": "AI可以处理"
        }
    
    def _classify_intent(self, query: str) -> Dict:
        """意图分类"""
        prompt = f"""
你是意图分类器，判断用户问题的意图。

可选意图：
{', '.join(self.ai_intents)}

用户问题：{query}

返回JSON格式：
{{"intent": "意图名称", "confidence": 0.0-1.0}}
"""
        
        response = self.llm.call(prompt)
        return json.loads(response)
    
    def _detect_emotion(self, query: str) -> str:
        """情绪检测（简化版）"""
        angry_words = ["生气", "愤怒", "差劲", "垃圾", "骗子"]
        urgent_words = ["急", "赶紧", "马上", "立刻"]
        
        if any(w in query for w in angry_words):
            return "angry"
        if any(w in query for w in urgent_words):
            return "urgent"
        
        return "neutral"
