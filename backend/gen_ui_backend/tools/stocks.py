import random
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any
from langchain_core.tools import tool

@tool
def get_stocks_data(query: str = "popular") -> str:
    """
    Get mock stock market data for demonstration purposes.
    Can handle specific company names or stock symbols.
    
    Args:
        query: Company name, stock symbol, or category (e.g., "Apple", "AAPL", "tech", "popular")
    
    Returns:
        JSON string containing stock data with symbol, name, price, change, changePercent, volume, marketCap, and historical data
    """
    
    # Mock stock data with expanded database
    stocks_database = {
        "tech": [
            {"symbol": "AAPL", "name": "Apple Inc.", "base_price": 175.50},
            {"symbol": "GOOGL", "name": "Alphabet Inc.", "base_price": 142.30},
            {"symbol": "MSFT", "name": "Microsoft Corporation", "base_price": 378.85},
            {"symbol": "AMZN", "name": "Amazon.com Inc.", "base_price": 155.20},
            {"symbol": "TSLA", "name": "Tesla Inc.", "base_price": 248.50},
            {"symbol": "META", "name": "Meta Platforms Inc.", "base_price": 485.20},
            {"symbol": "NVDA", "name": "NVIDIA Corporation", "base_price": 875.30},
            {"symbol": "NFLX", "name": "Netflix Inc.", "base_price": 485.50},
        ],
        "finance": [
            {"symbol": "JPM", "name": "JPMorgan Chase & Co.", "base_price": 185.40},
            {"symbol": "BAC", "name": "Bank of America Corp.", "base_price": 35.20},
            {"symbol": "WFC", "name": "Wells Fargo & Company", "base_price": 45.80},
            {"symbol": "GS", "name": "Goldman Sachs Group Inc.", "base_price": 425.60},
            {"symbol": "MS", "name": "Morgan Stanley", "base_price": 95.30},
        ],
        "popular": [
            {"symbol": "AAPL", "name": "Apple Inc.", "base_price": 175.50},
            {"symbol": "GOOGL", "name": "Alphabet Inc.", "base_price": 142.30},
            {"symbol": "MSFT", "name": "Microsoft Corporation", "base_price": 378.85},
            {"symbol": "TSLA", "name": "Tesla Inc.", "base_price": 248.50},
            {"symbol": "AMZN", "name": "Amazon.com Inc.", "base_price": 155.20},
        ]
    }
    
    # Create a flat list for easy searching
    all_stocks = []
    for category in stocks_database.values():
        all_stocks.extend(category)
    
    # Function to generate historical data for a stock
    def generate_historical_data(stock, days=30):
        historical_data = []
        base_price = stock["base_price"]
        
        for i in range(days):
            date = datetime.now() - timedelta(days=days-1-i)
            # Generate price with some trend and volatility
            trend = random.uniform(-0.02, 0.02)  # Daily trend
            volatility = random.uniform(-0.05, 0.05)  # Daily volatility
            
            if i == 0:
                price = base_price
            else:
                prev_price = historical_data[-1]["price"]
                price = prev_price * (1 + trend + volatility)
            
            historical_data.append({
                "date": date.strftime("%Y-%m-%d"),
                "price": round(price, 2),
                "volume": random.randint(1000000, 50000000)
            })
        
        return historical_data
    
    # Select stocks based on query
    selected_stocks = []
    
    if query.lower() in stocks_database:
        selected_stocks = stocks_database[query.lower()]
    elif query.lower() == "all":
        for category in stocks_database.values():
            selected_stocks.extend(category)
    else:
        # Search for specific company by name or symbol
        query_lower = query.lower()
        found_stock = None
        
        for stock in all_stocks:
            if (query_lower in stock["name"].lower() or 
                query_lower == stock["symbol"].lower() or
                query_lower in stock["symbol"].lower()):
                found_stock = stock
                break
        
        if found_stock:
            selected_stocks = [found_stock]
        else:
            # Default to popular stocks if not found
            selected_stocks = stocks_database["popular"]
    
    # Generate mock data with realistic variations
    stocks_data = []
    for stock in selected_stocks:
        # Generate historical data first
        historical_data = generate_historical_data(stock, 30)
        
        # Current price is the last day's price
        current_price = historical_data[-1]["price"]
        
        # Calculate change from previous day
        previous_price = historical_data[-2]["price"] if len(historical_data) > 1 else current_price
        change_amount = current_price - previous_price
        change_percent = (change_amount / previous_price) * 100 if previous_price != 0 else 0
        
        # Generate random volume (millions)
        volume = random.randint(1000000, 50000000)
        
        # Generate market cap based on price and volume
        market_cap_billions = (current_price * volume) / 1000000000
        if market_cap_billions >= 1000:
            market_cap = f"${market_cap_billions/1000:.1f}T"
        else:
            market_cap = f"${market_cap_billions:.1f}B"
        
        stock_data = {
            "symbol": stock["symbol"],
            "name": stock["name"],
            "price": round(current_price, 2),
            "change": round(change_amount, 2),
            "changePercent": round(change_percent, 2),
            "volume": volume,
            "marketCap": market_cap,
            "historicalData": historical_data
        }
        stocks_data.append(stock_data)
    
    # Sort by market cap (descending) only if multiple stocks
    if len(stocks_data) > 1:
        stocks_data.sort(key=lambda x: x["price"] * x["volume"], reverse=True)
    
    # Return as JSON string
    return json.dumps(stocks_data, indent=2)
