# app/services/gemini_service.py
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
from typing import List, Dict

class GeminiService:
    def __init__(self, retriever):
        self.retriever = retriever
        
        # Khởi tạo mô hình LLM của Google
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.1,
            convert_system_message_to_human=True
        )
        
        # Template cho prompt, có thêm biến {chat_history}
        prompt_template = """
        Bạn là một trợ lý ảo chuyên nghiệp của ngân hàng.
        Dựa vào lịch sử trò chuyện và nội dung tham khảo dưới đây để trả lời câu hỏi của khách hàng.

        LỊCH SỬ TRÒ CHUYỆN:
        {chat_history}

        NỘI DUNG THAM KHẢO:
        ---
        {context}
        ---

        CÂU HỎI CỦA KHÁCH HÀNG: {question}

        HƯỚNG DẪN:
        - Luôn trả lời bằng tiếng Việt.
        - Trả lời câu hỏi dựa trên ngữ cảnh của cuộc trò chuyện.
        - Nếu nội dung không chứa thông tin liên quan, hãy trả lời: "Tôi không tìm thấy thông tin về vấn đề này trong tài liệu của ngân hàng."
        """
        self.prompt = PromptTemplate.from_template(prompt_template)

    def invoke(self, question: str, history: List[Dict[str, str]]) -> str:
        """
        Thực thi chuỗi RAG có bộ nhớ để nhận câu trả lời.
        """
        # 1. Khởi tạo bộ nhớ cho mỗi lần gọi API
        # memory_key='chat_history' -> LangChain sẽ biết đưa lịch sử vào biến {chat_history}
        # return_messages=True -> Trả về danh sách các đối tượng tin nhắn
        memory = ConversationBufferMemory(
            memory_key='chat_history', 
            return_messages=True
        )
        
        # 2. Nạp lịch sử cũ vào bộ nhớ
        for message in history:
            if message['role'] == 'user':
                memory.chat_memory.add_user_message(message['content'])
            elif message['role'] == 'ai':
                memory.chat_memory.add_ai_message(message['content'])

        # 3. Tạo chain xử lý có tích hợp bộ nhớ
        # Đây là một chain mạnh mẽ của LangChain, chuyên dùng cho chatbot có RAG
        qa_chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=memory,
            combine_docs_chain_kwargs={"prompt": self.prompt}
        )
        
        # 4. Gọi chain với câu hỏi mới
        result = qa_chain.invoke({"question": question})
        return result['answer']