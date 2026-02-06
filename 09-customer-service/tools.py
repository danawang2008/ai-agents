"""
工具模块
提供订单查询、物流查询等功能
"""
from typing import Dict, Optional


class OrderTool:
    """订单查询工具"""
    
    def __init__(self, order_api):
        self.api = order_api
    
    def search_order(self, order_id: str = None, phone: str = None) -> Dict:
        """查询订单"""
        try:
            if order_id:
                order = self.api.get_order(order_id)
            elif phone:
                orders = self.api.get_orders_by_phone(phone)
                order = orders[0] if orders else None
            else:
                return {"error": "需要提供订单号或手机号"}
            
            if not order:
                return {"error": "未找到订单"}
            
            return {
                "order_id": order.id,
                "status": self._translate_status(order.status),
                "items": [item.name for item in order.items],
                "total": order.total,
                "create_time": order.create_time.strftime("%Y-%m-%d %H:%M"),
            }
        except Exception as e:
            return {"error": f"查询失败：{str(e)}"}
    
    def _translate_status(self, status: str) -> str:
        """状态翻译"""
        status_map = {
            "pending": "待支付",
            "paid": "已支付",
            "shipped": "已发货",
            "delivered": "已送达",
            "cancelled": "已取消",
        }
        return status_map.get(status, status)
    
    def format_result(self, result: Dict) -> str:
        """格式化查询结果"""
        if "error" in result:
            return f"❌ {result['error']}"
        
        return f"""
✅ 订单信息：
- 订单号：{result['order_id']}
- 状态：{result['status']}
- 商品：{', '.join(result['items'])}
- 金额：¥{result['total']}
- 下单时间：{result['create_time']}
"""


class LogisticsTool:
    """物流查询工具"""
    
    def __init__(self, logistics_api):
        self.api = logistics_api
    
    def track(self, tracking_number: str) -> Dict:
        """查询物流信息"""
        try:
            info = self.api.get_logistics(tracking_number)
            return {
                "tracking_number": tracking_number,
                "carrier": info.carrier,
                "status": info.status,
                "timeline": info.timeline
            }
        except Exception as e:
            return {"error": f"查询失败：{str(e)}"}
