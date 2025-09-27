# scripts/ingest_data.py
import sys, os, shutil
import chromadb
from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import OllamaEmbeddings # Dùng embedding local
from langchain_community.vectorstores import Chroma
from app.core.config import settings

# Thêm đường dẫn dự án
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(project_root)

def main():
    DATA_DIR = "./data"
    print("Bắt đầu quá trình nạp dữ liệu vào ChromaDB LOCAL...")

    # Xóa DB cũ nếu có để tạo lại
    if os.path.exists(settings.LOCAL_VECTOR_DB_PATH):
        print(f"Đã tìm thấy DB cũ. Đang xóa...")
        shutil.rmtree(settings.LOCAL_VECTOR_DB_PATH)

    # 1. Tải và xử lý file text như cũ
    loader = DirectoryLoader(DATA_DIR, glob="**/*.txt", show_progress=True)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)
    print(f"Đã xử lý xong {len(docs)} đoạn văn bản.")

    # 2. Khởi tạo mô hình embedding chạy bằng Ollama
    print(f"Đang khởi tạo embedding model: {settings.OLLAMA_MODEL}...")
    embeddings = OllamaEmbeddings(model=settings.OLLAMA_MODEL)
    
    # 3. Khởi tạo ChromaDB client để lưu dữ liệu local
    client = chromadb.PersistentClient(path=settings.LOCAL_VECTOR_DB_PATH)
    
    # 4. Nạp dữ liệu vào ChromaDB local
    print(f"Đang nạp dữ liệu vào collection '{settings.LOCAL_COLLECTION_NAME}'...")
    Chroma.from_documents(
        client=client,
        collection_name=settings.LOCAL_COLLECTION_NAME,
        documents=docs,
        embedding=embeddings,
    )
    
    print(f"✅ Hoàn tất! Đã lưu thành công Vector DB vào '{settings.LOCAL_VECTOR_DB_PATH}'.")

if __name__ == "__main__":
    main()