"""
Mock Order Status API Service
Simulates an order management system
"""

import logging
from typing import Optional, Dict
from datetime import datetime, timedelta
import json
from pathlib import Path

logger = logging.getLogger(__name__)


class OrderStatusAPI:
    """Mock API for order status queries"""
    
    def __init__(self, orders_file: Optional[Path] = None):
        """
        Initialize Order Status API
        
        Args:
            orders_file: Path to orders JSON file
        """
        self.orders_file = orders_file
        self.orders = {}
        self._load_orders()
        logger.info("Order Status API initialized")
    
    def _load_orders(self):
        """Load orders from file or create mock data"""
        if self.orders_file and self.orders_file.exists():
            try:
                with open(self.orders_file, 'r') as f:
                    self.orders = json.load(f)
                logger.info(f"Loaded {len(self.orders)} orders from file")
            except Exception as e:
                logger.warning(f"Error loading orders file: {e}, using mock data")
                self._create_mock_orders()
        else:
            self._create_mock_orders()
    
    def _create_mock_orders(self):
        """Create mock order data"""
        today = datetime.now()
        
        self.orders = {
            "ORD12345": {
                "order_id": "ORD12345",
                "customer_email": "john.doe@example.com",
                "customer_name": "John Doe",
                "status": "shipped",
                "items": [
                    {
                        "name": "USB-C Hub 7-in-1",
                        "quantity": 1,
                        "price": 49.99
                    }
                ],
                "total_amount": 49.99,
                "order_date": (today - timedelta(days=5)).strftime("%Y-%m-%d"),
                "shipped_date": (today - timedelta(days=2)).strftime("%Y-%m-%d"),
                "estimated_delivery": (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                "tracking_number": "1Z999AA10123456784",
                "carrier": "UPS"
            },
            "ORD67890": {
                "order_id": "ORD67890",
                "customer_email": "jane.smith@example.com",
                "customer_name": "Jane Smith",
                "status": "processing",
                "items": [
                    {
                        "name": "Wireless Keyboard",
                        "quantity": 1,
                        "price": 79.99
                    },
                    {
                        "name": "Ergonomic Mouse",
                        "quantity": 1,
                        "price": 39.99
                    }
                ],
                "total_amount": 119.98,
                "order_date": (today - timedelta(days=1)).strftime("%Y-%m-%d"),
                "shipped_date": None,
                "estimated_delivery": (today + timedelta(days=5)).strftime("%Y-%m-%d"),
                "tracking_number": None,
                "carrier": None
            },
            "ORD11111": {
                "order_id": "ORD11111",
                "customer_email": "bob.wilson@example.com",
                "customer_name": "Bob Wilson",
                "status": "delivered",
                "items": [
                    {
                        "name": "Laptop Stand",
                        "quantity": 1,
                        "price": 34.99
                    }
                ],
                "total_amount": 34.99,
                "order_date": (today - timedelta(days=10)).strftime("%Y-%m-%d"),
                "shipped_date": (today - timedelta(days=8)).strftime("%Y-%m-%d"),
                "estimated_delivery": (today - timedelta(days=3)).strftime("%Y-%m-%d"),
                "delivery_date": (today - timedelta(days=3)).strftime("%Y-%m-%d"),
                "tracking_number": "1Z999AA10987654321",
                "carrier": "UPS"
            },
            "ORD22222": {
                "order_id": "ORD22222",
                "customer_email": "alice.jones@example.com",
                "customer_name": "Alice Jones",
                "status": "cancelled",
                "items": [
                    {
                        "name": "Webcam HD Pro",
                        "quantity": 1,
                        "price": 89.99
                    }
                ],
                "total_amount": 89.99,
                "order_date": (today - timedelta(days=7)).strftime("%Y-%m-%d"),
                "cancelled_date": (today - timedelta(days=6)).strftime("%Y-%m-%d"),
                "cancellation_reason": "Customer request",
                "refund_status": "completed",
                "refund_date": (today - timedelta(days=5)).strftime("%Y-%m-%d")
            },
            "ORD33333": {
                "order_id": "ORD33333",
                "customer_email": "mike.brown@example.com",
                "customer_name": "Mike Brown",
                "status": "pending",
                "items": [
                    {
                        "name": "Bluetooth Speaker",
                        "quantity": 2,
                        "price": 59.99
                    }
                ],
                "total_amount": 119.98,
                "order_date": today.strftime("%Y-%m-%d"),
                "shipped_date": None,
                "estimated_delivery": (today + timedelta(days=7)).strftime("%Y-%m-%d"),
                "tracking_number": None,
                "carrier": None
            }
        }
        
        logger.info(f"Created {len(self.orders)} mock orders")
    
    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """
        Get order status by order ID
        
        Args:
            order_id: Order ID to look up
            
        Returns:
            Order information dict or None if not found
        """
        order = self.orders.get(order_id.upper())
        
        if order:
            logger.info(f"Order found: {order_id}")
            return order
        else:
            logger.info(f"Order not found: {order_id}")
            return None
    
    def get_orders_by_email(self, email: str) -> list[Dict]:
        """
        Get all orders for a customer email
        
        Args:
            email: Customer email address
            
        Returns:
            List of orders
        """
        orders = [
            order for order in self.orders.values()
            if order.get("customer_email", "").lower() == email.lower()
        ]
        logger.info(f"Found {len(orders)} orders for email: {email}")
        return orders
    
    def is_valid_order_id(self, order_id: str) -> bool:
        """Check if order ID format is valid"""
        order_id = order_id.upper()
        return order_id.startswith("ORD") and len(order_id) >= 6
    
    def format_order_response(self, order: Dict) -> str:
        """Format order information as readable text"""
        if not order:
            return "Order not found. Please check the order ID and try again."
        
        status = order["status"].upper()
        order_id = order["order_id"]
        
        # Build item list
        items_text = "\n".join([
            f"  - {item['name']} (Qty: {item['quantity']}) - ${item['price']:.2f}"
            for item in order["items"]
        ])
        
        response = f"""📦 **Order Status: {status}**

**Order ID:** {order_id}
**Order Date:** {order['order_date']}
**Total Amount:** ${order['total_amount']:.2f}

**Items:**
{items_text}
"""
        
        # Add status-specific information
        if status == "SHIPPED":
            response += f"""
**Shipped Date:** {order['shipped_date']}
**Estimated Delivery:** {order['estimated_delivery']}
**Tracking Number:** {order['tracking_number']}
**Carrier:** {order['carrier']}

Your order is on its way! You can track your package using the tracking number above.
"""
        elif status == "DELIVERED":
            response += f"""
**Delivered Date:** {order['delivery_date']}
**Tracking Number:** {order['tracking_number']}

Your order has been successfully delivered! We hope you enjoy your purchase.
"""
        elif status == "PROCESSING":
            response += f"""
**Estimated Delivery:** {order['estimated_delivery']}

Your order is being processed and will be shipped soon. You'll receive a tracking number once it ships.
"""
        elif status == "PENDING":
            response += f"""
**Estimated Delivery:** {order['estimated_delivery']}

Your order is pending confirmation. We'll update you once it's confirmed and begins processing.
"""
        elif status == "CANCELLED":
            response += f"""
**Cancelled Date:** {order['cancelled_date']}
**Reason:** {order.get('cancellation_reason', 'N/A')}
**Refund Status:** {order.get('refund_status', 'pending').upper()}
"""
            if order.get('refund_date'):
                response += f"**Refund Processed:** {order['refund_date']}\n"
        
        return response.strip()


