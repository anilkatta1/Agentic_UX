"use client";

import React from "react";
import { LineChart } from "@mui/x-charts/LineChart";

interface HistoricalData {
  date: string;
  price: number;
  volume: number;
}

interface StockData {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  marketCap: string;
  historicalData: HistoricalData[];
}

interface StocksProps {
  data: StockData[];
}

export function StocksLoading() {
  return (
    <div className="p-4 border rounded-lg bg-white shadow-sm animate-pulse">
      <div className="mb-2">
        <div className="h-6 bg-gray-200 rounded w-48 mb-2"></div>
      </div>
      <div className="space-y-3">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="flex items-center justify-between p-3 bg-gray-50 rounded border">
            <div className="flex items-center space-x-3">
              <div className="h-8 w-8 bg-gray-200 rounded"></div>
              <div>
                <div className="h-4 bg-gray-200 rounded w-16 mb-1"></div>
                <div className="h-3 bg-gray-200 rounded w-24"></div>
              </div>
            </div>
            <div className="text-right">
              <div className="h-4 bg-gray-200 rounded w-16 mb-1"></div>
              <div className="h-3 bg-gray-200 rounded w-12"></div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function Stocks({ data }: StocksProps) {
  if (!data || data.length === 0) {
    return (
      <div className="p-4 border rounded-lg bg-gray-50">
        <p className="text-gray-600">No stock data available.</p>
      </div>
    );
  }

  const formatPrice = (price: number) => `$${price.toFixed(2)}`;
  const formatChange = (change: number) => (change >= 0 ? `+${change.toFixed(2)}` : change.toFixed(2));
  const formatChangePercent = (changePercent: number) => (changePercent >= 0 ? `+${changePercent.toFixed(2)}%` : `${changePercent.toFixed(2)}%`);

  // For single stock, show detailed view with chart
  if (data.length === 1) {
    const stock = data[0];
    const chartData = stock.historicalData || [];
    
    return (
      <div className="p-4 border rounded-lg bg-white shadow-sm max-w-6xl">
        <div className="mb-4">
          <div className="flex items-center space-x-3 mb-2">
            <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center">
              <span className="text-blue-600 font-bold text-lg">
                {stock.symbol.charAt(0)}
              </span>
            </div>
            <div>
              <h3 className="text-xl font-semibold text-gray-800">{stock.symbol}</h3>
              <p className="text-sm text-gray-600">{stock.name}</p>
            </div>
          </div>
          
          <div className="flex items-center space-x-6 mb-4">
            <div>
              <div className="text-2xl font-bold text-gray-800">{formatPrice(stock.price)}</div>
              <div className={`text-sm flex items-center space-x-1 ${
                stock.change >= 0 ? 'text-green-600' : 'text-red-600'
              }`}>
                <span>{formatChange(stock.change)}</span>
                <span>({formatChangePercent(stock.changePercent)})</span>
              </div>
            </div>
            <div className="text-sm text-gray-600">
              <div>Volume: {stock.volume.toLocaleString()}</div>
              <div>Market Cap: {stock.marketCap}</div>
            </div>
          </div>
        </div>
        
        {chartData.length > 0 && (
          <div className="mb-4">
            <h4 className="text-sm font-medium text-gray-700 mb-2">30-Day Performance</h4>
            <div className="h-80 w-full overflow-x-auto">
              <div className="min-w-[800px]">
                <LineChart
                  xAxis={[{
                    dataKey: 'date',
                    scaleType: 'point',
                    tickFormatter: (value) => new Date(value).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }),
                    tickNumber: 10
                  }]}
                  series={[{
                    dataKey: 'price',
                    label: 'Price ($)',
                    color: stock.change >= 0 ? '#10b981' : '#ef4444'
                  }]}
                  dataset={chartData}
                  height={300}
                  width={800}
                  margin={{ left: 60, right: 40, top: 20, bottom: 60 }}
                  grid={{ vertical: true, horizontal: true }}
                />
              </div>
            </div>
          </div>
        )}
        
      </div>
    );
  }

  // For multiple stocks, show list view
  return (
    <div className="p-4 border rounded-lg bg-white shadow-sm">
      <div className="mb-4">
        <h3 className="text-lg font-semibold text-gray-800">Stock Market Data</h3>
        <p className="text-sm text-gray-600">Real-time stock information</p>
      </div>
      
      <div className="space-y-2">
        {data.map((stock, index) => (
          <div key={index} className="flex items-center justify-between p-3 bg-gray-50 rounded border hover:bg-gray-100 transition-colors">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                <span className="text-blue-600 font-bold text-sm">
                  {stock.symbol.charAt(0)}
                </span>
              </div>
              <div>
                <div className="font-semibold text-gray-800">{stock.symbol}</div>
                <div className="text-sm text-gray-600">{stock.name}</div>
              </div>
            </div>
            
            <div className="text-right">
              <div className="font-semibold text-gray-800">{formatPrice(stock.price)}</div>
              <div className={`text-sm flex items-center space-x-1 ${
                stock.change >= 0 ? 'text-green-600' : 'text-red-600'
              }`}>
                <span>{formatChange(stock.change)}</span>
                <span>({formatChangePercent(stock.changePercent)})</span>
              </div>
            </div>
            
            <div className="text-right text-sm text-gray-600">
              <div>Vol: {stock.volume.toLocaleString()}</div>
              <div>Mkt Cap: {stock.marketCap}</div>
            </div>
          </div>
        ))}
      </div>
      
    </div>
  );
}
