"""
Quick start script to verify LangGraph setup
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress
import time

console = Console()


def check_environment():
    """Check if environment is properly set up"""
    
    console.print("\n[bold cyan]LangGraph Environment Setup Check[/bold cyan]\n")
    
    with Progress() as progress:
        task = progress.add_task("[green]Checking setup...", total=5)
        
        # Check Python version
        progress.update(task, advance=1)
        py_version = sys.version_info
        if py_version >= (3, 9):
            console.print("✓ Python version:", f"{py_version.major}.{py_version.minor}.{py_version.micro}", style="green")
        else:
            console.print("✗ Python 3.9+ required", style="red")
            return False
        
        time.sleep(0.5)
        
        # Check virtual environment
        progress.update(task, advance=1)
        in_venv = sys.prefix != sys.base_prefix
        if in_venv:
            console.print("✓ Virtual environment: Active", style="green")
        else:
            console.print("⚠ Virtual environment: Not detected", style="yellow")
        
        time.sleep(0.5)
        
        # Check .env file
        progress.update(task, advance=1)
        env_example = Path(".env.example")
        if env_example.exists():
            console.print("✓ .env.example file: Found", style="green")
            env_file = Path(".env")
            if env_file.exists():
                console.print("✓ .env file: Found", style="green")
            else:
                console.print("⚠ .env file: Not found (copy from .env.example)", style="yellow")
        else:
            console.print("✗ .env.example file: Not found", style="red")
            return False
        
        time.sleep(0.5)
        
        # Check dependencies
        progress.update(task, advance=1)
        try:
            import langgraph
            import langchain
            from langchain_openai import ChatOpenAI
            console.print("✓ Dependencies: Installed", style="green")
        except ImportError as e:
            console.print(f"✗ Dependencies: Missing ({str(e)})", style="red")
            return False
        
        time.sleep(0.5)
        
        # Check API key
        progress.update(task, advance=1)
        try:
            from config.settings import settings
            if settings.openai_api_key and settings.openai_api_key != "your_openai_api_key_here":
                console.print("✓ OpenAI API Key: Configured", style="green")
            else:
                console.print("⚠ OpenAI API Key: Not configured", style="yellow")
                console.print("  Edit .env file and add your OPENAI_API_KEY", style="dim")
        except Exception as e:
            console.print(f"⚠ Configuration: {str(e)}", style="yellow")
        
        progress.update(task, advance=1)
    
    console.print("\n[bold green]✓ Setup Complete![/bold green]\n")
    return True


def show_next_steps():
    """Show next steps to the user"""
    
    next_steps = """
[bold cyan]Next Steps:[/bold cyan]

1. [yellow]Configure API Keys[/yellow]
   Copy .env.example to .env and add your API keys
   cp .env.example .env  # Linux/Mac
   copy .env.example .env  # Windows

2. [yellow]Run Examples[/yellow]
   python examples/01_simple_graph.py
   python examples/02_multi_step_graph.py
   python examples/03_conditional_graph.py
   python examples/04_cyclic_graph.py

3. [yellow]Build Your First Graph[/yellow]
   Check src/graphs/ for graph patterns
   Use src/state/schemas.py for state definitions

4. [yellow]Learn More[/yellow]
   Read README.md
   Visit https://langchain-ai.github.io/langgraph/

5. [yellow]Enable Tracing[/yellow]
   Set LANGCHAIN_TRACING_V2=true in .env
   Get API key from https://smith.langchain.com/
    """
    
    console.print(Panel(next_steps, title="Getting Started with LangGraph", border_style="cyan"))


def main():
    """Main function"""
    
    try:
        if check_environment():
            show_next_steps()
        else:
            console.print("\n[bold red]Setup incomplete. Please check the errors above.[/bold red]\n")
            console.print("Run these commands to fix:\n")
            console.print("1. pip install -r requirements.txt")
            console.print("2. cp .env.example .env")
            console.print("3. Edit .env and add your API keys\n")
    
    except Exception as e:
        console.print(f"\n[bold red]Error:[/bold red] {str(e)}\n")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())

