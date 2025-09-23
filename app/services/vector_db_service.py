# app/services/vector_db_service.py
import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from app.core.config import settings

class VectorDBService:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(VectorDBService, cls).__new__(cls)
            if not os.path.exists(settings.VECTOR_DB_PATH):
                raise FileNotFoundError(f"Không tìm thấy Vector DB. Vui lòng chạy script 'scripts/ingest_data.py' trước.")
            
            cls._instance.embeddings = GoogleGenerativeAIEmbeddings(
                model="models/text-embedding-004",
                google_api_key=settings.GOOGLE_API_KEY
            )
            cls._instance.db = FAISS.load_local(
                settings.VECTOR_DB_PATH,
                cls._instance.embeddings,
                allow_dangerous_deserialization=True
            )
            cls._instance.retriever = cls._instance.db.as_retriever(search_kwargs={"k": 5})
        return cls._instance

    def get_retriever(self):
        return self.retriever

vector_db_service = VectorDBService()

def get_vector_db_service():
    return vector_db_service