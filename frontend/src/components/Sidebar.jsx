import React from 'react';
import { 
  LayoutDashboard, 
  TrendingUp, 
  Star,
  Newspaper, 
  Bot, 
  SlidersHorizontal,
  ChevronRight,
  ShieldCheck,
  Shield
} from 'lucide-react';

export default function Sidebar({ activeTab, setActiveTab, watchlistCount = 0 }) {
  const navItems = [
    { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { id: 'explore', label: 'Explore Stocks', icon: TrendingUp },
    { id: 'watchlist', label: 'Watchlist', icon: Star, badge: watchlistCount > 0 ? String(watchlistCount) : null },
    { id: 'news', label: 'Market News', icon: Newspaper },
    { id: 'assistant', label: 'AI Assistant', icon: Bot, badge: 'Phase 8' },
    { id: 'admin', label: 'Admin Dashboard', icon: Shield, badge: 'Admin' },
    { id: 'settings', label: 'Terminal Settings', icon: SlidersHorizontal },
  ];

  return (
    <aside className="w-full md:w-60 lg:w-64 bg-navy-900 border-b md:border-b-0 md:border-r border-navy-800 flex flex-col justify-between shrink-0 md:h-full md:overflow-y-auto">
      <div className="p-4 space-y-6">
        {/* Navigation Section */}
        <div>
          <div className="px-3 mb-2 text-[11px] font-mono tracking-wider text-slate-400 uppercase font-semibold">
            Navigation
          </div>
          <nav className="space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => setActiveTab(item.id)}
                  className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 shadow-glow-emerald font-semibold'
                      : 'text-slate-300 hover:text-white hover:bg-navy-800/60 border border-transparent'
                  }`}
                >
                  <div className="flex items-center space-x-3">
                    <Icon className={`w-4 h-4 ${isActive ? 'text-emerald-400' : 'text-slate-400'}`} />
                    <span>{item.label}</span>
                  </div>
                  {item.badge ? (
                    <span className={`text-[10px] font-mono px-1.5 py-0.5 rounded border ${
                      item.id === 'watchlist'
                        ? 'bg-amber-500/20 text-amber-300 border-amber-500/30 font-bold'
                        : 'bg-navy-800 text-slate-400 border-navy-700'
                    }`}>
                      {item.badge}
                    </span>
                  ) : isActive ? (
                    <ChevronRight className="w-3.5 h-3.5 text-emerald-400" />
                  ) : null}
                </button>
              );
            })}
          </nav>
        </div>
      </div>

      {/* Footer Info */}
      <div className="p-4 border-t border-navy-800 bg-navy-950/40">
        <div className="flex items-center justify-between text-xs text-slate-400">
          <div className="flex items-center space-x-1.5">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
            <span>Phase 3 Active</span>
          </div>
          <span className="font-mono text-[11px]">v0.3.0</span>
        </div>
      </div>
    </aside>
  );
}
