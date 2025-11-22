"""
General support agent
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from config.settings import settings
from ..state.schemas import SupportState
from ..tools.ticket_tools import KnowledgeBase
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class GeneralAgent:
    """Handles general inquiries and account questions"""
    
    def __init__(self):
        """Initialize general agent"""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.4
        )
        self.kb = KnowledgeBase()
    
    def handle(self, state: SupportState) -> SupportState:
        """Handle general query"""
        query = state["customer_query"]
        
        logger.info(f"General agent handling query: {query}")
        
        # Search knowledge base
        kb_results = self.kb.search(query, category="general", limit=3)
        
        # Build context from KB
        kb_context = "\n\n".join([
            f"KB Article: {article['question']}\nAnswer: {article['answer']}"
            for article in kb_results
        ])
        
        system_prompt = f"""You are a friendly general support agent.
        
Help customers with general inquiries, account questions, and provide guidance.
Be helpful, friendly, and provide clear information.

Available Knowledge Base Information:
{kb_context if kb_context else "No specific KB articles found."}

If the query seems to be technical or billing-related, suggest they may need specialized support."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Customer Query: {query}")
        ]
        
        response = self.llm.invoke(messages)
        resolution = response.content
        
        # General queries rarely need escalation
        escalate = "urgent" in query.lower() or "emergency" in query.lower()
        
        logger.info(f"General agent resolution provided. Escalate: {escalate}")
        
        # Update messages
        new_messages = list(state.get("messages", []))
        new_messages.append(AIMessage(content=resolution))
        
        return {
            **state,
            "messages": new_messages,
            "kb_results": kb_results,
            "resolution": resolution,
            "escalate": escalate,
            "current_agent": "general"
        }

