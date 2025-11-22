"""
Data Loader Utility
Loads product documentation into Pinecone
"""

import json
import logging
from pathlib import Path
from typing import List, Dict
from ..services.vector_search.pinecone_service import PineconeVectorSearch
from ..config.settings import support_settings

logger = logging.getLogger(__name__)


class DataLoader:
    """Utility for loading data into Pinecone"""
    
    def __init__(self, vector_search: PineconeVectorSearch):
        """
        Initialize data loader
        
        Args:
            vector_search: Pinecone vector search instance
        """
        self.vector_search = vector_search
        logger.info("Data Loader initialized")
    
    def load_product_docs(self, docs_file: Path = None) -> int:
        """
        Load product documentation from JSON file into Pinecone
        
        Args:
            docs_file: Path to JSON file with documents
            
        Returns:
            Number of documents loaded
        """
        if docs_file is None:
            docs_file = support_settings.product_docs_file
        
        if not docs_file.exists():
            logger.error(f"Documentation file not found: {docs_file}")
            raise FileNotFoundError(f"File not found: {docs_file}")
        
        logger.info(f"Loading product documentation from: {docs_file}")
        
        # Load JSON data
        with open(docs_file, 'r', encoding='utf-8') as f:
            docs = json.load(f)
        
        logger.info(f"Loaded {len(docs)} documents from file")
        
        # Prepare documents for upserting
        documents = []
        for doc in docs:
            documents.append({
                "id": doc["id"],
                "text": doc["text"],
                "metadata": {
                    "category": doc.get("category", "general"),
                    "title": doc.get("title", "Untitled")
                }
            })
        
        # Upsert to Pinecone
        count = self.vector_search.upsert_documents(documents)
        
        logger.info(f"Successfully loaded {count} documents into Pinecone")
        
        return count
    
    def clear_all_data(self):
        """Clear all data from Pinecone (use with caution!)"""
        logger.warning("Clearing all data from Pinecone...")
        self.vector_search.delete_all()
        logger.info("All data cleared")
    
    def get_stats(self) -> Dict:
        """Get current Pinecone statistics"""
        return self.vector_search.get_stats()


def main():
    """Main function for standalone data loading"""
    import sys
    from pathlib import Path
    
    # Add project root to path
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root.parent.parent))
    
    from src.utils.logger import setup_logger
    
    setup_logger(__name__)
    
    # Initialize services
    vector_search = PineconeVectorSearch()
    loader = DataLoader(vector_search)
    
    # Load data
    print("Loading product documentation into Pinecone...")
    count = loader.load_product_docs()
    print(f"✓ Loaded {count} documents successfully")
    
    # Show stats
    stats = loader.get_stats()
    print(f"\nPinecone Statistics:")
    print(f"  Total vectors: {stats.get('total_vectors', 0)}")
    print(f"  Namespaces: {stats.get('namespaces', {})}")


if __name__ == "__main__":
    main()


