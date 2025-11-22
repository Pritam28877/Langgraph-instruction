"""
State schemas for customer support system
"""

from typing import TypedDict, Annotated, Sequence, Literal
from langchain_core.messages import BaseMessage
import operator


class SupportState(TypedDict):
    """State for customer support workflow"""
    messages: Annotated[Sequence[BaseMessage], operator.add]
    customer_query: str
    query_category: Literal["technical", "billing", "general", "unknown"]
    ticket_info: dict | None
    kb_results: list[dict]
    resolution: str
    escalate: bool
    current_agent: str
    conversation_history: list[str]

