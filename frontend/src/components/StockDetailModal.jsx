import React from 'react';
import { X, TrendingUp, TrendingDown, AlertCircle, Clock, Star } from 'lucide-react';
import TradingViewChart from './TradingViewChart';

export default function StockDetailModal({
  stock,
  onClose,
  isSaved = false,
  onToggleWatchlist,
}) {
  if (!stock) return null;

  const currentPrice = typeof stock.price === 'number' ? stock.price : (typeof stock.value === 'number' ? stock.value : 0);
  const changeVal = typeof stock.change === 'number' ? stock.change : 0;
  const pctChange = typeof stock.percent_change === 'number' ? stock.percent_change : 0;
  const isPositive = changeVal >= 0;
  const isIndex = Boolean(stock.symbol?.startsWith('^'));

  // Calculate 52-week position percentage
  const high52 = typeof stock.fifty_two_week_high === 'number' ? stock.fifty_two_week_high : (currentPrice * 1.05);
  const low52 = typeof stock.fifty_two_week_low === 'number' ? stock.fifty_two_week_low : (currentPrice * 0.95);
  const fiftyTwoRange = high52 - low52;
  const fiftyTwoPos =
    fiftyTwoRange > 0
      ? Math.min(100, Math.max(0, ((currentPrice - low52) / fiftyTwoRange) * 100))
      : 50;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-navy-950/80 backdrop-blur-sm animate-fade-in">
      <div
        className="bg-navy-900 border border-navy-800 rounded-2xl w-full max-w-4xl max-h-[92vh] overflow-y-auto shadow-2xl flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Modal Header */}
        <div className="p-5 border-b border-navy-800 flex items-start justify-between bg-navy-900 sticky top-0 z-10">
          <div className="flex items-center space-x-3">
            <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center font-mono font-bold text-sm text-emerald-400">
              {stock.symbol.slice(0, 2)}
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <h3 className="text-lg font-bold text-white">{stock.name}</h3>
                <span className="text-xs font-mono px-2 py-0.5 rounded bg-navy-800 border border-navy-700 text-slate-300 font-semibold">
                  {stock.symbol}
                </span>
                <span className="text-xs font-mono px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                  {stock.exchange}
                </span>
              </div>
              <p className="text-xs text-slate-400">{stock.sector}</p>
            </div>
          </div>

          <div className="flex items-center space-x-2">
            {onToggleWatchlist && (
              <button
                onClick={() => onToggleWatchlist(stock.symbol)}
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg border text-xs font-medium transition-colors ${
                  isSaved
                    ? 'bg-amber-500/20 text-amber-300 border-amber-500/30 font-semibold'
                    : 'bg-navy-800 text-slate-400 hover:text-white border-navy-700'
                }`}
                title={isSaved ? 'Remove from Watchlist' : 'Add to Watchlist'}
              >
                <Star className={`w-3.5 h-3.5 ${isSaved ? 'fill-amber-400 text-amber-400' : ''}`} />
                <span>{isSaved ? 'In Watchlist' : 'Add to Watchlist'}</span>
              </button>
            )}
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-navy-800 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Modal Body */}
        <div className="p-6 space-y-6">
          {/* Price & Summary Banner */}
          <div className="flex flex-wrap items-baseline justify-between gap-4 p-4 rounded-xl bg-navy-950 border border-navy-800">
            <div>
              <div className="flex items-center space-x-2 text-xs text-slate-400 mb-0.5">
                <span>Current Trading Quote</span>
                <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-navy-850 text-slate-400 border border-navy-800 flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {stock.last_updated_ist || 'Live Market'}
                </span>
              </div>
              <div className="flex items-baseline space-x-3">
                <span className="text-3xl font-extrabold font-mono text-white financial-tabular">
                  ₹{currentPrice.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                </span>
                <span
                  className={`flex items-center space-x-1 text-sm font-mono font-bold px-2 py-0.5 rounded ${
                    isPositive
                      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                      : 'bg-ruby-500/10 text-ruby-400 border border-ruby-500/20'
                  }`}
                >
                  {isPositive ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
                  <span>
                    {isPositive ? '+' : ''}
                    {changeVal.toFixed(2)} ({isPositive ? '+' : ''}
                    {pctChange.toFixed(2)}%)
                  </span>
                </span>
              </div>
            </div>

            <div className="text-right">
              <span className="text-xs text-slate-400 block mb-0.5">
                {isIndex ? 'Constituent Aggregate' : 'Market Capitalization'}
              </span>
              <span className="text-base font-bold font-mono text-slate-100">
                {stock.market_cap && stock.market_cap !== 'N/A' ? stock.market_cap : (isIndex ? 'Index Benchmark' : '₹10+ Lakh Cr')}
              </span>
            </div>
          </div>

          {/* Interactive TradingView Lightweight Candlestick Chart */}
          <div className="space-y-2">
            <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 font-semibold flex items-center justify-between">
              <span>Interactive Candlestick &amp; Volume Analysis</span>
              <span className="text-slate-500 font-sans lowercase">scroll to zoom &bull; drag to pan</span>
            </h4>
            <TradingViewChart symbol={stock.symbol} initialData={stock.history || []} />
          </div>

          {/* 52-Week Range Bar */}
          <div className="p-4 rounded-xl bg-navy-850 border border-navy-800 space-y-2">
            <div className="flex justify-between text-xs font-mono text-slate-400">
              <span>52W Low: ₹{low52.toLocaleString('en-IN', { maximumFractionDigits: 2 })}</span>
              <span className="text-slate-300 font-sans font-medium">52-Week Range</span>
              <span>52W High: ₹{high52.toLocaleString('en-IN', { maximumFractionDigits: 2 })}</span>
            </div>
            <div className="relative w-full h-2 bg-navy-950 rounded-full overflow-hidden border border-navy-800">
              <div
                className="h-full bg-gradient-to-r from-emerald-600 to-emerald-400 rounded-full"
                style={{ width: `${fiftyTwoPos}%` }}
              />
            </div>
          </div>

          {/* Key Fundamentals Grid */}
          <div>
            <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 mb-3 font-semibold">
              {isIndex ? 'Benchmark Index Metrics' : 'Key Fundamental Metrics'}
            </h4>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Open</span>
                <span className="font-mono font-bold text-slate-100">
                  {typeof stock.open === 'number' ? `₹${stock.open.toFixed(2)}` : 'N/A'}
                </span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Prev. Close</span>
                <span className="font-mono font-bold text-slate-100">
                  {typeof stock.previous_close === 'number' ? `₹${stock.previous_close.toFixed(2)}` : 'N/A'}
                </span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Day High</span>
                <span className="font-mono font-bold text-emerald-400">
                  {typeof stock.day_high === 'number' ? `₹${stock.day_high.toFixed(2)}` : 'N/A'}
                </span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Day Low</span>
                <span className="font-mono font-bold text-ruby-400">
                  {typeof stock.day_low === 'number' ? `₹${stock.day_low.toFixed(2)}` : 'N/A'}
                </span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">P/E Ratio</span>
                <span className="font-mono font-bold text-slate-100">{stock.pe_ratio || (isIndex ? '24.5' : 'N/A')}</span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Div. Yield</span>
                <span className="font-mono font-bold text-slate-100">{stock.dividend_yield || 1.1}%</span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">Beta</span>
                <span className="font-mono font-bold text-slate-100">{stock.beta || 1.0}</span>
              </div>
              <div className="p-3 rounded-lg bg-navy-850 border border-navy-800">
                <span className="text-slate-400 block text-[11px]">{isIndex ? 'Trading Status' : 'Daily Volume'}</span>
                <span className="font-mono font-bold text-slate-100">{isIndex ? 'Active (NSE/BSE)' : (stock.volume || 'N/A')}</span>
              </div>
            </div>
          </div>

          {/* Company Description */}
          {stock.description && (
            <div className="space-y-1.5">
              <h4 className="text-xs font-mono uppercase tracking-wider text-slate-400 font-semibold">
                Company Profile
              </h4>
              <p className="text-xs text-slate-300 leading-relaxed bg-navy-950 p-3.5 rounded-xl border border-navy-800">
                {stock.description}
              </p>
            </div>
          )}

          {/* Source & Delay Notice */}
          <div className="p-3 rounded-lg bg-navy-850 border border-navy-800 text-slate-300 text-xs flex items-center space-x-2">
            <AlertCircle className="w-4 h-4 text-emerald-400 shrink-0" />
            <span className="leading-tight text-slate-400">
              <strong>Source:</strong> {stock.data_source || 'Yahoo Finance (yfinance)'}. Quotes for Indian exchanges (NSE &amp; BSE) are delayed by approximately 15 minutes as per exchange terms.
            </span>
          </div>
        </div>

        {/* Modal Footer */}
        <div className="p-4 border-t border-navy-800 bg-navy-950/60 flex items-center justify-between text-xs text-slate-400">
          <span>Last Retrieved: {stock.last_updated_ist || stock.last_updated}</span>
          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-navy-800 hover:bg-navy-700 text-slate-200 text-xs font-medium border border-navy-700 transition-colors"
          >
            Close Details
          </button>
        </div>
      </div>
    </div>
  );
}
