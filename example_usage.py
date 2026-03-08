#!/usr/bin/env python3
"""
Example usage of Polymarket MCP Server

This file demonstrates how to use the Polymarket MCP server
to perform common trading operations.
"""

import asyncio
import json
from server import PolymarketMCPServer, PolymarketConfig


def example_1_get_markets():
    """Example 1: Query markets"""
    print("\n" + "="*60)
    print("Example 1: Query Markets")
    print("="*60)
    
    server = PolymarketMCPServer()
    
    # Get first 5 markets
    print("\n1. Getting first 5 markets...")
    result = server.get_markets(limit=5)
    print(json.dumps(result, indent=2))
    
    # Search for specific topic
    print("\n2. Searching for 'Trump' related markets...")
    result = server.get_markets(limit=3, query="Trump")
    print(json.dumps(result, indent=2))


def example_2_calculate_balance():
    """Example 2: Calculate required balance"""
    print("\n" + "="*60)
    print("Example 2: Calculate Required Balance")
    print("="*60)
    
    server = PolymarketMCPServer()
    
    # Example 1: Buy order
    print("\n1. Calculate balance for BUY order (price=0.55, size=100)...")
    result = server.calculate_required_balance(price=0.55, size=100, side="BUY")
    print(json.dumps(result, indent=2))
    print(f"   → You need {result['required_balance']} USDC")
    
    # Example 2: Sell order
    print("\n2. Calculate balance for SELL order (price=0.55, size=100)...")
    result = server.calculate_required_balance(price=0.55, size=100, side="SELL")
    print(json.dumps(result, indent=2))
    print(f"   → You need {result['required_balance']} USDC")
    
    # Example 3: Different prices
    print("\n3. Calculate balance for different prices...")
    for price in [0.10, 0.50, 0.90]:
        result = server.calculate_required_balance(price=price, size=50, side="BUY")
        print(f"   Price {price}: {result['required_balance']} USDC")


def example_3_place_order():
    """Example 3: Place an order (requires valid credentials)"""
    print("\n" + "="*60)
    print("Example 3: Place Order")
    print("="*60)
    
    # Note: This example requires valid Polymarket credentials
    # Set POLYMARKET_PRIVATE_KEY and POLYMARKET_PROXY_ADDRESS environment variables
    
    server = PolymarketMCPServer()
    
    if server.client is None:
        print("\n⚠️  Polymarket client not initialized.")
        print("   To use this example, set the following environment variables:")
        print("   - POLYMARKET_PRIVATE_KEY")
        print("   - POLYMARKET_PROXY_ADDRESS")
        print("   - POLYMARKET_SIGNATURE_TYPE (optional, default: 1)")
        return
    
    print("\n1. Placing a BUY order...")
    print("   Token ID: 114304586861386186441621124384163963092522056897081085884483958561365015034812")
    print("   Price: 0.01")
    print("   Size: 5.0")
    print("   Side: BUY")
    print("   Order Type: GTC")
    
    result = server.place_order(
        token_id="114304586861386186441621124384163963092522056897081085884483958561365015034812",
        price=0.01,
        size=5.0,
        side="BUY",
        order_type="GTC"
    )
    
    print("\nResult:")
    print(json.dumps(result, indent=2))


def example_4_tool_definitions():
    """Example 4: Show available tools"""
    print("\n" + "="*60)
    print("Example 4: Available Tools")
    print("="*60)
    
    server = PolymarketMCPServer()
    tools = server.get_tools()
    
    print(f"\nTotal tools available: {len(tools)}\n")
    
    for i, tool in enumerate(tools, 1):
        print(f"{i}. {tool.name}")
        print(f"   Description: {tool.description}")
        print(f"   Input Schema:")
        print(f"   {json.dumps(tool.inputSchema, indent=6)}")
        print()


async def example_5_async_tool_call():
    """Example 5: Async tool call handling"""
    print("\n" + "="*60)
    print("Example 5: Async Tool Call Handling")
    print("="*60)
    
    server = PolymarketMCPServer()
    
    # Example tool calls
    tool_calls = [
        {
            "name": "get_markets",
            "input": {"limit": 3, "query": "Trump"}
        },
        {
            "name": "calculate_required_balance",
            "input": {"price": 0.25, "size": 200, "side": "BUY"}
        }
    ]
    
    for call in tool_calls:
        print(f"\nCalling tool: {call['name']}")
        print(f"Input: {call['input']}")
        
        result = await server.handle_tool_call(call['name'], call['input'])
        print(f"Result: {result}")


def main():
    """Run all examples"""
    print("\n" + "="*60)
    print("Polymarket MCP Server - Usage Examples")
    print("="*60)
    
    try:
        # Run synchronous examples
        example_1_get_markets()
        example_2_calculate_balance()
        example_3_place_order()
        example_4_tool_definitions()
        
        # Run async example
        print("\nRunning async example...")
        asyncio.run(example_5_async_tool_call())
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
