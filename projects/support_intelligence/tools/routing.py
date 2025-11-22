"""
Intelligent Routing Logic
Routes queries to appropriate agents based on intent detection
"""

import logging
from typing import Dict, Tuple
import re

logger = logging.getLogger(__name__)


class IntentRouter:
    """Routes customer queries to appropriate agents"""
    
    def __init__(self):
        """Initialize router with keyword patterns"""
        
        # Refund intent patterns (highest priority)
        self.refund_keywords = [
            "refund", "return", "money back", "cancel order", "cancellation",
            "send back", "don't want", "not satisfied", "damaged", "defective",
            "wrong item", "broken", "return policy", "get my money back"
        ]
        
        # Order status patterns
        self.order_keywords = [
            "order status", "track order", "where is my order", "order number",
            "tracking", "shipped", "delivery", "when will it arrive", "eta",
            "order id", "ORD", "tracking number", "package", "shipment"
        ]
        
        # Documentation patterns
        self.documentation_keywords = [
            "how to", "how do i", "setup", "install", "configure", "reset",
            "update", "firmware", "software", "specification", "specs",
            "support", "warranty", "bluetooth", "wifi", "connect", "pair",
            "manual", "instructions", "guide", "feature", "capability",
            "compatible", "works with", "troubleshoot", "not working", "issue"
        ]
        
        logger.info("Intent Router initialized")
    
    def route(self, query: str, context: Dict = None) -> Tuple[str, float, str]:
        """
        Route query to appropriate agent
        
        Args:
            query: Customer query text
            context: Additional context for routing
            
        Returns:
            Tuple of (intent, confidence, explanation)
        """
        query_lower = query.lower()
        
        # Check for refund intent (highest priority)
        refund_score = self._calculate_keyword_score(query_lower, self.refund_keywords)
        
        # Check for order status intent
        order_score = self._calculate_keyword_score(query_lower, self.order_keywords)
        
        # Also check for explicit order ID pattern
        if self._has_order_id_pattern(query):
            order_score += 0.3
        
        # Check for documentation intent
        doc_score = self._calculate_keyword_score(query_lower, self.documentation_keywords)
        
        # Determine intent based on scores
        scores = {
            "refund": refund_score,
            "order_status": order_score,
            "documentation": doc_score
        }
        
        # Get highest scoring intent
        max_intent = max(scores, key=scores.get)
        max_score = scores[max_intent]
        
        # Require minimum confidence threshold
        if max_score < 0.1:
            intent = "documentation"  # Default to documentation
            confidence = 0.5
            explanation = "No strong intent detected, defaulting to documentation search"
        else:
            intent = max_intent
            confidence = min(max_score, 1.0)
            explanation = self._generate_explanation(intent, confidence, query)
        
        logger.info(f"Routed query to '{intent}' with confidence {confidence:.2f}")
        logger.debug(f"Scores - Refund: {refund_score:.2f}, Order: {order_score:.2f}, Doc: {doc_score:.2f}")
        
        return intent, confidence, explanation
    
    def _calculate_keyword_score(self, query: str, keywords: list) -> float:
        """Calculate score based on keyword matches"""
        matches = 0
        total_weight = 0
        
        for keyword in keywords:
            if keyword in query:
                matches += 1
                # Longer keywords get higher weight
                weight = len(keyword.split())
                total_weight += weight
        
        if matches == 0:
            return 0.0
        
        # Normalize score
        score = total_weight / len(keywords)
        
        return min(score, 1.0)
    
    def _has_order_id_pattern(self, query: str) -> bool:
        """Check if query contains order ID pattern"""
        pattern = r'ORD\d{5,}'
        return bool(re.search(pattern, query.upper()))
    
    def _generate_explanation(self, intent: str, confidence: float, query: str) -> str:
        """Generate explanation for routing decision"""
        explanations = {
            "refund": f"Detected refund-related keywords with {confidence:.0%} confidence",
            "order_status": f"Detected order status inquiry with {confidence:.0%} confidence",
            "documentation": f"Detected product documentation query with {confidence:.0%} confidence"
        }
        
        return explanations.get(intent, f"Routed to {intent}")
    
    def detect_implicit_references(self, query: str, context_manager, session_id: str) -> Dict:
        """
        Detect implicit references using conversation context
        
        Args:
            query: Current query
            context_manager: Context manager instance
            session_id: Session ID
            
        Returns:
            Dictionary of detected references
        """
        if not context_manager:
            return {}
        
        return context_manager.extract_implicit_references(session_id, query)


