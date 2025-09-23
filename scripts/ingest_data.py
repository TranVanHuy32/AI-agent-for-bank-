# scripts/ingest_data.py
import sys
import os
import shutil

# Thêm thư mục gốc của dự án vào Python path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)

# --- THAY ĐỔI Ở ĐÂY ---
# Thay thế PyPDFDirectoryLoader bằng DirectoryLoader
from langchain_community.document_loaders import DirectoryLoader
# --- KẾT THÚC THAY ĐỔI ---

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from app.core.config import settings

def main():
    DATA_DIR = "./data"
    # Sửa lại để kiểm tra file .txt
    if not os.path.exists(DATA_DIR) or not any(f.endswith('.txt') for f in os.listdir(DATA_DIR)):
        print(f"Thư mục '{DATA_DIR}' trống hoặc không có file .txt. Vui lòng thêm file text vào đó.")
        return

    print("Bắt đầu quá trình nạp dữ liệu từ các file .txt...")

    if os.path.exists(settings.VECTOR_DB_PATH):
        print(f"Đã tìm thấy DB cũ. Đang xóa...")
        shutil.rmtree(settings.VECTOR_DB_PATH)

    # --- THAY ĐỔI Ở ĐÂY ---
    # Sử dụng DirectoryLoader để đọc tất cả các file .txt trong thư mục data
    loader = DirectoryLoader(DATA_DIR, glob="**/*.txt", show_progress=True)
    # --- KẾT THÚC THAY ĐỔI ---
    
    documents = loader.load()
    print(f"1. Đã tải {len(documents)} tài liệu từ các file .txt.")

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    print(f"2. Đã chia tài liệu thành {len(docs)} đoạn văn bản.")

    print("3. Đang khởi tạo mô hình embedding của Google...")
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/text-embedding-004",
        google_api_key=settings.GOOGLE_API_KEY
    )

    print("4. Đang tạo cơ sở dữ liệu vector...")
    db = FAISS.from_documents(docs, embeddings)
    db.save_local(settings.VECTOR_DB_PATH)
    
    print(f"✅ Hoàn tất! Đã lưu DB vào '{settings.VECTOR_DB_PATH}'")

if __name__ == "__main__":
    main()