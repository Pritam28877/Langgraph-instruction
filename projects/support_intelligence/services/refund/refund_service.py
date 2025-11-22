"""
Refund Service
Handles refund requests and processing
"""

import logging
from typing import Dict, Optional
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)


class RefundService:
    """Service for managing refund requests"""
    
    def __init__(self):
        """Initialize refund service"""
        self.refund_requests = {}
        logger.info("Refund Service initialized")
    
    def create_refund_request(
        self,
        order_id: str,
        customer_email: str,
        reason: str,
        additional_details: Optional[str] = None
    ) -> Dict:
        """
        Create a new refund request
        
        Args:
            order_id: Order ID for refund
            customer_email: Customer email
            reason: Reason for refund
            additional_details: Additional information
            
        Returns:
            Refund request details
        """
        request_id = f"REF-{uuid.uuid4().hex[:8].upper()}"
        
        refund_request = {
            "request_id": request_id,
            "order_id": order_id,
            "customer_email": customer_email,
            "reason": reason,
            "additional_details": additional_details,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
            "updated_at": datetime.now().isoformat(),
            "priority": self._calculate_priority(reason)
        }
        
        self.refund_requests[request_id] = refund_request
        logger.info(f"Created refund request: {request_id} for order: {order_id}")
        
        return refund_request
    
    def _calculate_priority(self, reason: str) -> str:
        """Calculate priority based on reason"""
        reason_lower = reason.lower()
        
        # High priority reasons
        if any(word in reason_lower for word in ["damaged", "defective", "wrong item", "broken"]):
            return "high"
        
        # Medium priority reasons
        if any(word in reason_lower for word in ["not as described", "quality", "issue"]):
            return "medium"
        
        # Low priority reasons
        return "normal"
    
    def get_refund_request(self, request_id: str) -> Optional[Dict]:
        """Get refund request by ID"""
        return self.refund_requests.get(request_id)
    
    def get_eligibility(self, order_status: str, order_date: str) -> Dict:
        """
        Check refund eligibility
        
        Args:
            order_status: Order status
            order_date: Order date
            
        Returns:
            Eligibility information
        """
        eligible = True
        reason = []
        
        # Check order status
        if order_status.lower() == "cancelled":
            eligible = False
            reason.append("Order is already cancelled")
        
        # Check date (30-day policy)
        try:
            order_datetime = datetime.strptime(order_date, "%Y-%m-%d")
            days_since_order = (datetime.now() - order_datetime).days
            
            if days_since_order > 30:
                eligible = False
                reason.append("Order is outside the 30-day refund window")
        except:
            pass
        
        return {
            "eligible": eligible,
            "reasons": reason if not eligible else ["Order is eligible for refund"],
            "policy": "30-day money-back guarantee"
        }


