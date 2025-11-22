"""
Multi-step graph example - sequential processing with multiple nodes
"""

from src.graphs.basic_graph import MultiStepGraph
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Run multi-step graph example"""
    
    print("\n" + "="*60)
    print("EXAMPLE 2: Multi-Step Sequential Graph")
    print("="*60 + "\n")
    
    # Create graph
    graph = MultiStepGraph()
    
    # Run with input
    input_text = "How can AI improve healthcare?"
    
    print(f"Input: {input_text}\n")
    print("Processing through multiple steps...\n")
    
    result = graph.run(input_text)
    
    # Display all steps
    print("Results from each step:")
    print("=" * 60)
    
    for i, message in enumerate(result["messages"], 1):
        if hasattr(message, 'content'):
            print(f"\nStep {i}:")
            print("-" * 60)
            print(message.content)
    
    print("\n" + "=" * 60 + "\n")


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

