"""
Cyclic graph example - graph with loops
"""

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from config.settings import settings
from src.state.schemas import ResearchState
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class CyclicResearchGraph:
    """Graph that iterates until condition is met"""
    
    def __init__(self, max_iterations: int = 3):
        """Initialize cyclic graph"""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.7
        )
        self.max_iterations = max_iterations
        self.graph = self._build_graph()
        logger.info("Initialized CyclicResearchGraph")
    
    def research_node(self, state: ResearchState) -> ResearchState:
        """Gather research data"""
        logger.info(f"Research iteration {state['iteration'] + 1}")
        
        prompt = f"""Research the following topic and provide key insights:
        Topic: {state['query']}
        Previous data: {state.get('research_data', [])}
        
        Provide 2-3 new insights."""
        
        response = self.llm.invoke(prompt)
        
        research_data = state.get("research_data", [])
        research_data.append(response.content)
        
        return {
            **state,
            "research_data": research_data,
            "iteration": state["iteration"] + 1
        }
    
    def should_continue(self, state: ResearchState) -> str:
        """Decide whether to continue or end"""
        if state["iteration"] >= state["max_iterations"]:
            logger.info("Max iterations reached, moving to summary")
            return "summarize"
        else:
            logger.info("Continuing research")
            return "continue"
    
    def summarize_node(self, state: ResearchState) -> ResearchState:
        """Summarize all research"""
        logger.info("Creating summary")
        
        all_data = "\n\n".join(state["research_data"])
        
        prompt = f"""Summarize the following research insights:
        
        {all_data}
        
        Provide a concise summary."""
        
        response = self.llm.invoke(prompt)
        
        return {
            **state,
            "summary": response.content
        }
    
    def _build_graph(self):
        """Build the cyclic graph"""
        workflow = StateGraph(ResearchState)
        
        # Add nodes
        workflow.add_node("research", self.research_node)
        workflow.add_node("summarize", self.summarize_node)
        
        # Set entry point
        workflow.set_entry_point("research")
        
        # Add conditional edge (creates the cycle)
        workflow.add_conditional_edges(
            "research",
            self.should_continue,
            {
                "continue": "research",  # Loop back
                "summarize": "summarize"
            }
        )
        
        # End after summary
        workflow.add_edge("summarize", END)
        
        return workflow.compile()
    
    def run(self, query: str) -> dict:
        """Run the cyclic graph"""
        logger.info(f"Running cyclic research on: {query}")
        
        initial_state = {
            "query": query,
            "research_data": [],
            "summary": "",
            "iteration": 0,
            "max_iterations": self.max_iterations
        }
        
        result = self.graph.invoke(initial_state)
        logger.info("Cyclic research completed")
        
        return result


def main():
    """Run cyclic graph example"""
    
    print("\n" + "="*60)
    print("EXAMPLE 4: Cyclic Graph (with loops)")
    print("="*60 + "\n")
    
    # Create graph
    graph = CyclicResearchGraph(max_iterations=3)
    
    # Run research
    query = "Benefits of renewable energy"
    
    print(f"Research Query: {query}")
    print(f"Running {graph.max_iterations} research iterations...\n")
    
    result = graph.run(query)
    
    # Display results
    print("\nResearch Iterations:")
    print("=" * 60)
    for i, data in enumerate(result["research_data"], 1):
        print(f"\nIteration {i}:")
        print("-" * 60)
        print(data)
    
    print("\n\nFinal Summary:")
    print("=" * 60)
    print(result["summary"])
    print("=" * 60 + "\n")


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

