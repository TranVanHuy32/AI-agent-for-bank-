# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware # Quan trọng: Import middleware
from app.api.v1.api_router import api_router

app = FastAPI(
    title="Banking AI Agent API",
    version="1.0.0"
)

# --- THÊM ĐOẠN CODE NÀY ---
# Cấu hình CORS để cho phép frontend gọi đến
# origins = ["*"] nghĩa là cho phép tất cả các nguồn gốc
origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# --- KẾT THÚC ĐOẠN CODE THÊM ---


# Phần còn lại của file giữ nguyên
app.include_router(api_router, prefix="/api/v1")

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the Banking AI Agent API"}