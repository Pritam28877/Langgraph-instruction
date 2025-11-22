"""
Interactive CLI for Customer Support System
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table
from rich.markdown import Markdown

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from projects.customer_support.graph.support_graph import CustomerSupportGraph
from projects.customer_support.tools.ticket_tools import TicketManager, KnowledgeBase
from src.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)


class SupportCLI:
    """Interactive command-line interface for support system"""
    
    def __init__(self):
        """Initialize CLI"""
        self.support_graph = CustomerSupportGraph()
        self.ticket_manager = TicketManager()
        self.kb = KnowledgeBase()
        self.session_active = True
    
    def show_welcome(self):
        """Show welcome message"""
        welcome = """
# 🎯 Customer Support System

Welcome to the AI-powered customer support system!

**Available Commands:**
- Type your question to get support
- `list tickets` - View all tickets
- `search [query]` - Search knowledge base
- `help` - Show this help message
- `quit` - Exit the system
        """
        
        console.print(Panel(Markdown(welcome), border_style="cyan", title="Welcome"))
    
    def show_help(self):
        """Show help information"""
        help_text = """
**How to Use:**

1. **Ask Questions:** Simply type your question or issue
   - "I can't login to my account"
   - "How do I get a refund?"
   - "My app keeps crashing"

2. **View Tickets:** Type `list tickets` to see all support tickets

3. **Search KB:** Type `search [your query]` to search the knowledge base

4. **Exit:** Type `quit` or `exit` to close the application

The system will automatically:
- Classify your query
- Route to the appropriate specialist
- Search the knowledge base
- Create escalation tickets if needed
        """
        
        console.print(Panel(Markdown(help_text), border_style="blue", title="Help"))
    
    def list_tickets(self):
        """Display all tickets"""
        tickets = self.ticket_manager.tickets
        
        if not tickets:
            console.print("[yellow]No tickets found.[/yellow]")
            return
        
        table = Table(title="Support Tickets", border_style="cyan")
        
        table.add_column("Ticket ID", style="cyan")
        table.add_column("Customer", style="white")
        table.add_column("Category", style="magenta")
        table.add_column("Status", style="green")
        table.add_column("Priority", style="yellow")
        table.add_column("Issue", style="white", overflow="fold")
        
        for ticket in tickets:
            status_color = {
                "open": "red",
                "in_progress": "yellow",
                "resolved": "green"
            }.get(ticket["status"], "white")
            
            table.add_row(
                ticket["ticket_id"],
                ticket["customer"],
                ticket["category"],
                f"[{status_color}]{ticket['status']}[/{status_color}]",
                ticket["priority"],
                ticket["issue"][:50] + "..." if len(ticket["issue"]) > 50 else ticket["issue"]
            )
        
        console.print(table)
    
    def search_kb(self, query: str):
        """Search knowledge base"""
        if not query:
            console.print("[yellow]Please provide a search query.[/yellow]")
            return
        
        results = self.kb.search(query, limit=5)
        
        if not results:
            console.print(f"[yellow]No results found for: {query}[/yellow]")
            return
        
        console.print(f"\n[bold cyan]Knowledge Base Results for: {query}[/bold cyan]\n")
        
        for i, article in enumerate(results, 1):
            panel_content = f"""**Category:** {article['category'].title()}

**Q:** {article['question']}

**A:** {article['answer']}"""
            
            console.print(Panel(
                Markdown(panel_content),
                title=f"Result {i}",
                border_style="green"
            ))
    
    def handle_query(self, query: str):
        """Handle customer query"""
        console.print("\n[cyan]Processing your query...[/cyan]\n")
        
        try:
            # Run through support graph
            result = self.support_graph.run(query)
            
            # Display results
            category = result.get("query_category", "unknown")
            agent = result.get("current_agent", "unknown")
            resolution = result.get("resolution", "No resolution provided")
            ticket = result.get("ticket_info")
            kb_results = result.get("kb_results", [])
            
            # Show classification
            console.print(f"[dim]→ Classified as: {category.upper()}[/dim]")
            console.print(f"[dim]→ Handled by: {agent.upper()} agent[/dim]\n")
            
            # Show resolution
            resolution_panel = Panel(
                Markdown(resolution),
                title=f"💬 Response from {agent.title()} Support",
                border_style="green"
            )
            console.print(resolution_panel)
            
            # Show KB articles used
            if kb_results:
                console.print("\n[dim]📚 Knowledge base articles referenced:[/dim]")
                for article in kb_results:
                    console.print(f"[dim]  • {article['question']}[/dim]")
            
            # Show ticket if created
            if ticket:
                ticket_info = f"""
**Ticket ID:** {ticket['ticket_id']}
**Priority:** {ticket['priority'].upper()}
**Status:** {ticket['status'].title()}

A specialist will review your case and follow up soon.
                """
                
                console.print("\n")
                console.print(Panel(
                    Markdown(ticket_info),
                    title="🎫 Escalation Ticket Created",
                    border_style="yellow"
                ))
        
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            console.print(f"[red]Error: {str(e)}[/red]")
            console.print("[yellow]Please try again or contact support directly.[/yellow]")
    
    def run(self):
        """Run the CLI"""
        self.show_welcome()
        
        while self.session_active:
            try:
                # Get user input
                user_input = Prompt.ask("\n[bold cyan]You[/bold cyan]").strip()
                
                if not user_input:
                    continue
                
                # Handle commands
                if user_input.lower() in ["quit", "exit", "q"]:
                    console.print("\n[green]Thank you for using our support system! Goodbye![/green]\n")
                    break
                
                elif user_input.lower() == "help":
                    self.show_help()
                
                elif user_input.lower() == "list tickets":
                    self.list_tickets()
                
                elif user_input.lower().startswith("search "):
                    search_query = user_input[7:].strip()
                    self.search_kb(search_query)
                
                else:
                    # Handle as customer query
                    self.handle_query(user_input)
            
            except KeyboardInterrupt:
                console.print("\n\n[yellow]Session interrupted. Goodbye![/yellow]\n")
                break
            
            except Exception as e:
                logger.error(f"CLI error: {str(e)}")
                console.print(f"\n[red]Error: {str(e)}[/red]\n")


def main():
    """Main entry point"""
    # Check API key
    if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
        console.print("\n[red]⚠ ERROR: OpenAI API key not configured![/red]\n")
        console.print("Please set your OPENAI_API_KEY in the .env file\n")
        return 1
    
    # Run CLI
    cli = SupportCLI()
    cli.run()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

