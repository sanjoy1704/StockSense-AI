import React from 'react';
import { SearchX, RotateCcw } from 'lucide-react';

export default function EmptyState({ query, onClear }) {
  return (
    <div className="bg-navy-900 border border-navy-800 rounded-xl p-8 text-center my-4">
      <div className="w-12 h-12 rounded-full bg-navy-800 text-slate-400 flex items-center justify-center mx-auto mb-3">
        <SearchX className="w-6 h-6" />
      </div>
      <h4 className="text-sm font-semibold text-white mb-1">
        No stocks matching &ldquo;{query}&rdquo;
      </h4>
      <p className="text-xs text-slate-400 max-w-sm mx-auto mb-4">
        Try searching by company symbol (e.g. RELIANCE, TCS, INFY) or sector (e.g. IT, Banking, Energy).
      </p>
      {onClear && (
        <button
          onClick={onClear}
          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-md bg-navy-800 hover:bg-navy-700 text-slate-200 text-xs font-medium border border-navy-700 transition-colors"
        >
          <RotateCcw className="w-3 h-3 text-emerald-400" />
          <span>Clear search & filter</span>
        </button>
      )}
    </div>
  );
}
