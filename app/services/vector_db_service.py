# app/services/vector_db_service.py
import chromadb
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from app.core.config import settings

class VectorDBService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorDBService, cls).__new__(cls)
            
            # 1. Khởi tạo client tới ChromaDB đang lưu trên ổ cứng
            client = chromadb.PersistentClient(path=settings.LOCAL_VECTOR_DB_PATH)
            
            # 2. Khởi tạo embedding model local
            embeddings = OllamaEmbeddings(model=settings.OLLAMA_MODEL)
            
            # 3. Tải collection từ local
            vector_store = Chroma(
                client=client,
                collection_name=settings.LOCAL_COLLECTION_NAME,
                embedding_function=embeddings,
            )
            
            cls._instance.retriever = vector_store.as_retriever(search_kwargs={"k": 5})
            print("✅ Đã kết nối thành công tới Vector Database LOCAL.")

        return cls._instance

    def get_retriever(self):
        return self.retriever

vector_db_service = VectorDBService()

def get_vector_db_service():
    return vector_db_service