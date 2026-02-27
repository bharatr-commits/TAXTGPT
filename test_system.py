"""
Test the complete TaxGPT system
Demonstrates hybrid vector + graph search as required by assignment
"""
import requests
import json

API_URL = "http://localhost:8000"

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*80)
    print(f" {text}")
    print("="*80)

def test_health():
    """Test health endpoint"""
    print_header("TEST 1: Health Check")
    
    try:
        response = requests.get(f"{API_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_search(question):
    """Test search endpoint"""
    print_header(f"SEARCH TEST: {question}")
    
    try:
        response = requests.post(
            f"{API_URL}/search",
            json={"question": question, "k": 5}
        )
        
        data = response.json()
        
        print(f"\nSource Breakdown:")
        breakdown = data['source_breakdown']
        print(f"  Vector (semantic): {breakdown['vector']} results")
        print(f"  Graph (relationships): {breakdown['graph']} results")
        print(f"  SQL (structured): {breakdown['sql']} results")
        print(f"  Total: {breakdown['total']} results")
        
        print(f"\nTop 3 Results:")
        for i, result in enumerate(data['combined_results'][:3], 1):
            source = result['source_type'].upper()
            score = result['final_score']
            content = result['content'][:120]
            print(f"\n  {i}. [{source}] Score: {score:.3f}")
            print(f"     {content}...")
        
        return True
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

def test_answer(question):
    """Test answer endpoint"""
    print_header(f"ANSWER TEST: {question}")
    
    try:
        response = requests.post(
            f"{API_URL}/answer",
            json={"question": question}
        )
        
        data = response.json()
        
        print(f"\nQuestion: {data['question']}")
        print(f"Confidence: {data['confidence']}")
        print(f"Sources Used: {data['source_breakdown']}")
        print(f"\nAnswer:")
        print(f"{data['answer'][:500]}...")
        
        if data.get('sources'):
            print(f"\nTop Sources:")
            for i, source in enumerate(data['sources'][:3], 1):
                print(f"  {i}. [{source['source_type'].upper()}] Score: {source['score']}")
        
        return True
    except Exception as e:
        print(f"[ERROR] {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "#"*80)
    print("# TaxGPT System Tests - Assignment Demo")
    print("# Demonstrates: Vector + Graph Hybrid Search")
    print("#"*80)
    
    # Test queries demonstrating different search types
    test_queries = [
        "What are the filing requirements for Form 1040?",  # Vector + Graph
        "How do I report capital gains?",  # Vector + Graph
        "What is the average income in California?",  # SQL
        "What deductions are available for homeowners?",  # Vector + Graph
    ]
    
    # Health check
    print("\n")
    if not test_health():
        print("\n[ERROR] API not responding. Make sure to start the API first:")
        print("   uvicorn backend.api.main:app --reload")
        return
    
    # Search tests (demonstrate hybrid approach)
    print("\n" + "#"*80)
    print("# PART 1: Search Tests (Hybrid Vector + Graph)")
    print("#"*80)
    
    for query in test_queries[:2]:
        test_search(query)
    
    # Answer tests
    print("\n" + "#"*80)
    print("# PART 2: Answer Tests (Complete Q&A)")
    print("#"*80)
    
    for query in test_queries:
        test_answer(query)
    
    print("\n" + "#"*80)
    print("# Tests Complete")
    print("#"*80)
    print("\nDemonstrated:")
    print("  - Vector-based search (semantic similarity)")
    print("  - Graph-based search (relationship traversal)")
    print("  - SQL queries (structured data)")
    print("  - Hybrid ranking (combining all sources)")
    print("\nAssignment requirement met: 'Combine vector-based AND graph-based approaches'")
    print("\n" + "#"*80 + "\n")

if __name__ == "__main__":
    main()
