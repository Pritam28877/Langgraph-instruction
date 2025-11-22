"""
Simple graph example - basic sequential workflow
"""

from src.graphs.basic_graph import SimpleChainGraph
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


def main():
    """Run simple graph example"""
    
    print("\n" + "="*60)
    print("EXAMPLE 1: Simple Sequential Graph")
    print("="*60 + "\n")
    
    # Create graph
    graph = SimpleChainGraph()
    
    # Run with input
    input_text = "What is LangGraph and how is it different from LangChain?"
    
    print(f"Input: {input_text}\n")
    
    result = graph.run(input_text)
    
    # Display result
    print("Output:")
    print("-" * 60)
    print(result["messages"][-1].content)
    print("-" * 60 + "\n")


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

