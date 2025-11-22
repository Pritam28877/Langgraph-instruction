"""
Customer Support Multi-Agent Graph
"""

from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
from ..state.schemas import SupportState
from ..agents.classifier import QueryClassifier
from ..agents.technical_agent import TechnicalAgent
from ..agents.billing_agent import BillingAgent
from ..agents.general_agent import GeneralAgent
from ..tools.ticket_tools import TicketManager
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class CustomerSupportGraph:
    """Multi-agent customer support system"""
    
    def __init__(self):
        """Initialize support graph"""
        self.classifier = QueryClassifier()
        self.technical_agent = TechnicalAgent()
        self.billing_agent = BillingAgent()
        self.general_agent = GeneralAgent()
        self.ticket_manager = TicketManager()
        
        self.graph = self._build_graph()
        logger.info("Customer Support Graph initialized")
    
    def classify_query(self, state: SupportState) -> SupportState:
        """Classify the query"""
        return self.classifier.classify(state)
    
    def route_to_agent(self, state: SupportState) -> str:
        """Route query to appropriate agent"""
        category = state.get("query_category", "general")
        logger.info(f"Routing to {category} agent")
        return category
    
    def technical_node(self, state: SupportState) -> SupportState:
        """Technical agent node"""
        return self.technical_agent.handle(state)
    
    def billing_node(self, state: SupportState) -> SupportState:
        """Billing agent node"""
        return self.billing_agent.handle(state)
    
    def general_node(self, state: SupportState) -> SupportState:
        """General agent node"""
        return self.general_agent.handle(state)
    
    def check_escalation(self, state: SupportState) -> str:
        """Check if ticket needs escalation"""
        if state.get("escalate", False):
            logger.info("Query needs escalation")
            return "create_ticket"
        else:
            logger.info("Query resolved without escalation")
            return "end"
    
    def create_ticket_node(self, state: SupportState) -> SupportState:
        """Create escalation ticket"""
        query = state["customer_query"]
        category = state["query_category"]
        
        ticket = self.ticket_manager.create_ticket(
            customer="Customer",
            issue=query,
            category=category,
            priority="high"
        )
        
        logger.info(f"Created escalation ticket: {ticket['ticket_id']}")
        
        # Add ticket info to state
        ticket_message = f"\n\n[Ticket Created: {ticket['ticket_id']}]\nA support specialist will review your case and contact you shortly."
        
        resolution = state.get("resolution", "") + ticket_message
        
        return {
            **state,
            "ticket_info": ticket,
            "resolution": resolution
        }
    
    def _build_graph(self):
        """Build the support graph"""
        workflow = StateGraph(SupportState)
        
        # Add nodes
        workflow.add_node("classifier", self.classify_query)
        workflow.add_node("technical", self.technical_node)
        workflow.add_node("billing", self.billing_node)
        workflow.add_node("general", self.general_node)
        workflow.add_node("create_ticket", self.create_ticket_node)
        
        # Set entry point
        workflow.set_entry_point("classifier")
        
        # Add conditional routing after classification
        workflow.add_conditional_edges(
            "classifier",
            self.route_to_agent,
            {
                "technical": "technical",
                "billing": "billing",
                "general": "general"
            }
        )
        
        # Check for escalation after each agent
        for agent in ["technical", "billing", "general"]:
            workflow.add_conditional_edges(
                agent,
                self.check_escalation,
                {
                    "create_ticket": "create_ticket",
                    "end": END
                }
            )
        
        # End after ticket creation
        workflow.add_edge("create_ticket", END)
        
        return workflow.compile()
    
    def run(self, customer_query: str) -> dict:
        """Run the support system"""
        logger.info(f"Processing customer query: {customer_query}")
        
        initial_state = {
            "messages": [HumanMessage(content=customer_query)],
            "customer_query": customer_query,
            "query_category": "unknown",
            "ticket_info": None,
            "kb_results": [],
            "resolution": "",
            "escalate": False,
            "current_agent": "",
            "conversation_history": []
        }
        
        result = self.graph.invoke(initial_state)
        
        logger.info("Query processing completed")
        
        return result

