# app/api/v1/endpoints/chat.py
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse # Quan trọng: Import StreamingResponse
from app.schemas.chat import ChatRequest
from app.services.vector_db_service import VectorDBService, get_vector_db_service
from app.services.agent_service import AgentService

router = APIRouter()

def get_agent_service(
    vector_db: VectorDBService = Depends(get_vector_db_service)
) -> AgentService:
    return AgentService(retriever=vector_db.get_retriever())

@router.post("/query")
async def handle_chat_query(
    request: ChatRequest,
    agent_service: AgentService = Depends(get_agent_service)
):
    history_as_dicts = [message.dict() for message in request.history]
    
    # Tạo một generator function để stream câu trả lời
    async def stream_generator():
        # Sử dụng phương thức .stream() của chain
        # Đây là phần code từ bước tối ưu hóa streaming
        for chunk in agent_service.stream(
            question=request.question,
            history=history_as_dicts
        ):
            if answer_chunk := chunk.get("answer"):
                yield answer_chunk # Chỉ trả về phần text của câu trả lời

    return StreamingResponse(stream_generator(), media_type="text/plain")