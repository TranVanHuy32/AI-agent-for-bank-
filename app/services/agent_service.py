# app/services/agent_service.py
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from typing import List, Dict

class AgentService:
    def __init__(self, retriever):
        self.retriever = retriever
        self.llm = ChatOllama(model=settings.OLLAMA_MODEL)
        
        self.prompt = PromptTemplate.from_template(
            """
            Bạn là một trợ lý ảo chuyên nghiệp của ngân hàng.
            Dựa vào lịch sử trò chuyện và nội dung tham khảo dưới đây để trả lời câu hỏi của khách hàng.

            LỊCH SỬ TRÒ CHUYỆN:
            {chat_history}

            NỘI DUNG THAM KHẢO:
            ---
            {context}
            ---

            CÂU HỎI CỦA KHÁCH HÀNG: {question}
            """
        )

    # --- ĐÂY LÀ PHẦN BỊ THIẾU ---
    # Phương thức này sẽ tạo chain và trả về một luồng dữ liệu (stream)
    def stream(self, question: str, history: List[Dict[str, str]]):
        """
        Tạo và thực thi chain với bộ nhớ, trả về một generator stream.
        """
        memory = ConversationBufferMemory(
            memory_key='chat_history', 
            return_messages=True
        )
        
        for message in history:
            if message['role'] == 'user':
                memory.chat_memory.add_user_message(message['content'])
            elif message['role'] == 'ai':
                memory.chat_memory.add_ai_message(message['content'])

        # Tạo chain xử lý
        rag_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": self.prompt}
        )
        
        # Trả về một generator bằng cách gọi .stream() trên chain
        return rag_chain.stream({"question": question})