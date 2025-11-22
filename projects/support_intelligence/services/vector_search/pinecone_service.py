"""
Pinecone Vector Search Service
Handles document embeddings and semantic search
"""

import logging
from typing import List, Dict, Optional
from pinecone import Pinecone, ServerlessSpec
from langchain_openai import OpenAIEmbeddings
from ...config.settings import support_settings

logger = logging.getLogger(__name__)


class PineconeVectorSearch:
    """Vector search service using Pinecone"""
    
    def __init__(self):
        """Initialize Pinecone client and embeddings"""
        self.settings = support_settings
        
        # Initialize Pinecone
        self.pc = Pinecone(api_key=self.settings.pinecone_api_key)
        
        # Initialize embeddings model
        self.embeddings = OpenAIEmbeddings(
            api_key=self.settings.openai_api_key,
            model=self.settings.openai_embedding_model
        )
        
        self.index = None
        self._ensure_index()
        
        logger.info("Pinecone Vector Search initialized")
    
    def _ensure_index(self):
        """Ensure Pinecone index exists"""
        try:
            index_name = self.settings.pinecone_index_name
            
            # Check if index exists
            existing_indexes = [idx.name for idx in self.pc.list_indexes()]
            
            if index_name not in existing_indexes:
                logger.info(f"Creating Pinecone index: {index_name}")
                
                # Create serverless index
                self.pc.create_index(
                    name=index_name,
                    dimension=self.settings.pinecone_index_dimension,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region="us-east-1"
                    )
                )
                logger.info(f"Index {index_name} created successfully")
            
            # Connect to index
            self.index = self.pc.Index(index_name)
            logger.info(f"Connected to index: {index_name}")
            
        except Exception as e:
            logger.error(f"Error ensuring index: {str(e)}")
            raise
    
    def upsert_documents(self, documents: List[Dict[str, str]]) -> int:
        """
        Upsert documents into Pinecone
        
        Args:
            documents: List of documents with 'id', 'text', and optional metadata
            
        Returns:
            Number of documents upserted
        """
        try:
            vectors = []
            
            for doc in documents:
                doc_id = doc["id"]
                text = doc["text"]
                metadata = doc.get("metadata", {})
                
                # Generate embedding
                embedding = self.embeddings.embed_query(text)
                
                # Add text to metadata for retrieval
                metadata["text"] = text
                
                vectors.append({
                    "id": doc_id,
                    "values": embedding,
                    "metadata": metadata
                })
            
            # Upsert to Pinecone
            namespace = self.settings.pinecone_namespace
            self.index.upsert(vectors=vectors, namespace=namespace)
            
            logger.info(f"Upserted {len(vectors)} documents to Pinecone")
            return len(vectors)
            
        except Exception as e:
            logger.error(f"Error upserting documents: {str(e)}")
            raise
    
    def search(
        self,
        query: str,
        top_k: Optional[int] = None,
        filter_dict: Optional[Dict] = None,
        similarity_threshold: Optional[float] = None
    ) -> List[Dict]:
        """
        Search for similar documents
        
        Args:
            query: Search query text
            top_k: Number of results to return
            filter_dict: Metadata filters
            similarity_threshold: Minimum similarity score
            
        Returns:
            List of matching documents with metadata and scores
        """
        try:
            if top_k is None:
                top_k = self.settings.vector_search_top_k
            
            if similarity_threshold is None:
                similarity_threshold = self.settings.similarity_threshold
            
            # Generate query embedding
            query_embedding = self.embeddings.embed_query(query)
            
            # Query Pinecone
            namespace = self.settings.pinecone_namespace
            results = self.index.query(
                vector=query_embedding,
                top_k=top_k,
                include_metadata=True,
                namespace=namespace,
                filter=filter_dict
            )
            
            # Process and filter results
            documents = []
            for match in results.matches:
                score = match.score
                
                # Filter by similarity threshold
                if score >= similarity_threshold:
                    doc = {
                        "id": match.id,
                        "score": score,
                        "text": match.metadata.get("text", ""),
                        "metadata": {k: v for k, v in match.metadata.items() if k != "text"}
                    }
                    documents.append(doc)
            
            logger.info(f"Found {len(documents)} documents for query: {query}")
            return documents
            
        except Exception as e:
            logger.error(f"Error searching documents: {str(e)}")
            return []
    
    def delete_all(self):
        """Delete all vectors from the namespace (for testing/reset)"""
        try:
            namespace = self.settings.pinecone_namespace
            self.index.delete(delete_all=True, namespace=namespace)
            logger.info(f"Deleted all vectors from namespace: {namespace}")
        except Exception as e:
            logger.error(f"Error deleting vectors: {str(e)}")
            raise
    
    def get_stats(self) -> Dict:
        """Get index statistics"""
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vectors": stats.total_vector_count,
                "namespaces": stats.namespaces
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {}


