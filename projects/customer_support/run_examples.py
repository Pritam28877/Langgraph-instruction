"""
Run example queries through the customer support system
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress
import time

from config.settings import settings
from projects.customer_support.graph.support_graph import CustomerSupportGraph
from src.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)


def run_example_queries():
    """Run a series of example queries"""
    
    console.print("\n[bold cyan]Customer Support System - Example Queries[/bold cyan]\n")
    
    # Initialize support system
    console.print("[dim]Initializing support system...[/dim]")
    support_graph = CustomerSupportGraph()
    console.print("[green]✓ System ready![/green]\n")
    
    # Example queries covering different scenarios
    example_queries = [
        {
            "query": "I can't login to my account, it says invalid password",
            "description": "Technical support - Login issue"
        },
        {
            "query": "I was charged twice for my subscription this month",
            "description": "Billing support - Double charge"
        },
        {
            "query": "What are your business hours?",
            "description": "General inquiry - Business hours"
        },
        {
            "query": "My app crashes every time I try to open it on my phone",
            "description": "Technical support - Critical bug (should escalate)"
        },
        {
            "query": "I need a refund for my last purchase",
            "description": "Billing support - Refund request (should escalate)"
        }
    ]
    
    for i, example in enumerate(example_queries, 1):
        console.print(f"\n[bold yellow]═══ Example {i}/{len(example_queries)} ═══[/bold yellow]")
        console.print(f"[dim]{example['description']}[/dim]\n")
        
        # Show query
        console.print(Panel(
            example['query'],
            title="📝 Customer Query",
            border_style="cyan"
        ))
        
        # Process with progress
        with Progress() as progress:
            task = progress.add_task("[cyan]Processing...", total=100)
            
            # Simulate processing steps
            for step in [20, 40, 60, 80, 100]:
                time.sleep(0.3)
                progress.update(task, completed=step)
        
        try:
            # Run through support system
            result = support_graph.run(example['query'])
            
            # Display results
            category = result.get("query_category", "unknown").upper()
            agent = result.get("current_agent", "unknown").title()
            resolution = result.get("resolution", "No resolution")
            ticket = result.get("ticket_info")
            kb_count = len(result.get("kb_results", []))
            
            # Create result summary
            summary = f"""**Classification:** {category}
**Handled by:** {agent} Agent
**KB Articles Used:** {kb_count}
**Escalated:** {"Yes ✓" if ticket else "No"}
{f"**Ticket ID:** {ticket['ticket_id']}" if ticket else ""}

**Resolution:**
{resolution[:300]}{"..." if len(resolution) > 300 else ""}
"""
            
            console.print(Panel(
                summary,
                title="✅ Resolution",
                border_style="green"
            ))
            
        except Exception as e:
            logger.error(f"Error processing example: {str(e)}")
            console.print(f"[red]Error: {str(e)}[/red]")
        
        # Separator
        if i < len(example_queries):
            console.print("\n" + "─" * 80)
    
    console.print("\n[bold green]✓ All examples completed![/bold green]\n")
    console.print("[dim]Tip: Run 'python projects/customer_support/cli.py' for interactive mode[/dim]\n")


def main():
    """Main entry point"""
    
    # Check API key
    if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
        console.print("\n[red]⚠ ERROR: OpenAI API key not configured![/red]\n")
        console.print("Please follow these steps:\n")
        console.print("1. Copy .env.example to .env")
        console.print("2. Edit .env and add your OPENAI_API_KEY")
        console.print("3. Run this script again\n")
        return 1
    
    try:
        run_example_queries()
        return 0
    
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Interrupted by user[/yellow]\n")
        return 1
    
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        console.print(f"\n[red]Fatal Error: {str(e)}[/red]\n")
        return 1


if __name__ == "__main__":
    sys.exit(main())

