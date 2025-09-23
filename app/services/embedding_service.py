# app/services/embedding_service.py
import os # Giữ lại os phòng trường hợp cần, nhưng không dùng để xác định service type chính
from typing import List, Optional, Dict, Any

# Quan trọng: Import settings TỪ CONFIG trước. 
# Điều này đảm bảo rằng các biến môi trường từ .env đã được nạp bởi pydantic-settings.
from app.core.config import settings 

# Bây giờ, dựa vào settings.embedding_service đã được nạp, ta mới quyết định import thư viện nào.

if settings.embedding_service == "api":
    try:
        from openai import OpenAI
    except ImportError:
        raise ImportError("Vui lòng cài đặt thư viện openai: pip install openai")
elif settings.embedding_service == "local":
    try:
        from sentence_transformers import SentenceTransformer
    except ImportError:
        raise ImportError("Vui lòng cài đặt thư viện sentence-transformers: pip install sentence-transformers")
else:
    # Nếu giá trị từ settings không phải 'api' hoặc 'local', thì thông báo lỗi.
    # Điều này có nghĩa là biến EMBEDDING_SERVICE trong .env hoặc config của bạn có giá trị sai.
    raise ValueError(f"Cấu hình EMBEDDING_SERVICE không hợp lệ: '{settings.embedding_service}'. Chỉ hỗ trợ 'api' hoặc 'local'.")

class EmbeddingService:
    def __init__(self):
        # Sử dụng settings object đã được nạp và xác thực.
        self.service_type = settings.embedding_service
        self.vector_dimension = settings.vector_dimension

        print(f"--- Khởi tạo Embedding Service ---")
        print(f"  Loại dịch vụ: {self.service_type}")
        
        if self.service_type == "api":
            # Kiểm tra các biến cấu hình cần thiết cho API
            if not settings.embedding_api_key or not settings.embedding_api_endpoint:
                raise ValueError("Khi EMBEDDING_SERVICE='api', vui lòng cung cấp EMBEDDING_API_KEY và EMBEDDING_API_ENDPOINT trong .env")
            
            # Khởi tạo OpenAI client
            self.client = OpenAI(
                api_key=settings.embedding_api_key,
                base_url=settings.embedding_api_endpoint # Sử dụng base_url cho endpoint tùy chỉnh
            )
            # Lấy tên model từ config
            self.model_name = settings.embedding_model 
            print(f"  Endpoint: {settings.embedding_api_endpoint}")
            print(f"  Model: {self.model_name}")

        elif self.service_type == "local":
            # Logic cho local embedding service initialization
            if not settings.embedding_model:
                 raise ValueError("Khi EMBEDDING_SERVICE='local', vui lòng cung cấp EMBEDDING_MODEL trong .env")
            try:
                self.model = SentenceTransformer(settings.embedding_model)
                local_model_dimension = self.model.get_sentence_embedding_dimension()
                print(f"  Model: {settings.embedding_model}")
                print(f"  Model Dimension: {local_model_dimension}")
                # Cập nhật dimension nếu nó khác với cấu hình sẵn
                if self.vector_dimension != local_model_dimension:
                    print(f"  Cảnh báo: VECTOR_DIMENSION ({self.vector_dimension}) trong .env không khớp với dimension của model '{settings.embedding_model}' ({local_model_dimension}). Sử dụng dimension của model.")
                    self.vector_dimension = local_model_dimension 
            except Exception as e:
                raise RuntimeError(f"Không thể tải mô hình embedding local '{settings.embedding_model}': {e}")
        
        # 'else' case đã được xử lý ở module-level import. 
        # Nếu code chạy đến đây, service_type chắc chắn là 'api' hoặc 'local'.
        print(f"  Cấu hình Dimension: {self.vector_dimension}")
        print(f"----------------------------------")


    def get_embedding(self, text: str) -> List[float]:
        """
        Lấy vector embedding cho một đoạn văn bản.
        """
        if not text:
            return [0.0] * self.vector_dimension 

        if self.service_type == "api":
            try:
                response = self.client.embeddings.create(
                    input=text,
                    model=self.model_name 
                )
                embedding = response.data[0].embedding
                
                # Kiểm tra dimension và cập nhật nếu cần thiết
                if len(embedding) != self.vector_dimension:
                    print(f"Cảnh báo: Dimension của embedding trả về từ API ({len(embedding)}) không khớp với VECTOR_DIMENSION ({self.vector_dimension}) đã cấu hình. Sử dụng dimension trả về từ API.")
                    self.vector_dimension = len(embedding) # Cập nhật dimension của service
                
                return embedding

            except Exception as e:
                print(f"Lỗi khi gọi OpenAI Embedding API: {e}")
                return [0.0] * self.vector_dimension 

        elif self.service_type == "local":
            try:
                embedding = self.model.encode(text).tolist()
                # Kiểm tra dimension và cập nhật nếu cần thiết
                if len(embedding) != self.vector_dimension:
                    print(f"Cảnh báo: Dimension của embedding local ({len(embedding)}) không khớp với VECTOR_DIMENSION ({self.vector_dimension}). Sử dụng dimension trả về từ model.")
                    self.vector_dimension = len(embedding)
                return embedding
            except Exception as e:
                print(f"Lỗi khi tạo embedding cục bộ: {e}")
                return [0.0] * self.vector_dimension
        
        # Fallback nếu có lỗi
        return [0.0] * self.vector_dimension 


# --- Tạo một instance duy nhất của EmbeddingService ---
# Instance này sẽ được import và sử dụng bởi các service khác (như VectorDBService)
embedding_service = EmbeddingService()