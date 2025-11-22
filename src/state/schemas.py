"""
State schemas for LangGraph applications
"""

from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage
import operator


class AgentState(TypedDict):
    """Basic agent state with messages"""
    messages: Annotated[Sequence[BaseMessage], operator.add]


class ResearchState(TypedDict):
    """State for research workflows"""
    query: str
    research_data: list[str]
    summary: str
    iteration: int
    max_iterations: int


class WorkflowState(TypedDict):
    """Generic workflow state"""
    input: str
    output: str
    intermediate_steps: list[dict]
    error: str | None
    completed: bool


class ConditionalState(TypedDict):
    """State for conditional workflows"""
    input: str
    decision: str
    path_taken: str
    result: str


class MultiAgentState(TypedDict):
    """State for multi-agent systems"""
    task: str
    current_agent: str
    agent_outputs: dict[str, str]
    final_output: str
    messages: Annotated[Sequence[BaseMessage], operator.add]

