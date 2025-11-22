"""
Order Agent
Handles order status and tracking queries
"""

import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict
from ..config.settings import support_settings
from ..services.order_api.order_service import OrderStatusAPI

logger = logging.getLogger(__name__)


class OrderAgent:
    """Agent for handling order status queries"""
    
    def __init__(self, order_api: OrderStatusAPI):
        """
        Initialize order agent
        
        Args:
            order_api: Order status API instance
        """
        self.llm = ChatOpenAI(
            api_key=support_settings.openai_api_key,
            model=support_settings.openai_model,
            temperature=0.1
        )
        self.order_api = order_api
        logger.info("Order Agent initialized")
    
    def handle(self, state: Dict) -> Dict:
        """
        Handle order status query
        
        Args:
            state: Current state with query
            
        Returns:
            Updated state with resolution
        """
        query = state["customer_query"]
        
        logger.info(f"Order agent handling query: {query}")
        
        # Extract order ID from query or context
        order_id = self._extract_order_id(query, state)
        
        if order_id:
            order = self.order_api.get_order_status(order_id)
            
            if order:
                # Format order information
                response = self.order_api.format_order_response(order)
                
                # Store order info in state for context
                state["last_order"] = order
                
                # Update context with order ID for follow-ups
                if "context_manager" in state:
                    context_manager = state["context_manager"]
                    session_id = state.get("session_id", "default")
                    context_manager.set_context(session_id, "last_order_id", order_id)
            else:
                response = f"""I couldn't find an order with ID: {order_id}

**Please check:**
- Make sure the order ID is correct (format: ORD#####)
- Verify you're checking the right account
- Check your order confirmation email for the correct order ID

**Need more help?**
- Contact our support team with your order details
- Provide your email address, and I can search for your orders
- Check your order history in your account dashboard

Would you like to try another order ID?
"""
        else:
            # No order ID found, ask for it
            response = self._generate_order_id_request(query)
        
        state["resolution"] = response
        state["current_agent"] = "order_status"
        
        return state
    
    def _extract_order_id(self, query: str, state: Dict) -> str:
        """Extract order ID from query or context"""
        # Check for explicit order ID in query
        words = query.upper().split()
        for word in words:
            # Remove common punctuation
            word = word.strip('.,!?;:')
            if word.startswith("ORD") and len(word) >= 6:
                logger.info(f"Extracted order ID from query: {word}")
                return word
        
        # Check for order ID pattern (ORD followed by numbers)
        import re
        pattern = r'ORD\d{5,}'
        matches = re.findall(pattern, query.upper())
        if matches:
            logger.info(f"Extracted order ID using pattern: {matches[0]}")
            return matches[0]
        
        # Check context for implicit reference
        context_refs = state.get("context_references", {})
        if "order_id" in context_refs:
            order_id = context_refs["order_id"]
            logger.info(f"Using order ID from context: {order_id}")
            return order_id
        
        logger.info("No order ID found in query or context")
        return None
    
    def _generate_order_id_request(self, query: str) -> str:
        """Generate response asking for order ID"""
        
        system_prompt = """You are a helpful order support specialist. The customer is asking about an order 
        but hasn't provided the order ID yet. Politely ask for the order ID and explain where they can find it.
        Be friendly and helpful."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Customer query: {query}\n\nAsk for order ID politely.")
        ]
        
        response = self.llm.invoke(messages)
        
        full_response = f"""{response.content}

**To check your order status, I'll need your order ID.**

**Where to find your order ID:**
- Check your order confirmation email (subject: "Order Confirmation")
- Look for a number starting with "ORD" followed by 5 digits
- Example format: ORD12345

You can also provide:
- Your email address to search for all your orders
- Order date and purchase amount

Please share your order ID, and I'll get you the latest status right away!
"""
        
        return full_response


