"""
Query classifier agent
"""

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from config.settings import settings
from ..state.schemas import SupportState
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class QueryClassifier:
    """Classifies customer queries into categories"""
    
    def __init__(self):
        """Initialize classifier"""
        self.llm = ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.1
        )
    
    def classify(self, state: SupportState) -> SupportState:
        """Classify the customer query"""
        query = state["customer_query"]
        
        logger.info(f"Classifying query: {query}")
        
        system_prompt = """You are a customer support query classifier.
        
Classify the following query into ONE of these categories:
- technical: Software bugs, login issues, app crashes, technical problems
- billing: Payments, invoices, refunds, subscription issues
- general: General inquiries, how-to questions, account management

Respond with ONLY the category name in lowercase (technical, billing, or general)."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Query: {query}")
        ]
        
        response = self.llm.invoke(messages)
        category = response.content.strip().lower()
        
        # Validate category
        valid_categories = ["technical", "billing", "general"]
        if category not in valid_categories:
            category = "general"
        
        logger.info(f"Query classified as: {category}")
        
        return {
            **state,
            "query_category": category,
            "current_agent": "classifier"
        }

