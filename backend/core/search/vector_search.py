"""
Vector-based semantic search using FAISS
"""
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class VectorSearch:
    """Vector-based semantic search using FAISS"""
    
    def __init__(self):
        """Initialize vector store"""
        logger.info("Initializing Vector Search...")
        
        # Use the same embeddings as during indexing
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Load production vector store
        vector_store_path = Path(__file__).parent.parent.parent / "data" / "vectorstore" / "production"
        
        logger.info(f"Loading vector store from {vector_store_path}")
        self.vector_store = FAISS.load_local(
            str(vector_store_path),
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        logger.info("Vector Search initialized successfully")
    
    def search(self, query: str, k: int = 5):
        """
        Semantic search using vector embeddings
        
        Args:
            query: Search query
            k: Number of results to return
            
        Returns:
            List of search results with content, metadata, and scores
        """
        logger.info(f"Vector search for: {query}")
        
        results = self.vector_store.similarity_search_with_score(query, k=k)
        
        formatted_results = []
        for doc, score in results:
            formatted_results.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": float(score),
                "source_type": "vector"
            })
        
        logger.info(f"Found {len(formatted_results)} vector results")
        return formatted_results


# Test function
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    search = VectorSearch()
    results = search.search("What are the filing requirements for Form 1040?", k=3)
    
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.4f}")
        print(f"   Content: {result['content'][:200]}...")
