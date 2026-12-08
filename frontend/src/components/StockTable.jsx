import React, { useState } from 'react';
import { Search, TrendingUp, TrendingDown, ArrowRight, X, Star } from 'lucide-react';
import EmptyState from './EmptyState';

function MiniSparkline({ data = [], isPositive }) {
  if (!data || data.length < 2) return null;
  const min = Math.min(...data);
  const max = Math.max(...data);
  const range = max - min || 1;
  const height = 24;
  const width = 64;

  const points = data
    .map((val, idx) => {
      const x = (idx / (data.length - 1)) * width;
      const y = height - ((val - min) / range) * (height - 4) - 2;
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(' ');

  return (
    <svg width={width} height={height} className="overflow-visible">
      <polyline
        fill="none"
        stroke={isPositive ? '#10b981' : '#ef4444'}
        strokeWidth="1.75"
        strokeLinecap="round"
        strokeLinejoin="round"
        points={points}
      />
    </svg>
  );
}

export default function StockTable({
  stocks = [],
  onSelectStock,
  searchQuery,
  onSearchChange,
  watchlistSymbols = [],
  onToggleWatchlist,
}) {
  const [selectedSector, setSelectedSector] = useState('ALL');

  const sectors = [
    'ALL',
    'Information Technology',
    'Banking & Financial Services',
    'Energy & Conglomerate',
    'Public Sector Banking',
    'FMCG & Diversified',
    'Engineering & Construction',
    'Automotive',
    'Telecommunications',
  ];

  const filteredStocks = stocks.filter((stock) => {
    const matchesSearch =
      !searchQuery ||
      stock.symbol.toLowerCase().includes(searchQuery.toLowerCase()) ||
      stock.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      stock.sector.toLowerCase().includes(searchQuery.toLowerCase());

    const matchesSector =
      selectedSector === 'ALL' ||
      stock.sector.toLowerCase().includes(selectedSector.toLowerCase());

    return matchesSearch && matchesSector;
  });

  return (
    <div className="bg-navy-900 border border-navy-800 rounded-xl overflow-hidden shadow-terminal">
      {/* Table Control Header */}
      <div className="p-4 border-b border-navy-800 flex flex-col md:flex-row md:items-center justify-between gap-3 bg-navy-900/60">
        <div>
          <h2 className="text-base font-bold text-white flex items-center gap-2">
            Indian Equities Universe
            <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-navy-850 text-slate-400 border border-navy-700">
              {filteredStocks.length} tracked
            </span>
          </h2>
          <p className="text-xs text-slate-400">
            Real-time &amp; delayed quotes for premier NSE &amp; BSE securities
          </p>
        </div>

        {/* Search Bar */}
        <div className="relative w-full md:w-72">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search symbol, company, or sector..."
            className="w-full pl-9 pr-8 py-1.5 rounded-lg bg-navy-950 border border-navy-800 focus:border-emerald-500/50 focus:ring-1 focus:ring-emerald-500/30 text-xs text-slate-100 placeholder-slate-500 font-sans outline-none transition-all"
          />
          {searchQuery && (
            <button
              onClick={() => onSearchChange('')}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-white"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      {/* Sector Quick Filter Chips */}
      <div className="px-4 py-2.5 border-b border-navy-800 bg-navy-950/40 flex items-center gap-1.5 overflow-x-auto no-scrollbar text-xs">
        <span className="text-[11px] font-mono text-slate-500 uppercase shrink-0 mr-1">Sector:</span>
        {sectors.slice(0, 6).map((sec) => (
          <button
            key={sec}
            onClick={() => setSelectedSector(sec)}
            className={`px-2.5 py-1 rounded-md text-[11px] font-medium whitespace-nowrap transition-colors ${
              selectedSector === sec
                ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                : 'text-slate-400 hover:text-white bg-navy-850 hover:bg-navy-800 border border-navy-800'
            }`}
          >
            {sec === 'ALL' ? 'All Sectors' : sec.split('&')[0].trim()}
          </button>
        ))}
      </div>

      {/* Table Content */}
      {filteredStocks.length === 0 ? (
        <EmptyState
          query={searchQuery}
          onClear={() => {
            onSearchChange('');
            setSelectedSector('ALL');
          }}
        />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-navy-950/70 border-b border-navy-800 text-[11px] font-mono text-slate-400 uppercase tracking-wider">
              <tr>
                <th className="py-3 px-3 w-8"></th>
                <th className="py-3 px-4 font-semibold">Security</th>
                <th className="py-3 px-4 font-semibold hidden md:table-cell">Sector</th>
                <th className="py-3 px-4 font-semibold text-right">Price (₹)</th>
                <th className="py-3 px-4 font-semibold text-right">Day&apos;s Change</th>
                <th className="py-3 px-4 font-semibold text-right hidden sm:table-cell">Trend</th>
                <th className="py-3 px-4 font-semibold text-right hidden lg:table-cell">Volume</th>
                <th className="py-3 px-4 font-semibold text-right hidden xl:table-cell">Market Cap</th>
                <th className="py-3 px-4 font-semibold text-center">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-navy-800/60 font-sans">
              {filteredStocks.map((stock) => {
                const isPositive = stock.change >= 0;
                const isSaved = watchlistSymbols.includes(stock.symbol);

                return (
                  <tr
                    key={stock.symbol}
                    onClick={() => onSelectStock(stock.symbol)}
                    className="hover:bg-navy-800/40 transition-colors cursor-pointer group"
                  >
                    {/* Watchlist Toggle */}
                    <td className="py-3 px-3 text-center">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onToggleWatchlist && onToggleWatchlist(stock.symbol);
                        }}
                        className="text-slate-500 hover:text-amber-400 transition-colors"
                        title={isSaved ? 'Remove from Watchlist' : 'Add to Watchlist'}
                      >
                        <Star
                          className={`w-3.5 h-3.5 ${
                            isSaved ? 'text-amber-400 fill-amber-400' : ''
                          }`}
                        />
                      </button>
                    </td>

                    {/* Security: Symbol & Name */}
                    <td className="py-3 px-4">
                      <div className="flex items-center space-x-2.5">
                        <div className="w-7 h-7 rounded bg-navy-850 border border-navy-700/80 flex items-center justify-center font-mono font-bold text-xs text-emerald-400 shrink-0">
                          {stock.symbol.slice(0, 2)}
                        </div>
                        <div>
                          <div className="font-mono font-bold text-slate-100 group-hover:text-emerald-300 transition-colors flex items-center gap-1.5">
                            {stock.symbol}
                            <span className="text-[10px] font-normal text-slate-400 px-1 py-0.2 rounded bg-navy-800 border border-navy-700">
                              {stock.exchange}
                            </span>
                          </div>
                          <div className="text-[11px] text-slate-400 truncate max-w-[140px] sm:max-w-[200px]">
                            {stock.name}
                          </div>
                        </div>
                      </div>
                    </td>

                    {/* Sector */}
                    <td className="py-3 px-4 hidden md:table-cell text-slate-400">
                      <span className="px-2 py-0.5 rounded bg-navy-850 border border-navy-800 text-[11px]">
                        {stock.sector}
                      </span>
                    </td>

                    {/* Price */}
                    <td className="py-3 px-4 text-right font-mono font-bold text-slate-100 financial-tabular">
                      ₹{stock.price.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                    </td>

                    {/* Change & Percent */}
                    <td className="py-3 px-4 text-right font-mono financial-tabular">
                      <span
                        className={`inline-flex items-center space-x-1 px-2 py-0.5 rounded text-xs font-semibold ${
                          isPositive
                            ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                            : 'bg-ruby-500/10 text-ruby-400 border border-ruby-500/20'
                        }`}
                      >
                        {isPositive ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                        <span>
                          {isPositive ? '+' : ''}
                          {stock.percent_change.toFixed(2)}%
                        </span>
                      </span>
                      <div className="text-[10px] text-slate-400 mt-0.5">
                        {isPositive ? '+' : ''}
                        {stock.change.toFixed(2)} pts
                      </div>
                    </td>

                    {/* Trend */}
                    <td className="py-3 px-4 text-right hidden sm:table-cell">
                      <div className="flex justify-end">
                        <MiniSparkline data={stock.sparkline} isPositive={isPositive} />
                      </div>
                    </td>

                    {/* Volume */}
                    <td className="py-3 px-4 text-right hidden lg:table-cell font-mono text-slate-300 financial-tabular">
                      {stock.volume}
                    </td>

                    {/* Market Cap */}
                    <td className="py-3 px-4 text-right hidden xl:table-cell font-mono text-slate-300 financial-tabular">
                      {stock.market_cap}
                    </td>

                    {/* Action */}
                    <td className="py-3 px-4 text-center">
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          onSelectStock(stock.symbol);
                        }}
                        className="p-1.5 rounded-md hover:bg-emerald-500/20 hover:text-emerald-300 text-slate-400 transition-colors"
                        title="View detailed stock intelligence"
                      >
                        <ArrowRight className="w-4 h-4" />
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
