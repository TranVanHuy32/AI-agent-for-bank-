# app/schemas/chat.py
from pydantic import BaseModel
from typing import List, Literal

class ChatMessage(BaseModel):
    """
    Schema định nghĩa một tin nhắn trong lịch sử hội thoại.
    'role' có thể là 'user' (người dùng) hoặc 'ai' (trợ lý).
    """
    role: Literal['user', 'ai']
    content: str

class ChatRequest(BaseModel):
    """
    Schema cho request đầu vào.
    Bao gồm câu hỏi hiện tại và danh sách các tin nhắn trước đó.
    """
    question: str
    history: List[ChatMessage] = []

class ChatResponse(BaseModel):
    """
    Schema cho response trả về.
    """
    answer: str