"""
Example Usage of Support Intelligence System
Demonstrates all major features
"""

import sys
from pathlib import Path
from rich.console import Console

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from projects.support_intelligence.graph.support_graph import SupportIntelligenceGraph
from projects.support_intelligence.tools.data_loader import DataLoader
from src.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)


def run_examples():
    """Run example queries demonstrating all features"""
    
    console.print("[bold cyan]Support Intelligence System - Example Queries[/bold cyan]\n")
    
    # Initialize system
    console.print("[yellow]Initializing system...[/yellow]")
    support_graph = SupportIntelligenceGraph()
    
    # Load data if needed
    stats = support_graph.vector_search.get_stats()
    if stats.get('total_vectors', 0) == 0:
        console.print("[yellow]Loading product documentation...[/yellow]")
        loader = DataLoader(support_graph.vector_search)
        count = loader.load_product_docs()
        console.print(f"[green]✓ Loaded {count} documents[/green]\n")
    
    console.print("[green]✓ System ready![/green]\n")
    
    # Example queries
    examples = [
        {
            "category": "Documentation / Product Knowledge",
            "queries": [
                "How do I reset the device?",
                "Does this product support Bluetooth 5.0?",
                "What's the warranty duration?",
                "How do I update the firmware?"
            ]
        },
        {
            "category": "Order Status",
            "queries": [
                "What is the status of order ORD12345?",
                "When will my order arrive?",
                "Has order ORD11111 been delivered?"
            ]
        },
        {
            "category": "Refund / Issue Escalation",
            "queries": [
                "I want a refund for order ORD67890",
                "The item I received is damaged",
                "I need to return this product"
            ]
        },
        {
            "category": "Contextual Follow-ups",
            "queries": [
                ("What is the status of order ORD12345?", "When will it arrive?"),
                ("How do I reset the device?", "What about its warranty?")
            ]
        }
    ]
    
    session_id = "example_session"
    
    for example_group in examples:
        console.print(f"\n[bold magenta]{'='*70}[/bold magenta]")
        console.print(f"[bold magenta]{example_group['category']}[/bold magenta]")
        console.print(f"[bold magenta]{'='*70}[/bold magenta]\n")
        
        for query_item in example_group['queries']:
            # Handle single query or follow-up pair
            if isinstance(query_item, tuple):
                initial_query, followup_query = query_item
                
                # Process initial query
                console.print(f"[bold cyan]Query:[/bold cyan] {initial_query}")
                result = support_graph.process_query(initial_query, session_id)
                console.print(f"[green]Intent:[/green] {result['intent']} (confidence: {result['confidence']:.0%})")
                console.print(f"[green]Agent:[/green] {result['agent']}")
                console.print(f"[dim]Response:[/dim] {result['response'][:150]}...\n")
                
                # Process follow-up query
                console.print(f"[bold cyan]Follow-up:[/bold cyan] {followup_query}")
                result = support_graph.process_query(followup_query, session_id)
                console.print(f"[green]Intent:[/green] {result['intent']} (confidence: {result['confidence']:.0%})")
                console.print(f"[green]Agent:[/green] {result['agent']}")
                console.print(f"[dim]Response:[/dim] {result['response'][:150]}...\n")
            else:
                query = query_item
                console.print(f"[bold cyan]Query:[/bold cyan] {query}")
                
                result = support_graph.process_query(query, session_id)
                
                console.print(f"[green]Intent:[/green] {result['intent']} (confidence: {result['confidence']:.0%})")
                console.print(f"[green]Agent:[/green] {result['agent']}")
                console.print(f"[dim]Response:[/dim] {result['response'][:150]}...")
                
                # Show additional info
                if result.get('kb_results'):
                    console.print(f"[dim]KB Results:[/dim] {len(result['kb_results'])} documents")
                if result.get('order_info'):
                    console.print(f"[dim]Order:[/dim] {result['order_info']['order_id']}")
                if result.get('refund_request'):
                    console.print(f"[dim]Refund:[/dim] {result['refund_request']['request_id']}")
                
                console.print()
        
        # Reset session between categories
        support_graph.reset_session(session_id)
    
    console.print("\n[bold green]✓ All examples completed![/bold green]\n")


def main():
    """Main entry point"""
    try:
        run_examples()
        return 0
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        logger.exception("Error running examples")
        return 1


if __name__ == "__main__":
    sys.exit(main())


