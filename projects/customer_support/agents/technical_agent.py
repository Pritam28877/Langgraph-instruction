"""
Technical support agent
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from config.settings import settings
from ..state.schemas import SupportState
from ..tools.ticket_tools import KnowledgeBase
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class TechnicalAgent:
    """Handles technical support queries"""
    
    def __init__(self):
        """Initialize technical agent"""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.3
        )
        self.kb = KnowledgeBase()
    
    def handle(self, state: SupportState) -> SupportState:
        """Handle technical query"""
        query = state["customer_query"]
        
        logger.info(f"Technical agent handling query: {query}")
        
        # Search knowledge base
        kb_results = self.kb.search(query, category="technical", limit=3)
        
        # Build context from KB
        kb_context = "\n\n".join([
            f"KB Article: {article['question']}\nSolution: {article['answer']}"
            for article in kb_results
        ])
        
        system_prompt = f"""You are a technical support specialist.
        
Help the customer with their technical issue. Be precise, clear, and provide step-by-step solutions.

Available Knowledge Base Information:
{kb_context if kb_context else "No specific KB articles found."}

If the issue seems critical or cannot be resolved with standard solutions, recommend escalation."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Customer Query: {query}")
        ]
        
        response = self.llm.invoke(messages)
        resolution = response.content
        
        # Check if escalation is needed
        escalate = any(word in resolution.lower() for word in 
                      ["escalate", "cannot resolve", "need more information", "critical"])
        
        logger.info(f"Technical agent resolution provided. Escalate: {escalate}")
        
        # Update messages
        new_messages = list(state.get("messages", []))
        new_messages.append(AIMessage(content=resolution))
        
        return {
            **state,
            "messages": new_messages,
            "kb_results": kb_results,
            "resolution": resolution,
            "escalate": escalate,
            "current_agent": "technical"
        }

