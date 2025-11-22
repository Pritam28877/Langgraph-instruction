"""
Conditional graph example - branching based on conditions
"""

from src.graphs.conditional_graph import ConditionalGraph
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Run conditional graph example"""
    
    print("\n" + "="*60)
    print("EXAMPLE 3: Conditional Branching Graph")
    print("="*60 + "\n")
    
    # Create graph
    graph = ConditionalGraph()
    
    # Test different types of inputs
    test_inputs = [
        "What is 2+2?",
        "Explain the theory of relativity in detail",
        "Write a creative story about a robot"
    ]
    
    for input_text in test_inputs:
        print(f"\nInput: {input_text}")
        print("-" * 60)
        
        result = graph.run(input_text)
        
        print(f"Decision: {result['decision']}")
        print(f"Path Taken: {result['path_taken']}")
        print(f"\nResult:\n{result['result']}")
        print("=" * 60)


if __name__ == "__main__":
    try:
        from config.settings import settings
        
        if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
            print("\n⚠ Please configure your OPENAI_API_KEY in the .env file first!\n")
        else:
            main()
    except Exception as e:
        logger.error(f"Error: {str(e)}")
        print(f"\nError: {str(e)}\n")

