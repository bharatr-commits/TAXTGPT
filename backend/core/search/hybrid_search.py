"""
Hybrid search combining vector and graph approaches
"""
from .vector_search import VectorSearch
from .graph_search import GraphSearch
from backend.database.query_tools import TaxDatabaseTools
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class HybridSearch:
    """
    Hybrid search engine combining:
    1. Vector search (semantic similarity)
    2. Graph search (relationship traversal)
    3. SQL queries (structured data)
    """
    
    def __init__(self):
        """Initialize all search components"""
        logger.info("Initializing Hybrid Search Engine...")
        
        self.vector_search = VectorSearch()
        self.graph_search = GraphSearch()
        self.db_tools = TaxDatabaseTools()
        
        logger.info("Hybrid Search Engine ready!")
    
    def search(self, query: str, k: int = 10) -> Dict:
        """
        Perform hybrid search combining multiple approaches
        
        Args:
            query: User query
            k: Total number of results
            
        Returns:
            Combined and ranked results with source breakdown
        """
        logger.info(f"Hybrid search for: '{query}'")
        
        results = {
            'query': query,
            'vector_results': [],
            'graph_results': [],
            'sql_results': [],
            'combined_results': []
        }
        
        # 1. Vector Search (semantic)
        try:
            results['vector_results'] = self.vector_search.search(query, k=5)
            logger.info(f"Vector search: {len(results['vector_results'])} results")
        except Exception as e:
            logger.error(f"Vector search failed: {e}")
        
        # 2. Graph Search (relationships)
        try:
            results['graph_results'] = self.graph_search.search(query, k=3)
            logger.info(f"Graph search: {len(results['graph_results'])} results")
        except Exception as e:
            logger.error(f"Graph search failed: {e}")
        
        # 3. SQL Query (if applicable)
        if self._is_structured_query(query):
            try:
                results['sql_results'] = self._execute_sql_query(query)
                logger.info(f"SQL query: {len(results['sql_results'])} results")
            except Exception as e:
                logger.error(f"SQL query failed: {e}")
        
        # 4. Combine and rank
        results['combined_results'] = self._combine_and_rank(results, k)
        
        # 5. Add source breakdown
        results['source_breakdown'] = {
            'vector': len([r for r in results['combined_results'] if r.get('source_type') == 'vector']),
            'graph': len([r for r in results['combined_results'] if r.get('source_type') == 'graph']),
            'sql': len([r for r in results['combined_results'] if r.get('source_type') == 'sql']),
            'total': len(results['combined_results'])
        }
        
        logger.info(f"Hybrid search complete: {results['source_breakdown']}")
        return results
    
    def _is_structured_query(self, query: str) -> bool:
        """Check if query requires SQL"""
        sql_keywords = [
            'average', 'total', 'sum', 'count', 
            'how many', 'how much', 'statistics',
            'compare', 'california', 'texas', 'state',
            '2023', '2022', '2021', 'year'
        ]
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in sql_keywords)
    
    def _execute_sql_query(self, query: str) -> List[Dict]:
        """Execute SQL query for structured data"""
        results = []
        query_lower = query.lower()
        
        try:
            if 'average' in query_lower and 'income' in query_lower:
                stats = self.db_tools.get_summary_statistics()
                if stats:
                    results.append({
                        'content': f"Average income across all taxpayers: ${stats[0].get('avg_income', 0):,.2f}. Total records: {stats[0].get('total_transactions', 0):,}",
                        'metadata': {'query_type': 'statistics'},
                        'score': 1.0,
                        'source_type': 'sql',
                        'data': stats[0]
                    })
            
            elif any(state in query_lower for state in ['california', 'texas', 'new york', 'state']):
                comparison = self.db_tools.get_state_comparison()
                if comparison:
                    state_info = "\n".join([f"{s['state']}: Avg Income ${s['avg_income']:,.2f}" for s in comparison[:3]])
                    results.append({
                        'content': f"State comparison data:\n{state_info}",
                        'metadata': {'query_type': 'state_comparison'},
                        'score': 1.0,
                        'source_type': 'sql',
                        'data': comparison[:5]
                    })
        except Exception as e:
            logger.warning(f"SQL query execution failed: {e}")
        
        return results
    
    def _combine_and_rank(self, results: Dict, k: int) -> List[Dict]:
        """Combine results from all sources and rank"""
        combined = []
        
        # Weight configuration (as per assignment: vector + graph hybrid)
        WEIGHTS = {
            'vector': 0.6,
            'graph': 0.3,
            'sql': 0.1
        }
        
        # Add vector results with weight
        for result in results['vector_results']:
            result['final_score'] = result.get('score', 0) * WEIGHTS['vector']
            combined.append(result)
        
        # Add graph results with weight
        for result in results['graph_results']:
            result['final_score'] = result.get('score', 0) * WEIGHTS['graph']
            combined.append(result)
        
        # Add SQL results with weight
        for result in results['sql_results']:
            result['final_score'] = result.get('score', 1.0) * WEIGHTS['sql']
            combined.append(result)
        
        # Sort by final score
        combined.sort(key=lambda x: x.get('final_score', 0), reverse=True)
        
        return combined[:k]


# Test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    search = HybridSearch()
    
    test_queries = [
        "What are the filing requirements for Form 1040?",
        "Average income in California",
        "How to report capital gains?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*80}")
        print(f"Query: {query}")
        print('='*80)
        
        results = search.search(query, k=5)
        
        print(f"\nSource Breakdown: {results['source_breakdown']}")
        print(f"\nTop 3 Results:")
        for i, result in enumerate(results['combined_results'][:3], 1):
            print(f"\n{i}. [{result['source_type'].upper()}] Score: {result['final_score']:.3f}")
            print(f"   {result['content'][:150]}...")
