import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

export default function ErrorState({ title = "Failed to load market data", message, onRetry }) {
  return (
    <div className="bg-navy-900 border border-ruby-500/30 rounded-xl p-6 text-center max-w-lg mx-auto shadow-glow-ruby my-6">
      <div className="w-12 h-12 rounded-full bg-ruby-500/10 border border-ruby-500/20 text-ruby-400 flex items-center justify-center mx-auto mb-3">
        <AlertTriangle className="w-6 h-6" />
      </div>
      <h3 className="text-base font-bold text-white mb-1">{title}</h3>
      <p className="text-xs text-slate-300 mb-4 leading-relaxed">
        {message || "The financial backend is currently unreachable. Make sure the FastAPI backend is running on port 8000."}
      </p>
      {onRetry && (
        <button
          onClick={onRetry}
          className="inline-flex items-center space-x-2 px-4 py-2 rounded-lg bg-ruby-600 hover:bg-ruby-500 text-white text-xs font-semibold transition-all shadow-md active:scale-95"
        >
          <RefreshCw className="w-3.5 h-3.5" />
          <span>Retry Connection</span>
        </button>
      )}
    </div>
  );
}
