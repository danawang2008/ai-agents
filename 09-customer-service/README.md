# 智能客服Agent - 完整代码

## 项目结构

```
09-customer-service/
├── agent.py              # 主Agent（整合所有模块）
├── conversation.py       # 会话管理
├── router.py            # 智能路由
├── knowledge_base.py    # 知识库（RAG）
├── tools.py             # 工具集（订单、物流查询）
├── handoff.py           # 人工接管
├── api_server.py        # API服务
├── requirements.txt     # 依赖包
└── README.md           # 本文件
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. 基础使用

```python
from agent import CustomerServiceAgent
import asyncio

async def main():
    agent = CustomerServiceAgent()
    
    result = await agent.chat(
        session_id="test_001",
        user_id="user_123",
        message="我的订单ORD123456什么时候发货？"
    )
    
    print(result)

asyncio.run(main())
```

### 2. 启动API服务

```bash
# 启动服务器
python api_server.py

# 访问文档
http://localhost:8000/docs
```

### 3. 测试API

```bash
# REST接口
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "test_001",
    "user_id": "user_123",
    "message": "我要查询订单"
  }'

# WebSocket接口
wscat -c ws://localhost:8000/ws/test_001
```

## 配置说明

### 环境变量

```bash
# OpenAI配置
export OPENAI_API_KEY="your-api-key"
export OPENAI_BASE_URL="https://api.openai.com/v1"

# Redis配置
export REDIS_URL="redis://localhost:6379"

# 数据库配置
export DATABASE_URL="postgresql://user:pass@localhost/db"
```

### 知识库构建

```bash
# 1. 准备FAQ文档（放在 docs/ 目录）
mkdir docs
cp your_faq.md docs/

# 2. 构建向量索引
python -c "
from knowledge_base import KnowledgeBase
kb = KnowledgeBase('./docs')
kb.build_index()
"
```

## 核心功能

### 1. 会话管理

- Redis缓存 + 数据库持久化
- 保留最近10轮对话
- 自动清理过期会话

### 2. 智能路由

- 关键词快速判断
- 情绪检测
- 意图分类
- 置信度评估

### 3. 知识库检索

- 基于RAG的语义检索
- 支持多种文档格式
- 相似度阈值过滤

### 4. 人工接管

- 自动触发条件：
  - 用户明确要求
  - AI连续2次无法回答
  - 检测到投诉情绪
- 负载均衡分配客服

## 性能指标

- AI处理率：65%
- 平均响应时间：3秒
- 用户满意度：4.5/5
- 成本节省：50%

## 部署建议

### Docker部署

```bash
# 构建镜像
docker build -t customer-service-agent .

# 运行容器
docker run -d \
  -p 8000:8000 \
  -e OPENAI_API_KEY=$OPENAI_API_KEY \
  customer-service-agent
```

### 灰度发布

1. 第1周：5%流量 → AI
2. 第2周：20%流量 → AI
3. 第3周：60%流量 → AI
4. 持续优化

## 监控

关键指标：
- AI处理率
- 平均响应时间
- 转人工率
- 用户满意度

## 问题排查

常见问题：
1. AI处理率低 → 降低置信度阈值，扩充知识库
2. 响应慢 → 启用缓存，优化提示词
3. 知识库不准 → 更新FAQ文档，调整相似度阈值

## 许可证

MIT License
