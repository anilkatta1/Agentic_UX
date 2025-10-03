import React from "react";

interface DatabaseProps {
  data?: string;
}

export function Database({ data }: DatabaseProps) {
  if (!data) {
    return (
      <div className="p-4 border rounded-lg bg-gray-50">
        <p className="text-gray-600">No database results available.</p>
      </div>
    );
  }

  return (
    <div className="p-4 border rounded-lg bg-white shadow-sm">
      <div className="mb-2">
        <h3 className="text-lg font-semibold text-gray-800">Database Query Results</h3>
      </div>
      <div className="bg-gray-50 p-3 rounded border">
        <pre className="text-sm font-mono whitespace-pre-wrap text-gray-800">
          {data}
        </pre>
      </div>
    </div>
  );
}

export function DatabaseLoading() {
  return (
    <div className="p-4 border rounded-lg bg-gray-50 animate-pulse">
      <div className="mb-2">
        <div className="h-5 bg-gray-300 rounded w-48 mb-2"></div>
      </div>
      <div className="bg-gray-200 p-3 rounded border">
        <div className="space-y-2">
          <div className="h-4 bg-gray-300 rounded w-full"></div>
          <div className="h-4 bg-gray-300 rounded w-3/4"></div>
          <div className="h-4 bg-gray-300 rounded w-1/2"></div>
        </div>
      </div>
    </div>
  );
}
