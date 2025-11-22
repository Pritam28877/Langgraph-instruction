"""
Documentation Agent
Handles product documentation queries using vector search
"""

import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict, List
from ..config.settings import support_settings
from ..services.vector_search.pinecone_service import PineconeVectorSearch

logger = logging.getLogger(__name__)


class DocumentationAgent:
    """Agent for handling product documentation queries"""
    
    def __init__(self, vector_search: PineconeVectorSearch):
        """
        Initialize documentation agent
        
        Args:
            vector_search: Pinecone vector search instance
        """
        self.llm = ChatOpenAI(
            api_key=support_settings.openai_api_key,
            model=support_settings.openai_model,
            temperature=0.2
        )
        self.vector_search = vector_search
        logger.info("Documentation Agent initialized")
    
    def handle(self, state: Dict) -> Dict:
        """
        Handle documentation query
        
        Args:
            state: Current state with query
            
        Returns:
            Updated state with resolution
        """
        query = state["customer_query"]
        
        logger.info(f"Documentation agent handling query: {query}")
        
        # Search knowledge base
        search_results = self.vector_search.search(query, top_k=3)
        
        if search_results:
            # Generate response using retrieved documents
            response = self._generate_response_with_context(query, search_results)
            
            # Store search results in state
            state["kb_results"] = search_results
        else:
            # No relevant documents found
            response = self._generate_fallback_response(query)
            state["kb_results"] = []
        
        state["resolution"] = response
        state["current_agent"] = "documentation"
        
        return state
    
    def _generate_response_with_context(self, query: str, search_results: List[Dict]) -> str:
        """Generate response using retrieved context"""
        
        # Build context from search results
        context_parts = []
        for i, result in enumerate(search_results, 1):
            text = result["text"]
            score = result["score"]
            context_parts.append(f"[Document {i} (Relevance: {score:.2f})]:\n{text}")
        
        context = "\n\n".join(context_parts)
        
        system_prompt = """You are a knowledgeable product support specialist. Answer the customer's question 
        using ONLY the information provided in the context documents. Be clear, concise, and helpful.
        
        Guidelines:
        - If the context contains the answer, provide it clearly and completely
        - Include specific details like model numbers, steps, or specifications when available
        - If the context doesn't fully answer the question, acknowledge what you can answer and what you cannot
        - Be professional and friendly
        - Do NOT make up information not in the context
        """
        
        user_message = f"""Customer Question: {query}

Context from Knowledge Base:
{context}

Please answer the customer's question based on the context provided above."""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ]
        
        response = self.llm.invoke(messages)
        
        # Add source reference
        full_response = f"""{response.content}

---
*This answer is based on {len(search_results)} relevant document(s) from our knowledge base.*
"""
        
        return full_response
    
    def _generate_fallback_response(self, query: str) -> str:
        """Generate response when no documents found"""
        
        response = f"""I apologize, but I couldn't find specific information about "{query}" in our knowledge base.

**Here's what you can do:**
1. **Contact our support team** directly for specialized assistance
2. **Check our website** at www.company.com/support for detailed documentation
3. **Rephrase your question** - sometimes different wording helps me find better answers
4. **Visit our FAQ** section for common questions and solutions

**Common topics I can help with:**
- Device setup and configuration
- Troubleshooting common issues
- Product specifications and features
- Warranty information
- Software updates and firmware

Would you like to ask about any of these topics, or can I help you with something else?
"""
        
        return response


