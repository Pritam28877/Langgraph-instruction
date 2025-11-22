"""
Tools for ticket management
"""
I
import json
from pathlib import Path
from typing import Optional


class TicketManager:
    """Manage customer support tickets"""
    
    def __init__(self):
        """Initialize ticket manager"""
        self.tickets_file = Path(__file__).parent.parent / "data" / "tickets.json"
        self.tickets = self._load_tickets()
    
    def _load_tickets(self) -> list[dict]:
        """Load tickets from JSON file"""
        if self.tickets_file.exists():
            with open(self.tickets_file, 'r') as f:
                return json.load(f)
        return []
    
    def _save_tickets(self) -> None:
        """Save tickets to JSON file"""
        with open(self.tickets_file, 'w') as f:
            json.dump(self.tickets, f, indent=2)
    
    def get_ticket(self, ticket_id: str) -> Optional[dict]:
        """Get ticket by ID"""
        for ticket in self.tickets:
            if ticket["ticket_id"].lower() == ticket_id.lower():
                return ticket
        return None
    
    def search_tickets(self, customer_name: str = None, category: str = None, 
                      status: str = None) -> list[dict]:
        """Search tickets by criteria"""
        results = self.tickets
        
        if customer_name:
            results = [t for t in results if customer_name.lower() in t["customer"].lower()]
        
        if category:
            results = [t for t in results if t["category"].lower() == category.lower()]
        
        if status:
            results = [t for t in results if t["status"].lower() == status.lower()]
        
        return results
    
    def create_ticket(self, customer: str, issue: str, category: str, 
                     priority: str = "medium") -> dict:
        """Create a new ticket"""
        # Generate ticket ID
        category_prefix = category.upper()[:4]
        existing_nums = [
            int(t["ticket_id"].split("-")[1]) 
            for t in self.tickets 
            if t["ticket_id"].startswith(category_prefix)
        ]
        next_num = max(existing_nums, default=0) + 1
        
        ticket = {
            "ticket_id": f"{category_prefix}-{next_num:03d}",
            "customer": customer,
            "issue": issue,
            "status": "open",
            "priority": priority,
            "category": category
        }
        
        self.tickets.append(ticket)
        self._save_tickets()
        
        return ticket
    
    def update_ticket_status(self, ticket_id: str, status: str) -> bool:
        """Update ticket status"""
        ticket = self.get_ticket(ticket_id)
        if ticket:
            ticket["status"] = status
            self._save_tickets()
            return True
        return False


class KnowledgeBase:
    """Search knowledge base"""
    
    def __init__(self):
        """Initialize knowledge base"""
        self.kb_file = Path(__file__).parent.parent / "data" / "knowledge_base.json"
        self.articles = self._load_kb()
    
    def _load_kb(self) -> list[dict]:
        """Load knowledge base from JSON"""
        if self.kb_file.exists():
            with open(self.kb_file, 'r') as f:
                return json.load(f)
        return []
    
    def search(self, query: str, category: str = None, limit: int = 3) -> list[dict]:
        """Search knowledge base"""
        results = []
        query_lower = query.lower()
        
        for article in self.articles:
            # Filter by category if specified
            if category and article["category"].lower() != category.lower():
                continue
            
            # Simple keyword matching
            question_match = any(word in article["question"].lower() for word in query_lower.split())
            answer_match = any(word in article["answer"].lower() for word in query_lower.split())
            
            if question_match or answer_match:
                results.append(article)
        
        return results[:limit]
    
    def get_by_category(self, category: str) -> list[dict]:
        """Get all articles for a category"""
        return [a for a in self.articles if a["category"].lower() == category.lower()]

