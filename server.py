#!/usr/bin/env python3
"""
Polymarket MCP Server

A Model Context Protocol server that provides tools for interacting with Polymarket.
Supports market queries, balance calculations, and order placement.
"""

import os
import json
import logging
from typing import Any, Optional
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try to import MCP and Polymarket client
try:
    from mcp.server import Server
    from mcp.types import Tool, TextContent, ToolResult
except ImportError:
    logger.warning("MCP library not installed. Please run: pip install mcp")
    Server = None
    Tool = None
    TextContent = None
    ToolResult = None

try:
    from py_clob_client.client import ClobClient
    from py_clob_client.clob_types import OrderArgs, OrderType
    from py_clob_client.order_builder.constants import BUY, SELL
except ImportError:
    logger.warning("py-clob-client not installed. Please run: pip install py-clob-client")
    ClobClient = None


@dataclass
class PolymarketConfig:
    """Configuration for Polymarket MCP Server"""
    host: str = "https://clob.polymarket.com"
    private_key: Optional[str] = None
    proxy_address: Optional[str] = None
    signature_type: int = 1  # 1 for Magic/Email, 2 for browser wallet
    chain_id: int = 137  # Polygon mainnet


class PolymarketMCPServer:
    """MCP Server for Polymarket trading operations"""
    
    def __init__(self, config: Optional[PolymarketConfig] = None):
        """Initialize the Polymarket MCP Server
        
        Args:
            config: PolymarketConfig instance. If None, loads from environment variables.
        """
        if config is None:
            config = PolymarketConfig(
                host=os.getenv("POLYMARKET_HOST", "https://clob.polymarket.com"),
                private_key=os.getenv("POLYMARKET_PRIVATE_KEY"),
                proxy_address=os.getenv("POLYMARKET_PROXY_ADDRESS"),
                signature_type=int(os.getenv("POLYMARKET_SIGNATURE_TYPE", "1")),
                chain_id=int(os.getenv("POLYMARKET_CHAIN_ID", "137"))
            )
        
        self.config = config
        self.client: Optional[ClobClient] = None
        self.server: Optional[Server] = None
        
        # Initialize Polymarket client if credentials are available
        if self.config.private_key and self.config.proxy_address:
            self._init_client()
        else:
            logger.warning(
                "Polymarket credentials not fully configured. "
                "Set POLYMARKET_PRIVATE_KEY and POLYMARKET_PROXY_ADDRESS environment variables."
            )
    
    def _init_client(self):
        """Initialize the Polymarket CLOB client"""
        if ClobClient is None:
            logger.error("py-clob-client is not installed")
            return
        
        try:
            self.client = ClobClient(
                host=self.config.host,
                key=self.config.private_key,
                chain_id=self.config.chain_id,
                signature_type=self.config.signature_type,
                funder=self.config.proxy_address
            )
            logger.info("Polymarket client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Polymarket client: {e}")
            self.client = None
    
    def get_markets(self, limit: int = 10, query: Optional[str] = None) -> dict:
        """Get active Polymarket markets
        
        Args:
            limit: Maximum number of markets to return
            query: Optional search query to filter markets by topic
            
        Returns:
            Dictionary containing markets list or error message
        """
        if self.client is None:
            return {"error": "Polymarket client not initialized. Please configure credentials."}
        
        try:
            response = self.client.get_markets()
            
            # Handle dict response from API (with 'data' key)
            if isinstance(response, dict) and 'data' in response:
                markets = response['data']
            elif isinstance(response, list):
                markets = response
            else:
                return {"error": "Unexpected response format from API"}
            
            # Filter by query if provided
            if query:
                markets = [m for m in markets if query.lower() in m.get('question', '').lower()]
            
            # Limit results
            markets = markets[:limit]
            
            # Format response
            result = []
            for market in markets:
                # Get token IDs from market
                token_ids = market.get('token_ids', [])
                if not token_ids and 'tokens' in market:
                    # Alternative: get from tokens field
                    tokens_list = market.get('tokens', [])
                    if isinstance(tokens_list, list) and len(tokens_list) >= 2:
                        token_ids = [tokens_list[0].get('token_id'), tokens_list[1].get('token_id')]
                
                result.append({
                    "id": market.get('id'),
                    "question": market.get('question'),
                    "tokens": [
                        {
                            "type": "YES",
                            "token_id": token_ids[0] if len(token_ids) > 0 else None
                        },
                        {
                            "type": "NO",
                            "token_id": token_ids[1] if len(token_ids) > 1 else None
                        }
                    ]
                })
            
            return {"markets": result, "count": len(result)}
        
        except Exception as e:
            logger.error(f"Error fetching markets: {e}")
            return {"error": str(e)}
    
    def calculate_required_balance(self, price: float, size: float, side: str) -> dict:
        """Calculate required USDC balance for an order
        
        Args:
            price: Token price (0-1)
            size: Number of tokens to buy/sell
            side: "BUY" or "SELL"
            
        Returns:
            Dictionary with required balance or error message
        """
        try:
            if not (0 <= price <= 1):
                return {"error": "Price must be between 0 and 1"}
            
            if size <= 0:
                return {"error": "Size must be positive"}
            
            if side.upper() == "BUY":
                required_balance = price * size
            elif side.upper() == "SELL":
                required_balance = (1 - price) * size
            else:
                return {"error": "Side must be 'BUY' or 'SELL'"}
            
            return {
                "required_balance": required_balance,
                "currency": "USDC",
                "price": price,
                "size": size,
                "side": side.upper()
            }
        
        except Exception as e:
            logger.error(f"Error calculating balance: {e}")
            return {"error": str(e)}
    
    def place_order(
        self,
        token_id: str,
        price: float,
        size: float,
        side: str,
        order_type: str = "GTC",
        negrisk: bool = False
    ) -> dict:
        """Place an order on Polymarket
        
        Args:
            token_id: Token ID to trade
            price: Order price
            size: Order size
            side: "BUY" or "SELL"
            order_type: "GTC", "FOK", or "GTD"
            negrisk: Whether this is a negative risk market
            
        Returns:
            Dictionary with order result or error message
        """
        if self.client is None:
            return {"error": "Polymarket client not initialized. Please configure credentials."}
        
        try:
            # Set API credentials
            self.client.set_api_creds(self.client.create_or_derive_api_creds())
            
            # Create order arguments
            order_args = OrderArgs(
                price=price,
                size=size,
                side=BUY if side.upper() == "BUY" else SELL,
                token_id=token_id,
                negrisk=negrisk
            )
            
            # Create signed order
            signed_order = self.client.create_order(order_args)
            
            # Post order
            order_type_enum = OrderType[order_type.upper()]
            response = self.client.post_order(signed_order, order_type_enum)
            
            return {
                "success": True,
                "order_result": response,
                "details": {
                    "token_id": token_id,
                    "price": price,
                    "size": size,
                    "side": side.upper(),
                    "order_type": order_type.upper()
                }
            }
        
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return {"error": str(e), "details": {"token_id": token_id, "side": side}}
    
    def get_tools(self) -> list:
        """Get list of available tools for MCP
        
        Returns:
            List of Tool definitions
        """
        if Tool is None:
            return []
        
        return [
            Tool(
                name="get_markets",
                description="Get active Polymarket markets. Optionally filter by topic.",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "limit": {
                            "type": "integer",
                            "description": "Maximum number of markets to return (default: 10)",
                            "default": 10
                        },
                        "query": {
                            "type": "string",
                            "description": "Optional search query to filter markets by topic (e.g., 'Trump')"
                        }
                    }
                }
            ),
            Tool(
                name="calculate_required_balance",
                description="Calculate the required USDC balance for a given order",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "price": {
                            "type": "number",
                            "description": "Token price (0-1)"
                        },
                        "size": {
                            "type": "number",
                            "description": "Number of tokens to buy/sell"
                        },
                        "side": {
                            "type": "string",
                            "enum": ["BUY", "SELL"],
                            "description": "Order direction"
                        }
                    },
                    "required": ["price", "size", "side"]
                }
            ),
            Tool(
                name="place_order",
                description="Place an order on Polymarket",
                inputSchema={
                    "type": "object",
                    "properties": {
                        "token_id": {
                            "type": "string",
                            "description": "Token ID to trade"
                        },
                        "price": {
                            "type": "number",
                            "description": "Order price (0-1)"
                        },
                        "size": {
                            "type": "number",
                            "description": "Order size"
                        },
                        "side": {
                            "type": "string",
                            "enum": ["BUY", "SELL"],
                            "description": "Order direction"
                        },
                        "order_type": {
                            "type": "string",
                            "enum": ["GTC", "FOK", "GTD"],
                            "description": "Order type (default: GTC)",
                            "default": "GTC"
                        },
                        "negrisk": {
                            "type": "boolean",
                            "description": "Whether this is a negative risk market (default: false)",
                            "default": False
                        }
                    },
                    "required": ["token_id", "price", "size", "side"]
                }
            )
        ]
    
    async def handle_tool_call(self, tool_name: str, tool_input: dict) -> str:
        """Handle tool calls from MCP
        
        Args:
            tool_name: Name of the tool to call
            tool_input: Input parameters for the tool
            
        Returns:
            JSON string with tool result
        """
        try:
            if tool_name == "get_markets":
                result = self.get_markets(
                    limit=tool_input.get("limit", 10),
                    query=tool_input.get("query")
                )
            elif tool_name == "calculate_required_balance":
                result = self.calculate_required_balance(
                    price=tool_input["price"],
                    size=tool_input["size"],
                    side=tool_input["side"]
                )
            elif tool_name == "place_order":
                result = self.place_order(
                    token_id=tool_input["token_id"],
                    price=tool_input["price"],
                    size=tool_input["size"],
                    side=tool_input["side"],
                    order_type=tool_input.get("order_type", "GTC"),
                    negrisk=tool_input.get("negrisk", False)
                )
            else:
                result = {"error": f"Unknown tool: {tool_name}"}
            
            return json.dumps(result)
        
        except Exception as e:
            logger.error(f"Error handling tool call: {e}")
            return json.dumps({"error": str(e)})


def main():
    """Main entry point for the MCP server"""
    if Server is None:
        logger.error("MCP library is required. Please install: pip install mcp")
        return
    
    # Initialize the Polymarket MCP server
    polymarket_server = PolymarketMCPServer()
    
    # Create MCP server
    mcp_server = Server("polymarket-mcp")
    
    # Register tools
    for tool in polymarket_server.get_tools():
        mcp_server.add_tool(tool)
    
    logger.info("Polymarket MCP Server started successfully")
    logger.info(f"Available tools: {[t.name for t in polymarket_server.get_tools()]}")


if __name__ == "__main__":
    main()
