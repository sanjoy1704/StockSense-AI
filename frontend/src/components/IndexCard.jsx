import React from 'react';
import { TrendingUp, TrendingDown, BarChart2, ArrowUpRight } from 'lucide-react';

export default function IndexCard({ index, onSelect }) {
  const isPositive = index.change >= 0;

  // Calculate intraday position percentage for range bar
  const range = index.high - index.low;
  const currentPos = range > 0 ? Math.min(100, Math.max(0, ((index.value - index.low) / range) * 100)) : 50;

  return (
    <div
      onClick={() => onSelect && onSelect(index.symbol)}
      className="bg-navy-900 border border-navy-800 hover:border-emerald-500/50 hover:bg-navy-850/60 rounded-xl p-4 transition-all duration-200 hover:shadow-terminal group cursor-pointer active:scale-[0.99] select-none flex flex-col justify-between"
      title={`Click to open interactive TradingView candlestick chart for ${index.name}`}
    >
      <div>
        {/* Top row: Name & Symbol */}
        <div className="flex items-start justify-between">
          <div>
            <div className="flex items-center gap-1.5">
              <span className="text-xs font-mono font-medium text-slate-400 block tracking-tight">
                {index.symbol}
              </span>
              <span className="text-[10px] font-mono px-1 py-0.2 rounded bg-navy-800 text-slate-400 border border-navy-700">
                {index.exchange || 'IND'}
              </span>
            </div>
            <h3 className="text-base font-bold text-white group-hover:text-emerald-300 transition-colors mt-0.5">
              {index.name}
            </h3>
          </div>
          <span
            className={`flex items-center space-x-1 px-2 py-0.5 rounded-full text-xs font-mono font-semibold ${
              isPositive
                ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                : 'bg-ruby-500/10 text-ruby-400 border border-ruby-500/20'
            }`}
          >
            {isPositive ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
            <span>
              {isPositive ? '+' : ''}
              {index.percent_change.toFixed(2)}%
            </span>
          </span>
        </div>

        {/* Middle row: Big Price Value & Points Change */}
        <div className="mt-3 flex items-baseline space-x-2">
          <span className="text-2xl font-bold font-mono text-white tracking-tight financial-tabular">
            {index.value.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </span>
          <span
            className={`text-xs font-mono font-semibold financial-tabular ${
              isPositive ? 'text-emerald-400' : 'text-ruby-400'
            }`}
          >
            {isPositive ? '+' : ''}
            {index.change.toFixed(2)}
          </span>
        </div>

        {/* Intraday Range Indicator */}
        <div className="mt-3 pt-3 border-t border-navy-800/80">
          <div className="flex justify-between text-[11px] font-mono text-slate-400 mb-1">
            <span>L: {index.low.toLocaleString('en-IN')}</span>
            <span className="text-slate-500 font-sans text-[10px]">Day Range</span>
            <span>H: {index.high.toLocaleString('en-IN')}</span>
          </div>
          <div className="w-full h-1.5 bg-navy-800 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-500 ${
                isPositive ? 'bg-emerald-500' : 'bg-ruby-500'
              }`}
              style={{ width: `${currentPos}%` }}
            />
          </div>
        </div>
      </div>

      {/* Interactive Bottom Hint */}
      <div className="mt-3 pt-2 border-t border-navy-800/50 flex items-center justify-between text-[11px] font-mono text-slate-500 group-hover:text-emerald-400 transition-colors">
        <span className="flex items-center gap-1">
          <BarChart2 className="w-3.5 h-3.5" />
          <span>Interactive Chart</span>
        </span>
        <span className="flex items-center gap-0.5 text-xs font-sans font-semibold group-hover:translate-x-0.5 transition-transform">
          <span>Open</span>
          <ArrowUpRight className="w-3.5 h-3.5" />
        </span>
      </div>
    </div>
  );
}
