"""
Refund Specialist Agent
Handles refund-related queries and escalations
"""

import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict
from ..config.settings import support_settings
from ..services.refund.refund_service import RefundService
from ..services.order_api.order_service import OrderStatusAPI

logger = logging.getLogger(__name__)


class RefundSpecialistAgent:
    """Specialized agent for handling refund requests"""
    
    def __init__(self, order_api: OrderStatusAPI, refund_service: RefundService):
        """
        Initialize refund specialist agent
        
        Args:
            order_api: Order status API instance
            refund_service: Refund service instance
        """
        self.llm = ChatOpenAI(
            api_key=support_settings.openai_api_key,
            model=support_settings.openai_model,
            temperature=0.3
        )
        self.order_api = order_api
        self.refund_service = refund_service
        logger.info("Refund Specialist Agent initialized")
    
    def handle(self, state: Dict) -> Dict:
        """
        Handle refund-related query
        
        Args:
            state: Current state with query and context
            
        Returns:
            Updated state with resolution
        """
        query = state["customer_query"]
        session_id = state.get("session_id", "default")
        
        logger.info(f"Refund agent handling query: {query}")
        
        # Extract order ID if mentioned
        order_id = self._extract_order_id(query, state)
        
        response = ""
        
        # If order ID found, check eligibility
        if order_id:
            order = self.order_api.get_order_status(order_id)
            
            if order:
                # Check eligibility
                eligibility = self.refund_service.get_eligibility(
                    order["status"],
                    order["order_date"]
                )
                
                if eligibility["eligible"]:
                    # Create refund request
                    refund_request = self.refund_service.create_refund_request(
                        order_id=order_id,
                        customer_email=order.get("customer_email", ""),
                        reason=query,
                        additional_details=None
                    )
                    
                    response = self._generate_approved_response(order, refund_request)
                    
                    # Update state with refund info
                    state["refund_request"] = refund_request
                else:
                    response = self._generate_ineligible_response(order, eligibility)
            else:
                response = f"I couldn't find order {order_id}. Please verify the order ID and try again."
        else:
            # No order ID provided, ask for it
            response = self._generate_general_refund_response(query)
        
        state["resolution"] = response
        state["current_agent"] = "refund_specialist"
        
        return state
    
    def _extract_order_id(self, query: str, state: Dict) -> str:
        """Extract order ID from query or context"""
        # Check explicit mentions
        words = query.upper().split()
        for word in words:
            if word.startswith("ORD") and len(word) >= 6:
                return word
        
        # Check context for implicit reference
        context_refs = state.get("context_references", {})
        if "order_id" in context_refs:
            return context_refs["order_id"]
        
        return None
    
    def _generate_approved_response(self, order: Dict, refund_request: Dict) -> str:
        """Generate response for approved refund"""
        system_prompt = """You are a helpful refund specialist. Generate a professional and empathetic response 
        confirming a refund request has been created. Be warm, understanding, and clear about next steps."""
        
        context = f"""
Order ID: {order['order_id']}
Order Total: ${order['total_amount']:.2f}
Refund Request ID: {refund_request['request_id']}
Status: {refund_request['status']}
Priority: {refund_request['priority']}

Policy: 30-day money-back guarantee
Next Steps: Our team will review within 24-48 hours
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Generate a refund approval message with this context:\n{context}")
        ]
        
        response = self.llm.invoke(messages)
        
        # Add structured information
        full_response = f"""{response.content}

---
**Refund Request Details:**
- Request ID: {refund_request['request_id']}
- Order ID: {order['order_id']}
- Amount: ${order['total_amount']:.2f}
- Status: {refund_request['status'].upper()}
- Priority: {refund_request['priority'].upper()}

**What happens next:**
1. Our team will review your request within 24-48 hours
2. We may contact you for additional information if needed
3. Once approved, the refund will be processed to your original payment method
4. Please allow 5-7 business days for the refund to appear

You'll receive email updates at each step of the process.
"""
        
        return full_response
    
    def _generate_ineligible_response(self, order: Dict, eligibility: Dict) -> str:
        """Generate response for ineligible refund"""
        reasons = "\n".join([f"- {reason}" for reason in eligibility["reasons"]])
        
        response = f"""I understand you'd like to request a refund for order {order['order_id']}.

Unfortunately, this order is not eligible for a standard refund for the following reason(s):

{reasons}

**Order Details:**
- Order ID: {order['order_id']}
- Order Date: {order['order_date']}
- Status: {order['status'].upper()}
- Amount: ${order['total_amount']:.2f}

**What you can do:**
- If you received a damaged or defective product, we may make an exception. Please provide details and photos.
- Contact our customer service team directly at support@company.com for special consideration
- Review our full refund policy on our website

Is there anything else I can help you with regarding this order?
"""
        
        return response
    
    def _generate_general_refund_response(self, query: str) -> str:
        """Generate general refund guidance"""
        system_prompt = """You are a helpful refund specialist. Provide clear information about the refund policy 
        and politely ask for the order ID to proceed with the refund request. Be professional and empathetic."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Customer query: {query}\n\nProvide refund policy info and ask for order ID.")
        ]
        
        response = self.llm.invoke(messages)
        
        full_response = f"""{response.content}

**Our Refund Policy:**
- 30-day money-back guarantee on all products
- Items must be in original condition (exceptions for defective items)
- Refunds processed to original payment method
- Processing time: 5-7 business days after approval

**To process your refund request, I'll need:**
1. Your order ID (format: ORD#####)
2. Reason for the refund
3. Any relevant details about the issue

Please provide your order ID so I can assist you further.
"""
        
        return full_response


