#!/usr/bin/env python3
"""
Unit tests for Polymarket MCP Server

Run tests with: python -m pytest test_server.py -v
"""

import unittest
import json
from unittest.mock import Mock, patch, MagicMock
from server import PolymarketMCPServer, PolymarketConfig


class TestPolymarketConfig(unittest.TestCase):
    """Test PolymarketConfig class"""
    
    def test_default_config(self):
        """Test default configuration"""
        config = PolymarketConfig()
        
        self.assertEqual(config.host, "https://clob.polymarket.com")
        self.assertEqual(config.chain_id, 137)
        self.assertEqual(config.signature_type, 1)
        self.assertIsNone(config.private_key)
        self.assertIsNone(config.proxy_address)
    
    def test_custom_config(self):
        """Test custom configuration"""
        config = PolymarketConfig(
            host="https://custom.host",
            private_key="test_key",
            proxy_address="test_address",
            signature_type=2,
            chain_id=1
        )
        
        self.assertEqual(config.host, "https://custom.host")
        self.assertEqual(config.private_key, "test_key")
        self.assertEqual(config.proxy_address, "test_address")
        self.assertEqual(config.signature_type, 2)
        self.assertEqual(config.chain_id, 1)


class TestPolymarketMCPServer(unittest.TestCase):
    """Test PolymarketMCPServer class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = PolymarketConfig(
            private_key="test_key",
            proxy_address="test_address"
        )
        self.server = PolymarketMCPServer(config=self.config)
    
    def test_server_initialization(self):
        """Test server initialization"""
        self.assertIsNotNone(self.server.config)
        self.assertEqual(self.server.config.private_key, "test_key")
        self.assertEqual(self.server.config.proxy_address, "test_address")
    
    def test_calculate_required_balance_buy(self):
        """Test balance calculation for BUY order"""
        result = self.server.calculate_required_balance(
            price=0.55,
            size=100,
            side="BUY"
        )
        
        self.assertAlmostEqual(result["required_balance"], 55.0, places=2)
        self.assertEqual(result["side"], "BUY")
        self.assertEqual(result["currency"], "USDC")
    
    def test_calculate_required_balance_sell(self):
        """Test balance calculation for SELL order"""
        result = self.server.calculate_required_balance(
            price=0.55,
            size=100,
            side="SELL"
        )
        
        self.assertAlmostEqual(result["required_balance"], 45.0, places=2)
        self.assertEqual(result["side"], "SELL")
    
    def test_calculate_required_balance_invalid_price(self):
        """Test balance calculation with invalid price"""
        result = self.server.calculate_required_balance(
            price=1.5,
            size=100,
            side="BUY"
        )
        
        self.assertIn("error", result)
        self.assertIn("Price must be between 0 and 1", result["error"])
    
    def test_calculate_required_balance_invalid_size(self):
        """Test balance calculation with invalid size"""
        result = self.server.calculate_required_balance(
            price=0.5,
            size=-10,
            side="BUY"
        )
        
        self.assertIn("error", result)
        self.assertIn("Size must be positive", result["error"])
    
    def test_calculate_required_balance_invalid_side(self):
        """Test balance calculation with invalid side"""
        result = self.server.calculate_required_balance(
            price=0.5,
            size=100,
            side="INVALID"
        )
        
        self.assertIn("error", result)
        self.assertIn("Side must be 'BUY' or 'SELL'", result["error"])
    
    def test_get_markets_no_client(self):
        """Test get_markets when client is not initialized"""
        server = PolymarketMCPServer()  # No credentials
        result = server.get_markets()
        
        self.assertIn("error", result)
    
    def test_place_order_no_client(self):
        """Test place_order when client is not initialized"""
        server = PolymarketMCPServer()  # No credentials
        result = server.place_order(
            token_id="test_token",
            price=0.5,
            size=100,
            side="BUY"
        )
        
        self.assertIn("error", result)
    
    def test_get_tools(self):
        """Test get_tools returns correct tools"""
        tools = self.server.get_tools()
        
        # Should return empty list if MCP is not installed
        if tools:
            tool_names = [tool.name for tool in tools]
            self.assertIn("get_markets", tool_names)
            self.assertIn("calculate_required_balance", tool_names)
            self.assertIn("place_order", tool_names)


class TestToolInputValidation(unittest.TestCase):
    """Test input validation for tools"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = PolymarketConfig(
            private_key="test_key",
            proxy_address="test_address"
        )
        self.server = PolymarketMCPServer(config=self.config)
    
    def test_calculate_balance_edge_cases(self):
        """Test edge cases for balance calculation"""
        # Price = 0
        result = self.server.calculate_required_balance(
            price=0,
            size=100,
            side="BUY"
        )
        self.assertEqual(result["required_balance"], 0)
        
        # Price = 1
        result = self.server.calculate_required_balance(
            price=1,
            size=100,
            side="BUY"
        )
        self.assertEqual(result["required_balance"], 100)
        
        # Size = 0.001
        result = self.server.calculate_required_balance(
            price=0.5,
            size=0.001,
            side="BUY"
        )
        self.assertAlmostEqual(result["required_balance"], 0.0005)


class TestErrorHandling(unittest.TestCase):
    """Test error handling"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = PolymarketConfig(
            private_key="test_key",
            proxy_address="test_address"
        )
        self.server = PolymarketMCPServer(config=self.config)
    
    def test_invalid_order_type(self):
        """Test invalid order type handling"""
        # This test would require mocking the client
        # For now, we just verify the method exists
        self.assertTrue(hasattr(self.server, "place_order"))


class TestDataStructures(unittest.TestCase):
    """Test data structures and return formats"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = PolymarketConfig(
            private_key="test_key",
            proxy_address="test_address"
        )
        self.server = PolymarketMCPServer(config=self.config)
    
    def test_balance_calculation_return_format(self):
        """Test return format of balance calculation"""
        result = self.server.calculate_required_balance(
            price=0.5,
            size=100,
            side="BUY"
        )
        
        # Check required fields
        self.assertIn("required_balance", result)
        self.assertIn("currency", result)
        self.assertIn("price", result)
        self.assertIn("size", result)
        self.assertIn("side", result)
        
        # Check types
        self.assertIsInstance(result["required_balance"], (int, float))
        self.assertIsInstance(result["currency"], str)
        self.assertEqual(result["currency"], "USDC")


def run_tests():
    """Run all tests"""
    unittest.main(argv=[''], exit=False, verbosity=2)


if __name__ == "__main__":
    run_tests()
