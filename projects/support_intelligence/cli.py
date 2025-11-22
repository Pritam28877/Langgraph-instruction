"""
Interactive CLI for Support Intelligence System
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from rich.table import Table
import uuid

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import settings
from projects.support_intelligence.graph.support_graph import SupportIntelligenceGraph
from projects.support_intelligence.tools.data_loader import DataLoader
from src.utils.logger import setup_logger

console = Console()
logger = setup_logger(__name__)


class SupportIntelligenceCLI:
    """Interactive CLI for Support Intelligence System"""
    
    def __init__(self):
        """Initialize CLI"""
        console.print("[yellow]Initializing Support Intelligence System...[/yellow]")
        
        try:
            self.support_graph = SupportIntelligenceGraph()
            self.session_id = str(uuid.uuid4())
            self.session_active = True
            
            # Check if data needs to be loaded
            stats = self.support_graph.vector_search.get_stats()
            if stats.get('total_vectors', 0) == 0:
                console.print("[yellow]No data found in Pinecone. Loading product documentation...[/yellow]")
                loader = DataLoader(self.support_graph.vector_search)
                count = loader.load_product_docs()
                console.print(f"[green]✓ Loaded {count} documents into knowledge base[/green]\n")
            
            console.print("[green]✓ System ready![/green]\n")
            
        except Exception as e:
            console.print(f"[red]Error initializing system: {str(e)}[/red]")
            logger.error(f"Initialization error: {str(e)}")
            raise
    
    def show_welcome(self):
        """Show welcome message"""
        welcome = """
# 🤖 Customer Support Intelligence System

Welcome! I'm your AI-powered support assistant.

**I can help you with:**
- 📚 Product documentation and how-to guides
- 📦 Order status and tracking information  
- 💰 Refund requests and returns
- ❓ General product questions

**Commands:**
- Type your question naturally to get help
- `session` - View current session info
- `reset` - Reset conversation context
- `help` - Show this help message
- `quit` - Exit the system

**Example Questions:**
- "How do I reset the device?"
- "What's the status of order ORD12345?"
- "I want a refund for my order"
- "Does this product support Bluetooth 5.0?"
        """
        
        console.print(Panel(Markdown(welcome), border_style="cyan", title="Welcome"))
    
    def show_help(self):
        """Show help information"""
        help_text = """
**How to Use:**

1. **Ask Questions Naturally:**
   - Product questions: "How do I update the firmware?"
   - Order status: "Where is my order ORD12345?"
   - Refunds: "I need to return this product"

2. **Conversation Context:**
   - I remember our conversation within this session
   - You can ask follow-up questions like "What about the warranty?"
   - Context resets automatically after 30 minutes of inactivity

3. **Order IDs:**
   - Format: ORD##### (e.g., ORD12345)
   - Find in your order confirmation email

4. **Session Management:**
   - `session` - View conversation history and context
   - `reset` - Start fresh (clears conversation memory)

**System Features:**
- ✨ Intelligent routing to specialized agents
- 🔍 Semantic search across product documentation
- 💾 Conversation context for follow-up queries
- 🎯 Intent detection and confidence scoring
        """
        
        console.print(Panel(Markdown(help_text), border_style="blue", title="Help"))
    
    def show_session_info(self):
        """Display current session information"""
        session_info = self.support_graph.get_session_info(self.session_id)
        
        if not session_info:
            console.print("[yellow]No active session data yet.[/yellow]")
            return
        
        info_text = f"""
**Session ID:** {session_info['session_id'][:8]}...

**Statistics:**
- Conversation turns: {session_info['num_turns']}
- Session started: {session_info['created_at']}
- Last activity: {session_info['last_activity']}

**Recent Intents:**
{', '.join(session_info.get('intents', [])[-5:]) if session_info.get('intents') else 'None yet'}

**Last Query:**
{session_info.get('last_query', 'None yet')}
        """
        
        console.print(Panel(Markdown(info_text), title="Session Info", border_style="cyan"))
    
    def handle_query(self, query: str):
        """Handle customer query"""
        console.print("\n[cyan]Processing your query...[/cyan]\n")
        
        try:
            # Process through graph
            result = self.support_graph.process_query(query, self.session_id)
            
            # Extract result details
            response = result["response"]
            intent = result["intent"]
            agent = result["agent"]
            confidence = result["confidence"]
            
            # Show routing information
            console.print(f"[dim]→ Intent: {intent.upper()} (confidence: {confidence:.0%})[/dim]")
            console.print(f"[dim]→ Handled by: {agent.upper()} agent[/dim]\n")
            
            # Show response
            response_panel = Panel(
                Markdown(response),
                title=f"💬 {agent.replace('_', ' ').title()} Agent Response",
                border_style="green"
            )
            console.print(response_panel)
            
            # Show knowledge base results if any
            kb_results = result.get("kb_results", [])
            if kb_results:
                console.print(f"\n[dim]📚 Referenced {len(kb_results)} knowledge base article(s)[/dim]")
            
            # Show order info if any
            order_info = result.get("order_info")
            if order_info:
                console.print(f"[dim]📦 Order: {order_info['order_id']} - {order_info['status'].upper()}[/dim]")
            
            # Show refund request if created
            refund_request = result.get("refund_request")
            if refund_request:
                refund_text = f"""
**Refund Request Created**
- Request ID: {refund_request['request_id']}
- Status: {refund_request['status'].upper()}
- Priority: {refund_request['priority'].upper()}
                """
                console.print("\n")
                console.print(Panel(
                    Markdown(refund_text),
                    title="🔄 Refund Request",
                    border_style="yellow"
                ))
        
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            console.print(f"[red]Error: {str(e)}[/red]")
            console.print("[yellow]Please try rephrasing your question or contact support directly.[/yellow]")
    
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
                    console.print("\n[green]Thank you for using Support Intelligence! Goodbye![/green]\n")
                    break
                
                elif user_input.lower() == "help":
                    self.show_help()
                
                elif user_input.lower() == "session":
                    self.show_session_info()
                
                elif user_input.lower() == "reset":
                    self.support_graph.reset_session(self.session_id)
                    self.session_id = str(uuid.uuid4())
                    console.print("[green]✓ Session reset. Starting fresh![/green]")
                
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
    
    # Check API keys
    if not settings.openai_api_key or settings.openai_api_key == "your_openai_api_key_here":
        console.print("\n[red]⚠ ERROR: OpenAI API key not configured![/red]\n")
        console.print("Please set your OPENAI_API_KEY in the .env file\n")
        return 1
    
    # Note about Pinecone
    from projects.support_intelligence.config.settings import support_settings
    
    if not support_settings.pinecone_api_key:
        console.print("\n[yellow]⚠ WARNING: Pinecone API key not configured![/yellow]")
        console.print("The system will use in-memory storage (not persistent)")
        console.print("To use Pinecone, set PINECONE_API_KEY in the .env file\n")
        
        # Give user option to continue
        if Prompt.ask("Continue anyway?", choices=["y", "n"], default="n") == "n":
            return 1
    
    # Run CLI
    try:
        cli = SupportIntelligenceCLI()
        cli.run()
    except Exception as e:
        console.print(f"\n[red]Fatal error: {str(e)}[/red]\n")
        logger.exception("Fatal error in CLI")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())


