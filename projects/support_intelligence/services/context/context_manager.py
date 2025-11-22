"""
Conversation Context Manager
Maintains short-term memory for follow-up queries
"""

import logging
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict

logger = logging.getLogger(__name__)


class ConversationContext:
    """Manages session-scoped conversation context and memory"""
    
    def __init__(self, max_history: int = 10, timeout_minutes: int = 30):
        """
        Initialize conversation context manager
        
        Args:
            max_history: Maximum number of turns to remember
            timeout_minutes: Session timeout in minutes
        """
        self.max_history = max_history
        self.timeout_minutes = timeout_minutes
        
        # Session storage: session_id -> context
        self.sessions: Dict[str, Dict[str, Any]] = defaultdict(self._create_session)
        
        logger.info("Conversation Context Manager initialized")
    
    def _create_session(self) -> Dict[str, Any]:
        """Create a new session with default values"""
        return {
            "conversation_history": [],
            "last_query": None,
            "last_response": None,
            "last_order_id": None,
            "last_product": None,
            "last_category": None,
            "mentioned_items": [],
            "intent_history": [],
            "created_at": datetime.now(),
            "last_activity": datetime.now()
        }
    
    def add_turn(
        self,
        session_id: str,
        query: str,
        response: str,
        intent: Optional[str] = None,
        metadata: Optional[Dict] = None
    ):
        """
        Add a conversation turn to session history
        
        Args:
            session_id: Unique session identifier
            query: User query
            response: System response
            intent: Detected intent
            metadata: Additional metadata
        """
        session = self.sessions[session_id]
        
        # Update last activity
        session["last_activity"] = datetime.now()
        
        # Add to conversation history
        turn = {
            "timestamp": datetime.now().isoformat(),
            "query": query,
            "response": response,
            "intent": intent
        }
        
        if metadata:
            turn.update(metadata)
        
        session["conversation_history"].append(turn)
        
        # Keep only max_history turns
        if len(session["conversation_history"]) > self.max_history:
            session["conversation_history"] = session["conversation_history"][-self.max_history:]
        
        # Update last query/response
        session["last_query"] = query
        session["last_response"] = response
        
        # Track intent
        if intent:
            session["intent_history"].append(intent)
            if len(session["intent_history"]) > self.max_history:
                session["intent_history"] = session["intent_history"][-self.max_history:]
        
        logger.info(f"Added turn to session {session_id}")
    
    def get_context(self, session_id: str, key: str) -> Optional[Any]:
        """
        Get a specific context value
        
        Args:
            session_id: Session identifier
            key: Context key
            
        Returns:
            Context value or None
        """
        if not self._is_session_valid(session_id):
            return None
        
        return self.sessions[session_id].get(key)
    
    def set_context(self, session_id: str, key: str, value: Any):
        """
        Set a context value
        
        Args:
            session_id: Session identifier
            key: Context key
            value: Value to store
        """
        session = self.sessions[session_id]
        session[key] = value
        session["last_activity"] = datetime.now()
        logger.debug(f"Set context {key} for session {session_id}")
    
    def get_conversation_history(self, session_id: str) -> List[Dict]:
        """Get full conversation history for a session"""
        if not self._is_session_valid(session_id):
            return []
        
        return self.sessions[session_id]["conversation_history"]
    
    def get_recent_context(self, session_id: str, num_turns: int = 3) -> str:
        """
        Get recent conversation context as formatted text
        
        Args:
            session_id: Session identifier
            num_turns: Number of recent turns to include
            
        Returns:
            Formatted conversation context
        """
        if not self._is_session_valid(session_id):
            return ""
        
        history = self.sessions[session_id]["conversation_history"]
        recent = history[-num_turns:] if history else []
        
        if not recent:
            return ""
        
        context_lines = ["Recent conversation:"]
        for turn in recent:
            context_lines.append(f"User: {turn['query']}")
            context_lines.append(f"Assistant: {turn['response'][:100]}...")
        
        return "\n".join(context_lines)
    
    def extract_implicit_references(self, session_id: str, query: str) -> Dict[str, Any]:
        """
        Extract implicit references from query using context
        
        Args:
            session_id: Session identifier
            query: Current query
            
        Returns:
            Dictionary of resolved references
        """
        if not self._is_session_valid(session_id):
            return {}
        
        session = self.sessions[session_id]
        references = {}
        
        query_lower = query.lower()
        
        # Check for implicit order reference
        if any(word in query_lower for word in ["it", "my order", "that", "the order"]):
            if session.get("last_order_id"):
                references["order_id"] = session["last_order_id"]
        
        # Check for implicit product reference
        if any(word in query_lower for word in ["it", "that product", "the device", "this item"]):
            if session.get("last_product"):
                references["product"] = session["last_product"]
        
        # Check for follow-up questions
        if query_lower.startswith(("what about", "how about", "and", "also")):
            references["is_followup"] = True
            references["last_query"] = session.get("last_query")
        
        logger.debug(f"Extracted references: {references}")
        return references
    
    def reset_session(self, session_id: str):
        """Reset a specific session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Reset session: {session_id}")
    
    def _is_session_valid(self, session_id: str) -> bool:
        """Check if session exists and hasn't timed out"""
        if session_id not in self.sessions:
            return False
        
        session = self.sessions[session_id]
        last_activity = session["last_activity"]
        
        # Check timeout
        if datetime.now() - last_activity > timedelta(minutes=self.timeout_minutes):
            logger.info(f"Session {session_id} timed out")
            self.reset_session(session_id)
            return False
        
        return True
    
    def get_all_sessions(self) -> List[str]:
        """Get list of all active session IDs"""
        # Clean up expired sessions first
        self._cleanup_expired_sessions()
        return list(self.sessions.keys())
    
    def _cleanup_expired_sessions(self):
        """Remove expired sessions"""
        expired = []
        now = datetime.now()
        
        for session_id, session in self.sessions.items():
            if now - session["last_activity"] > timedelta(minutes=self.timeout_minutes):
                expired.append(session_id)
        
        for session_id in expired:
            del self.sessions[session_id]
            logger.info(f"Cleaned up expired session: {session_id}")
    
    def get_session_info(self, session_id: str) -> Optional[Dict]:
        """Get session information and statistics"""
        if not self._is_session_valid(session_id):
            return None
        
        session = self.sessions[session_id]
        
        return {
            "session_id": session_id,
            "created_at": session["created_at"].isoformat(),
            "last_activity": session["last_activity"].isoformat(),
            "num_turns": len(session["conversation_history"]),
            "last_query": session.get("last_query"),
            "intents": session.get("intent_history", [])
        }


