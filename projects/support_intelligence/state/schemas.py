"""
State schemas for Support Intelligence System
"""

from typing import TypedDict, Annotated, Sequence, Literal, Optional, Dict, List, Any
from langchain_core.messages import BaseMessage
import operator


class SupportState(TypedDict):
    """State for customer support workflow"""
    
    # Messages
    messages: Annotated[Sequence[BaseMessage], operator.add]
    
    # Query information
    customer_query: str
    query_intent: Literal["documentation", "order_status", "refund", "general", "unknown"]
    
    # Context and references
    session_id: str
    context_references: Dict[str, Any]
    conversation_history: List[Dict]
    
    # Agent information
    current_agent: str
    resolution: str
    
    # Service-specific data
    kb_results: List[Dict]  # Knowledge base search results
    last_order: Optional[Dict]  # Last accessed order
    refund_request: Optional[Dict]  # Refund request if created
    
    # Metadata
    context_manager: Any  # Context manager instance
    needs_escalation: bool
    confidence_score: float


