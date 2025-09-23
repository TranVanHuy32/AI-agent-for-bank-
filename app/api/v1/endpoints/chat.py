# app/api/v1/endpoints/chat.py
from fastapi import APIRouter, Depends
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.vector_db_service import VectorDBService, get_vector_db_service
from app.services.gemini_service import GeminiService

router = APIRouter()

# Hàm dependency để khởi tạo GeminiService
def get_gemini_service(
    vector_db: VectorDBService = Depends(get_vector_db_service)
) -> GeminiService:
    retriever = vector_db.get_retriever()
    return GeminiService(retriever=retriever)

@router.post("/query", response_model=ChatResponse)
async def handle_chat_query(
    request: ChatRequest,
    gemini_service: GeminiService = Depends(get_gemini_service)
) -> ChatResponse:
    """
    Endpoint nhận câu hỏi và lịch sử trò chuyện, trả về câu trả lời từ AI.
    """
    # Chuyển đổi history từ Pydantic model sang dạng dict để service xử lý
    history_as_dicts = [message.dict() for message in request.history]
    
    answer = gemini_service.invoke(
        question=request.question,
        history=history_as_dicts
    )
    
    return ChatResponse(answer=answer)