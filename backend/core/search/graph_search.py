"""
Graph-based search using NetworkX (lightweight alternative to Neo4j)
"""
import json
import networkx as nx
from pathlib import Path
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class GraphSearch:
    """Graph-based search using knowledge graph"""
    
    def __init__(self):
        """Initialize graph from knowledge graph JSON"""
        logger.info("Initializing Graph Search...")
        
        self.graph = nx.Graph()
        self.node_data = {}
        
        # Try to build from chunks (more reliable than 77MB file)
        self._build_simplified_graph()
        
        logger.info(f"Graph loaded: {len(self.graph.nodes)} nodes, {len(self.graph.edges)} edges")
    
    def _build_simplified_graph(self):
        """Build a simplified graph from processed chunks"""
        chunks_path = Path(__file__).parent.parent.parent / "data" / "processed" / "i1040gi_chunks_structured.json"
        
        try:
            logger.info(f"Loading chunks from {chunks_path}")
            with open(chunks_path, 'r') as f:
                chunks = json.load(f)
            
            # Create nodes from chunks
            for i, chunk in enumerate(chunks[:200]):  # Limit for performance
                chunk_id = chunk.get('chunk_id', f'chunk_{i}')
                
                # Extract metadata
                metadata = chunk.get('metadata', {})
                section_id = metadata.get('section_id', '')
                section_title = metadata.get('section_title', '')
                
                # Add node
                self.graph.add_node(
                    chunk_id,
                    content=chunk.get('text', ''),
                    section_id=section_id,
                    section_title=section_title,
                    metadata=metadata
                )
                self.node_data[chunk_id] = {
                    'content': chunk.get('text', ''),
                    'metadata': metadata
                }
                
                # Connect chunks in the same section
                if section_id:
                    for other_id in self.graph.nodes():
                        if other_id != chunk_id:
                            other_section = self.graph.nodes[other_id].get('section_id', '')
                            if section_id == other_section:
                                self.graph.add_edge(chunk_id, other_id, relation='same_section')
                
                # Connect sequential chunks
                if i > 0:
                    prev_id = chunks[i-1].get('chunk_id', f'chunk_{i-1}')
                    if prev_id in self.graph.nodes():
                        self.graph.add_edge(chunk_id, prev_id, relation='sequential')
            
            logger.info(f"Built graph with {len(self.graph.nodes)} nodes and {len(self.graph.edges)} edges")
            
        except Exception as e:
            logger.warning(f"Failed to build graph from chunks: {e}")
            # Create minimal graph
            self.graph.add_node("default", content="Graph search available with limited data")
            self.node_data["default"] = {'content': "Limited graph data available"}
    
    def search(self, query: str, k: int = 5) -> List[Dict]:
        """
        Graph-based search using relationship traversal
        
        Args:
            query: Search query
            k: Number of results
            
        Returns:
            List of related nodes/concepts
        """
        logger.info(f"Graph search for: {query}")
        
        # Extract query terms
        query_terms = [term.lower() for term in query.split() if len(term) > 3]
        matched_nodes = []
        
        # Find nodes containing query terms
        for node_id in self.graph.nodes():
            node_data = self.graph.nodes[node_id]
            content = str(node_data.get('content', '')).lower()
            section_title = str(node_data.get('section_title', '')).lower()
            
            # Count matching terms
            matches = sum(1 for term in query_terms if term in content or term in section_title)
            
            if matches > 0:
                # Get neighbors for context
                neighbors = list(self.graph.neighbors(node_id))
                
                matched_nodes.append({
                    'node_id': node_id,
                    'matches': matches,
                    'data': node_data,
                    'neighbors_count': len(neighbors),
                    'neighbors': neighbors[:3]
                })
        
        # Sort by matches and neighbor connections
        matched_nodes.sort(key=lambda x: (x['matches'], x['neighbors_count']), reverse=True)
        
        # Format results
        results = []
        for node in matched_nodes[:k]:
            results.append({
                'content': node['data'].get('content', '')[:500],
                'metadata': {
                    'section_id': node['data'].get('section_id', ''),
                    'section_title': node['data'].get('section_title', ''),
                    'node_id': node['node_id'],
                    'related_nodes': node['neighbors']
                },
                'score': node['matches'] / max(len(query_terms), 1),
                'source_type': 'graph'
            })
        
        logger.info(f"Found {len(results)} graph results")
        return results


# Test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    search = GraphSearch()
    results = search.search("Form 1040 filing requirements", k=3)
    
    print("\nGraph Search Results:")
    for i, result in enumerate(results, 1):
        print(f"\n{i}. Score: {result['score']:.2f}")
        print(f"   Section: {result['metadata'].get('section_title', 'N/A')}")
        print(f"   Content: {result['content'][:150]}...")
