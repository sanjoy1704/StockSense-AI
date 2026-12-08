import React from 'react';
import { Activity, RefreshCw, AlertCircle, Wifi, WifiOff, User, LogOut, Clock, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useIndianMarketTime } from '../utils/marketTiming';

export default function Header({ isConnected, onRefresh, isRefreshing, lastUpdated, onOpenAuth }) {
  const { user, isAuthenticated, logout } = useAuth();
  const marketInfo = useIndianMarketTime();

  return (
    <header className="border-b border-navy-800 bg-navy-900/80 backdrop-blur-md sticky top-0 z-30 shrink-0 px-4 sm:px-6 py-3">
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
        {/* Left: Branding & Tagline */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center justify-center w-9 h-9 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 font-bold text-lg shadow-glow-emerald">
            ⚡
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="text-lg font-bold tracking-tight text-white flex items-center gap-1.5">
                StockSense <span className="text-emerald-400 font-extrabold">AI</span>
              </h1>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-300 font-semibold uppercase tracking-wider">
                Phase 8 Production Ready
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Indian Stock Market Intelligence &bull; NSE / BSE Terminal
            </p>
          </div>
        </div>

        {/* Right: User Auth, Market Clock, Market Status & Connectivity */}
        <div className="flex flex-wrap items-center gap-2 sm:gap-3 w-full sm:w-auto justify-between sm:justify-end">
          {/* Real-Time Indian Market Status Pill */}
          <div
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded-lg border text-xs font-mono font-medium transition-colors ${marketInfo.badgeColor}`}
            title={`${marketInfo.subtext} • ${marketInfo.hoursNote}`}
          >
            <span
              className={`w-2 h-2 rounded-full ${
                marketInfo.isLive ? 'bg-emerald-400 animate-ping' : 'bg-amber-400'
              }`}
            />
            <span className="font-bold">{marketInfo.label}</span>
          </div>

          {/* Live Indian Standard Time (IST) Clock */}
          <div
            className="flex items-center space-x-1.5 px-2.5 py-1 rounded-lg bg-navy-850 border border-navy-800 text-slate-200 text-xs font-mono"
            title={`${marketInfo.dateString} • ${marketInfo.hoursNote}`}
          >
            <Clock className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
            <span className="font-semibold">{marketInfo.timeString}</span>
          </div>

          {/* User Profile / Auth Button */}
          {isAuthenticated ? (
            <div className="flex items-center space-x-2 bg-navy-850 border border-navy-800 rounded-lg px-2.5 py-1 text-xs">
              <div className="w-5 h-5 rounded-full bg-emerald-500/20 text-emerald-300 flex items-center justify-center font-bold text-[10px]">
                {user.username.slice(0, 1).toUpperCase()}
              </div>
              <span className="font-mono text-slate-200">{user.username}</span>
              <button
                onClick={logout}
                className="text-slate-400 hover:text-ruby-400 transition-colors ml-1"
                title="Sign Out"
              >
                <LogOut className="w-3.5 h-3.5" />
              </button>
            </div>
          ) : (
            <button
              onClick={onOpenAuth}
              className="flex items-center space-x-1.5 px-3 py-1 rounded-md bg-emerald-500 hover:bg-emerald-600 active:scale-95 text-navy-950 text-xs font-bold transition-all shadow-glow-emerald"
            >
              <User className="w-3.5 h-3.5" />
              <span>Sign In</span>
            </button>
          )}

          {/* Backend Connectivity Status */}
          <div
            className={`flex items-center space-x-1.5 px-2.5 py-1 rounded border text-xs font-mono transition-colors ${
              isConnected
                ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-300'
                : 'bg-ruby-500/10 border-ruby-500/20 text-ruby-300'
            }`}
          >
            {isConnected ? (
              <>
                <Wifi className="w-3.5 h-3.5 text-emerald-400 animate-pulse" />
                <span className="hidden sm:inline">API: ONLINE</span>
              </>
            ) : (
              <>
                <WifiOff className="w-3.5 h-3.5 text-ruby-400" />
                <span className="hidden sm:inline">API: OFFLINE</span>
              </>
            )}
          </div>

          {/* Refresh Button */}
          <button
            onClick={onRefresh}
            disabled={isRefreshing}
            className="flex items-center space-x-1.5 px-3 py-1 rounded-md bg-navy-800 hover:bg-navy-700 active:scale-95 border border-navy-700 text-slate-200 text-xs font-medium transition-all disabled:opacity-50"
            title="Refresh market and stock data"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-emerald-400' : ''}`} />
            <span className="hidden sm:inline">Refresh</span>
          </button>
        </div>
      </div>
    </header>
  );
}
