"""
Configuration settings for Support Intelligence System
"""

import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent


class SupportSettings(BaseSettings):
    """Support Intelligence System settings"""
    
    # OpenAI Configuration
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    openai_embedding_model: str = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")
    
    # Pinecone Configuration
    pinecone_api_key: str = os.getenv("PINECONE_API_KEY", "")
    pinecone_environment: str = os.getenv("PINECONE_ENVIRONMENT", "")
    pinecone_index_name: str = os.getenv("PINECONE_INDEX_NAME", "support-docs")
    pinecone_index_dimension: int = int(os.getenv("PINECONE_INDEX_DIMENSION", "1536"))
    pinecone_namespace: str = os.getenv("PINECONE_NAMESPACE", "product-docs")
    
    # LangSmith Configuration
    langchain_tracing_v2: bool = os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true"
    langchain_api_key: str = os.getenv("LANGCHAIN_API_KEY", "")
    langchain_project: str = os.getenv("LANGCHAIN_PROJECT", "support-intelligence")
    
    # Application Configuration
    environment: str = os.getenv("ENVIRONMENT", "development")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Vector Search Configuration
    vector_search_top_k: int = int(os.getenv("VECTOR_SEARCH_TOP_K", "3"))
    similarity_threshold: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.7"))
    
    # Context Configuration
    max_conversation_history: int = int(os.getenv("MAX_CONVERSATION_HISTORY", "10"))
    session_timeout_minutes: int = int(os.getenv("SESSION_TIMEOUT_MINUTES", "30"))
    
    # Data paths
    data_dir: Path = PROJECT_ROOT / "data"
    product_docs_file: Path = data_dir / "product_docs.json"
    orders_file: Path = data_dir / "orders.json"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


support_settings = SupportSettings()


