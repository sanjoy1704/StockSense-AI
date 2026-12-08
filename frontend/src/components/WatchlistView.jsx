import React from 'react';
import { Star, Trash2, ArrowRight, Lock, Plus } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export default function WatchlistView({
  watchlistItems = [],
  onSelectStock,
  onRemoveFromWatchlist,
  onOpenAuth,
}) {
  const { isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return (
      <div className="bg-navy-900 border border-navy-800 rounded-2xl p-8 text-center max-w-md mx-auto my-12 shadow-terminal">
        <div className="w-12 h-12 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400 flex items-center justify-center mx-auto mb-4">
          <Lock className="w-6 h-6" />
        </div>
        <h3 className="text-base font-bold text-white mb-2">Personal Watchlists</h3>
        <p className="text-xs text-slate-300 mb-6 leading-relaxed">
          Create an account or sign in to save your favorite Indian stocks and monitor their performance in real-time.
        </p>
        <button
          onClick={onOpenAuth}
          className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-lg bg-emerald-500 hover:bg-emerald-600 text-navy-950 font-bold text-xs transition-all shadow-glow-emerald"
        >
          <span>Sign In / Register</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-xl font-bold text-white flex items-center gap-2">
            <Star className="w-5 h-5 text-amber-400 fill-amber-400" />
            My Tracked Watchlist
          </h2>
          <p className="text-xs text-slate-400">
            Real-time monitored Indian equities saved to your database account
          </p>
        </div>
        <span className="text-xs font-mono px-2 py-0.5 rounded bg-navy-850 text-slate-300 border border-navy-800">
          {watchlistItems.length} Securities
        </span>
      </div>

      {watchlistItems.length === 0 ? (
        <div className="bg-navy-900 border border-navy-800 rounded-xl p-8 text-center my-6">
          <Star className="w-8 h-8 text-slate-600 mx-auto mb-2" />
          <h4 className="text-sm font-semibold text-white mb-1">Your watchlist is empty</h4>
          <p className="text-xs text-slate-400 max-w-sm mx-auto mb-4">
            Click the star icon next to any stock on the Dashboard or Explore page to add it to your watchlist.
          </p>
        </div>
      ) : (
        <div className="bg-navy-900 border border-navy-800 rounded-xl overflow-hidden shadow-terminal">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-navy-950/70 border-b border-navy-800 text-[11px] font-mono text-slate-400 uppercase tracking-wider">
                <tr>
                  <th className="py-3 px-4 font-semibold">Security</th>
                  <th className="py-3 px-4 font-semibold text-right">Price (₹)</th>
                  <th className="py-3 px-4 font-semibold text-right">Day&apos;s Change</th>
                  <th className="py-3 px-4 font-semibold text-center">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-navy-800/60 font-sans">
                {watchlistItems.map((item) => {
                  const isPositive = (item.change || 0) >= 0;
                  return (
                    <tr
                      key={item.id}
                      onClick={() => onSelectStock(item.symbol)}
                      className="hover:bg-navy-800/40 transition-colors cursor-pointer group"
                    >
                      <td className="py-3 px-4">
                        <div className="flex items-center space-x-2.5">
                          <div className="w-7 h-7 rounded bg-navy-850 border border-navy-700/80 flex items-center justify-center font-mono font-bold text-xs text-emerald-400">
                            {item.symbol.slice(0, 2)}
                          </div>
                          <div>
                            <div className="font-mono font-bold text-slate-100 group-hover:text-emerald-300 transition-colors">
                              {item.symbol}
                            </div>
                            {item.notes && (
                              <div className="text-[11px] text-slate-400">{item.notes}</div>
                            )}
                          </div>
                        </div>
                      </td>

                      <td className="py-3 px-4 text-right font-mono font-bold text-slate-100 financial-tabular">
                        ₹{item.price?.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) || 'N/A'}
                      </td>

                      <td className="py-3 px-4 text-right font-mono financial-tabular">
                        <span
                          className={`inline-flex items-center space-x-1 px-2 py-0.5 rounded text-xs font-semibold ${
                            isPositive
                              ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                              : 'bg-ruby-500/10 text-ruby-400 border border-ruby-500/20'
                          }`}
                        >
                          <span>
                            {isPositive ? '+' : ''}
                            {item.percent_change?.toFixed(2)}%
                          </span>
                        </span>
                      </td>

                      <td className="py-3 px-4 text-center">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            onRemoveFromWatchlist(item.symbol);
                          }}
                          className="p-1.5 rounded-md hover:bg-ruby-500/20 hover:text-ruby-300 text-slate-500 transition-colors"
                          title="Remove from Watchlist"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
