"""
知识库模块
基于RAG实现客服知识库检索
"""
from typing import List, Dict
from langchain.vectorstores import Chroma
from langchain.embeddings import OpenAIEmbeddings


class KnowledgeBase:
    """客服知识库（RAG）"""
    
    def __init__(self, docs_path: str):
        self.embeddings = OpenAIEmbeddings()
        # 构建向量索引（离线执行一次）
        self.vectorstore = Chroma(
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )
    
    def search(self, query: str, top_k: int = 3) -> List[Dict]:
        """检索相关知识"""
        results = self.vectorstore.similarity_search_with_score(query, k=top_k)
        
        knowledge = []
        for doc, score in results:
            if score > 0.7:  # 相似度阈值
                knowledge.append({
                    "content": doc.page_content,
                    "source": doc.metadata.get("source", ""),
                    "score": score
                })
        
        return knowledge
    
    def format_context(self, knowledge: List[Dict]) -> str:
        """格式化知识为提示词"""
        if not knowledge:
            return ""
        
        context = "参考知识库：\n"
        for i, k in enumerate(knowledge, 1):
            context += f"{i}. {k['content']}\n"
            context += f"   （来源：{k['source']}）\n\n"
        
        return context
