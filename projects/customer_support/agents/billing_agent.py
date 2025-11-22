"""
Billing support agent
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from config.settings import settings
from ..state.schemas import SupportState
from ..tools.ticket_tools import KnowledgeBase
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class BillingAgent:
    """Handles billing and payment queries"""
    
    def __init__(self):
        """Initialize billing agent"""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.2
        )
        self.kb = KnowledgeBase()
    
    def handle(self, state: SupportState) -> SupportState:
        """Handle billing query"""
        query = state["customer_query"]
        
        logger.info(f"Billing agent handling query: {query}")
        
        # Search knowledge base
        kb_results = self.kb.search(query, category="billing", limit=3)
        
        # Build context from KB
        kb_context = "\n\n".join([
            f"KB Article: {article['question']}\nSolution: {article['answer']}"
            for article in kb_results
        ])
        
        system_prompt = f"""You are a billing support specialist.
        
Help the customer with billing, payments, invoices, or subscription issues.
Be empathetic, clear about policies, and provide specific solutions.

Available Knowledge Base Information:
{kb_context if kb_context else "No specific KB articles found."}

For refund requests or payment disputes, recommend creating a ticket for review."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Customer Query: {query}")
        ]
        
        response = self.llm.invoke(messages)
        resolution = response.content
        
        # Check if escalation needed (refunds, disputes)
        escalate = any(word in query.lower() for word in 
                      ["refund", "dispute", "fraud", "unauthorized", "double charge"])
        
        logger.info(f"Billing agent resolution provided. Escalate: {escalate}")
        
        # Update messages
        new_messages = list(state.get("messages", []))
        new_messages.append(AIMessage(content=resolution))
        
        return {
            **state,
            "messages": new_messages,
            "kb_results": kb_results,
            "resolution": resolution,
            "escalate": escalate,
            "current_agent": "billing"
        }

