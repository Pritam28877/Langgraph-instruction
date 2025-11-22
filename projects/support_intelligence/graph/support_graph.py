"""
Customer Support Intelligence Graph
Main LangGraph workflow orchestrating all agents and services
"""

import logging
from typing import Dict
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage

from ..state.schemas import SupportState
from ..services.vector_search.pinecone_service import PineconeVectorSearch
from ..services.order_api.order_service import OrderStatusAPI
from ..services.refund.refund_service import RefundService
from ..services.context.context_manager import ConversationContext
from ..agents.documentation_agent import DocumentationAgent
from ..agents.order_agent import OrderAgent
from ..agents.refund_agent import RefundSpecialistAgent
from ..tools.routing import IntentRouter
from ..config.settings import support_settings

logger = logging.getLogger(__name__)


class SupportIntelligenceGraph:
    """Main orchestration graph for customer support system"""
    
    def __init__(self):
        """Initialize all services, agents, and build the graph"""
        
        logger.info("Initializing Support Intelligence Graph...")
        
        # Initialize services
        self.vector_search = PineconeVectorSearch()
        self.order_api = OrderStatusAPI(support_settings.orders_file)
        self.refund_service = RefundService()
        self.context_manager = ConversationContext(
            max_history=support_settings.max_conversation_history,
            timeout_minutes=support_settings.session_timeout_minutes
        )
        
        # Initialize router
        self.router = IntentRouter()
        
        # Initialize agents
        self.doc_agent = DocumentationAgent(self.vector_search)
        self.order_agent = OrderAgent(self.order_api)
        self.refund_agent = RefundSpecialistAgent(self.order_api, self.refund_service)
        
        # Build graph
        self.graph = self._build_graph()
        
        logger.info("Support Intelligence Graph initialized successfully")
    
    def route_query_node(self, state: SupportState) -> SupportState:
        """
        Route incoming query to appropriate handler
        
        Args:
            state: Current state
            
        Returns:
            Updated state with routing decision
        """
        query = state["customer_query"]
        session_id = state.get("session_id", "default")
        
        logger.info(f"Routing query: {query}")
        
        # Detect implicit references from context
        context_refs = self.router.detect_implicit_references(
            query,
            self.context_manager,
            session_id
        )
        
        # Route query
        intent, confidence, explanation = self.router.route(query, context_refs)
        
        logger.info(f"Routing decision: {intent} (confidence: {confidence:.2%})")
        logger.info(f"Explanation: {explanation}")
        
        # Update state
        state["query_intent"] = intent
        state["confidence_score"] = confidence
        state["context_references"] = context_refs
        state["context_manager"] = self.context_manager
        
        return state
    
    def documentation_node(self, state: SupportState) -> SupportState:
        """Handle documentation queries"""
        logger.info("Processing documentation query")
        return self.doc_agent.handle(state)
    
    def order_status_node(self, state: SupportState) -> SupportState:
        """Handle order status queries"""
        logger.info("Processing order status query")
        return self.order_agent.handle(state)
    
    def refund_node(self, state: SupportState) -> SupportState:
        """Handle refund queries"""
        logger.info("Processing refund query")
        return self.refund_agent.handle(state)
    
    def route_to_agent(self, state: SupportState) -> str:
        """
        Determine which agent should handle the query
        
        Args:
            state: Current state
            
        Returns:
            Agent name
        """
        intent = state.get("query_intent", "documentation")
        
        routing_map = {
            "documentation": "documentation",
            "order_status": "order_status",
            "refund": "refund"
        }
        
        agent = routing_map.get(intent, "documentation")
        logger.info(f"Routing to agent: {agent}")
        
        return agent
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow"""
        
        workflow = StateGraph(SupportState)
        
        # Add nodes
        workflow.add_node("router", self.route_query_node)
        workflow.add_node("documentation", self.documentation_node)
        workflow.add_node("order_status", self.order_status_node)
        workflow.add_node("refund", self.refund_node)
        
        # Set entry point
        workflow.set_entry_point("router")
        
        # Add conditional routing from router to agents
        workflow.add_conditional_edges(
            "router",
            self.route_to_agent,
            {
                "documentation": "documentation",
                "order_status": "order_status",
                "refund": "refund"
            }
        )
        
        # All agents lead to END
        workflow.add_edge("documentation", END)
        workflow.add_edge("order_status", END)
        workflow.add_edge("refund", END)
        
        return workflow.compile()
    
    def process_query(
        self,
        query: str,
        session_id: str = "default"
    ) -> Dict:
        """
        Process a customer query through the system
        
        Args:
            query: Customer query text
            session_id: Session identifier for context
            
        Returns:
            Response dictionary with resolution and metadata
        """
        logger.info(f"Processing query for session {session_id}: {query}")
        
        # Get conversation history
        history = self.context_manager.get_conversation_history(session_id)
        
        # Initialize state
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "customer_query": query,
            "query_intent": "unknown",
            "session_id": session_id,
            "context_references": {},
            "conversation_history": history,
            "current_agent": "",
            "resolution": "",
            "kb_results": [],
            "last_order": None,
            "refund_request": None,
            "context_manager": self.context_manager,
            "needs_escalation": False,
            "confidence_score": 0.0
        }
        
        # Run through graph
        result = self.graph.invoke(initial_state)
        
        # Extract response
        response = result.get("resolution", "I apologize, but I couldn't process your request.")
        intent = result.get("query_intent", "unknown")
        agent = result.get("current_agent", "unknown")
        confidence = result.get("confidence_score", 0.0)
        
        # Add conversation turn to context
        self.context_manager.add_turn(
            session_id=session_id,
            query=query,
            response=response,
            intent=intent,
            metadata={
                "agent": agent,
                "confidence": confidence,
                "kb_results_count": len(result.get("kb_results", [])),
                "order_id": result.get("last_order", {}).get("order_id") if result.get("last_order") else None
            }
        )
        
        logger.info(f"Query processed successfully by {agent} agent")
        
        return {
            "response": response,
            "intent": intent,
            "agent": agent,
            "confidence": confidence,
            "session_id": session_id,
            "kb_results": result.get("kb_results", []),
            "order_info": result.get("last_order"),
            "refund_request": result.get("refund_request")
        }
    
    def reset_session(self, session_id: str):
        """Reset a conversation session"""
        self.context_manager.reset_session(session_id)
        logger.info(f"Session reset: {session_id}")
    
    def get_session_info(self, session_id: str) -> Dict:
        """Get information about a session"""
        return self.context_manager.get_session_info(session_id)


