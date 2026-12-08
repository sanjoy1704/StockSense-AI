import React, { useState, useEffect, useCallback } from 'react';
import Header from './components/Header';
import Sidebar from './components/Sidebar';
import IndexCard from './components/IndexCard';
import StockTable from './components/StockTable';
import StockDetailModal from './components/StockDetailModal';
import WatchlistView from './components/WatchlistView';
import NewsSection from './components/NewsSection';
import AIAssistant from './components/AIAssistant';
import TerminalSettings from './components/TerminalSettings';
import AdminDashboard from './components/AdminDashboard';
import AuthModal from './components/AuthModal';
import LoadingState from './components/LoadingState';
import ErrorState from './components/ErrorState';
import stockSenseApi from './services/api';
import { useAuth } from './context/AuthContext';
import { useIndianMarketTime } from './utils/marketTiming';

export default function App() {
  const { isAuthenticated, user } = useAuth();
  const marketInfo = useIndianMarketTime();

  const [activeTab, setActiveTab] = useState('dashboard');
  const [indices, setIndices] = useState([]);
  const [stocks, setStocks] = useState([]);
  const [news, setNews] = useState([]);
  const [watchlistItems, setWatchlistItems] = useState([]);
  const [selectedStock, setSelectedStock] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');
  
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [isConnected, setIsConnected] = useState(false);
  const [healthData, setHealthData] = useState(null);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [isAuthModalOpen, setIsAuthModalOpen] = useState(false);
  const [chatPrompt, setChatPrompt] = useState(null);

  const handleAskAIFromNews = (prompt, symbol = null) => {
    setChatPrompt(prompt);
    setActiveTab('assistant');
  };

  // Fetch watchlist when user authenticates
  const loadWatchlist = useCallback(async () => {
    if (!isAuthenticated) {
      setWatchlistItems([]);
      return;
    }
    try {
      const res = await stockSenseApi.getWatchlist();
      setWatchlistItems(res.items || []);
    } catch (err) {
      console.warn('Failed to load watchlist:', err);
    }
  }, [isAuthenticated]);

  useEffect(() => {
    loadWatchlist();
  }, [loadWatchlist]);

  // Fetch all initial dashboard data
  const loadDashboardData = useCallback(async (showRefreshingSpinner = false) => {
    if (showRefreshingSpinner) {
      setIsRefreshing(true);
    } else {
      setIsLoading(true);
    }
    setError(null);

    try {
      const [healthRes, marketRes, stocksRes, newsRes] = await Promise.all([
        stockSenseApi.checkHealth().catch((err) => ({ status: 'error', error: err })),
        stockSenseApi.getMarketOverview().catch((err) => ({ indices: [] })),
        stockSenseApi.getStocks().catch((err) => ({ stocks: [] })),
        stockSenseApi.getNews().catch((err) => ({ articles: [] }))
      ]);

      if (healthRes.status === 'healthy') {
        setIsConnected(true);
        setHealthData(healthRes);
      } else {
        setIsConnected(false);
      }

      setIndices(marketRes.indices || []);
      setStocks(stocksRes.stocks || []);
      setNews(newsRes.articles || []);
      setLastUpdated(new Date());
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
      setError(err.message || 'Unable to communicate with the FastAPI backend.');
      setIsConnected(false);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadDashboardData();
  }, [loadDashboardData]);

  // Handle stock or index selection
  const handleSelectStock = async (symbol) => {
    try {
      const detail = await stockSenseApi.getStockDetail(symbol);
      setSelectedStock(detail);
    } catch (err) {
      console.error(`Failed to fetch details for ${symbol}:`, err);
      const fallback = stocks.find((s) => s.symbol === symbol) || indices.find((idx) => idx.symbol === symbol);
      if (fallback) {
        setSelectedStock({
          ...fallback,
          price: fallback.price !== undefined ? fallback.price : (fallback.value || 0),
          fifty_two_week_high: fallback.fifty_two_week_high || (fallback.high ? fallback.high * 1.05 : (fallback.value ? fallback.value * 1.1 : 26500)),
          fifty_two_week_low: fallback.fifty_two_week_low || (fallback.low ? fallback.low * 0.95 : (fallback.value ? fallback.value * 0.9 : 22000)),
          pe_ratio: fallback.pe_ratio || 24.5,
          dividend_yield: fallback.dividend_yield || 1.1,
          beta: 1.0,
          sector: fallback.sector || (fallback.symbol?.startsWith('^') ? 'Benchmark Equity Index' : 'Indian Equities'),
          description: fallback.description || `${fallback.name} (${fallback.symbol}) is a primary constituent traded on Indian capital markets.`,
        });
      }
    }
  };

  // Handle Watchlist toggle
  const handleToggleWatchlist = async (symbol) => {
    if (!isAuthenticated) {
      setIsAuthModalOpen(true);
      return;
    }

    const isAlreadySaved = watchlistItems.some((item) => item.symbol === symbol);
    try {
      if (isAlreadySaved) {
        await stockSenseApi.removeFromWatchlist(symbol);
        setWatchlistItems((prev) => prev.filter((item) => item.symbol !== symbol));
      } else {
        const added = await stockSenseApi.addToWatchlist(symbol);
        setWatchlistItems((prev) => [added, ...prev]);
      }
    } catch (err) {
      console.error('Watchlist toggle error:', err);
    }
  };

  // Handle dynamic search
  const handleSearchChange = async (query) => {
    setSearchQuery(query);
    if (!query.trim()) {
      try {
        const res = await stockSenseApi.getStocks();
        setStocks(res.stocks || []);
      } catch (err) {
        console.error('Failed to reset stocks:', err);
      }
      return;
    }

    try {
      const res = await stockSenseApi.searchStocks(query);
      setStocks(res.stocks || []);
    } catch (err) {
      console.error(`Search error for ${query}:`, err);
    }
  };

  const watchlistSymbols = watchlistItems.map((item) => item.symbol);

  return (
    <div className="min-h-screen md:h-screen md:overflow-hidden bg-navy-950 text-slate-100 flex flex-col font-sans selection:bg-emerald-500/30 selection:text-emerald-300">
      {/* Top Header */}
      <Header
        isConnected={isConnected}
        onRefresh={() => loadDashboardData(true)}
        isRefreshing={isRefreshing}
        lastUpdated={lastUpdated}
        onOpenAuth={() => setIsAuthModalOpen(true)}
      />

      {/* Main Viewport */}
      <div className="flex-1 flex flex-col md:flex-row md:overflow-hidden min-h-0">
        {/* Sidebar */}
        <Sidebar
          activeTab={activeTab}
          setActiveTab={setActiveTab}
          watchlistCount={watchlistItems.length}
        />

        {/* Content Area */}
        <main className={`flex-1 min-w-0 min-h-0 ${activeTab === 'assistant' ? 'overflow-hidden flex flex-col p-0 bg-[#212121]' : 'overflow-y-auto p-4 sm:p-6 lg:p-8 space-y-6'}`}>
          {error && !isLoading ? (
            <ErrorState
              title="Backend Connection Error"
              message={error}
              onRetry={() => loadDashboardData(false)}
            />
          ) : isLoading ? (
            <LoadingState type="all" />
          ) : (
            <>
              {/* Tab: Dashboard */}
              {activeTab === 'dashboard' && (
                <div className="space-y-6 animate-fade-in">
                  {/* Real-Time Indian Market Timing & Operational Status Banner */}
                  <div className="p-4 rounded-xl bg-navy-900 border border-navy-800 flex flex-col md:flex-row md:items-center justify-between gap-3 text-xs shadow-terminal">
                    <div className="flex items-center space-x-3.5">
                      <div className={`w-3.5 h-3.5 rounded-full ${marketInfo.isLive ? 'bg-emerald-400 animate-ping' : 'bg-amber-400'} shrink-0`} />
                      <div>
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="font-bold text-white font-sans text-sm tracking-tight">{marketInfo.label}</span>
                          <span className={`px-2 py-0.5 rounded-md font-mono text-[10px] font-bold border ${marketInfo.badgeColor}`}>
                            {marketInfo.status}
                          </span>
                          <span className="text-[11px] font-mono text-emerald-400 hidden sm:inline">
                            &bull; {marketInfo.hoursNote}
                          </span>
                        </div>
                        <p className="text-slate-400 text-xs mt-0.5 font-sans">
                          {marketInfo.subtext} &bull; <span className="text-slate-300">Click any index card below to inspect interactive TradingView candlestick charts.</span>
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-2.5 font-mono text-xs self-start md:self-auto shrink-0">
                      <div className="px-3 py-1.5 rounded-lg bg-navy-850 border border-navy-800 text-slate-200 shadow-sm">
                        <span className="text-slate-500 mr-1">IST:</span>
                        <span className="text-emerald-300 font-bold">{marketInfo.timeString}</span>
                      </div>
                      <div className="hidden lg:block text-slate-400 px-2 py-1 bg-navy-850/60 rounded-lg border border-navy-800">
                        {marketInfo.dateString}
                      </div>
                    </div>
                  </div>

                  {/* Top Market Indices */}
                  <div>
                    <div className="flex items-center justify-between mb-3">
                      <div className="flex items-center space-x-2">
                        <h2 className="text-sm font-bold font-mono tracking-wider text-slate-400 uppercase">
                          Major Indian Indices
                        </h2>
                        <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-navy-850 text-emerald-400 border border-navy-800">
                          NSE &amp; BSE
                        </span>
                      </div>
                      <span className="text-xs text-slate-500 font-mono">Live Quotes &bull; Click to open chart</span>
                    </div>

                    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                      {indices.map((idx) => (
                        <IndexCard
                          key={idx.symbol}
                          index={idx}
                          onSelect={handleSelectStock}
                        />
                      ))}
                    </div>
                  </div>

                  {/* Equities Table */}
                  <div>
                    <StockTable
                      stocks={stocks}
                      onSelectStock={handleSelectStock}
                      searchQuery={searchQuery}
                      onSearchChange={handleSearchChange}
                      watchlistSymbols={watchlistSymbols}
                      onToggleWatchlist={handleToggleWatchlist}
                    />
                  </div>

                  {/* News Section */}
                  <div>
                    <NewsSection
                      articles={news}
                      onSelectSymbol={(sym) => handleSelectStock(sym)}
                      onRefreshNews={() => loadDashboardData(true)}
                      onAskAI={handleAskAIFromNews}
                    />
                  </div>
                </div>
              )}

              {/* Tab: Explore Stocks */}
              {activeTab === 'explore' && (
                <div className="space-y-6 animate-fade-in">
                  <div>
                    <h2 className="text-xl font-bold text-white mb-1">Explore Indian Equities</h2>
                    <p className="text-xs text-slate-400">
                      Search, filter, and inspect fundamental metrics for top NSE &amp; BSE listed companies.
                    </p>
                  </div>
                  <StockTable
                    stocks={stocks}
                    onSelectStock={handleSelectStock}
                    searchQuery={searchQuery}
                    onSearchChange={handleSearchChange}
                    watchlistSymbols={watchlistSymbols}
                    onToggleWatchlist={handleToggleWatchlist}
                  />
                </div>
              )}

              {/* Tab: Watchlist */}
              {activeTab === 'watchlist' && (
                <div className="space-y-6 animate-fade-in">
                  <WatchlistView
                    watchlistItems={watchlistItems}
                    onSelectStock={handleSelectStock}
                    onRemoveFromWatchlist={handleToggleWatchlist}
                    onOpenAuth={() => setIsAuthModalOpen(true)}
                  />
                </div>
              )}

              {/* Tab: Market News */}
              {activeTab === 'news' && (
                <div className="space-y-6 animate-fade-in">
                  <div>
                    <h2 className="text-xl font-bold text-white mb-1">Financial News &amp; Market Intelligence</h2>
                    <p className="text-xs text-slate-400">
                      Market news disclosures analyzed with FinBERT financial sentiment, 15 corporate event categories, and SHA-256 provenance.
                    </p>
                  </div>
                  <NewsSection
                    articles={news}
                    onSelectSymbol={(sym) => handleSelectStock(sym)}
                    onRefreshNews={() => loadDashboardData(true)}
                    onAskAI={handleAskAIFromNews}
                  />
                </div>
              )}

              {/* Tab: AI Assistant (Persistently Mounted) */}
              <div className={activeTab === 'assistant' ? 'flex-1 min-w-0 max-w-full flex flex-col h-full w-full overflow-hidden animate-fade-in' : 'hidden'}>
                <AIAssistant
                  initialPrompt={chatPrompt}
                  onClearInitialPrompt={() => setChatPrompt(null)}
                  onSelectSymbol={(sym) => handleSelectStock(sym)}
                />
              </div>

              {/* Tab: Admin Dashboard */}
              {activeTab === 'admin' && (
                <div className="animate-fade-in">
                  <AdminDashboard onOpenAuth={() => setIsAuthModalOpen(true)} />
                </div>
              )}

              {/* Tab: Settings */}
              {activeTab === 'settings' && (
                <div className="animate-fade-in">
                  <TerminalSettings healthData={healthData} />
                </div>
              )}
            </>
          )}
        </main>
      </div>

      {/* Stock Details Modal with TradingView Chart */}
      {selectedStock && (
        <StockDetailModal
          stock={selectedStock}
          onClose={() => setSelectedStock(null)}
          isSaved={watchlistSymbols.includes(selectedStock.symbol)}
          onToggleWatchlist={handleToggleWatchlist}
        />
      )}

      {/* Sign In / Register Modal */}
      <AuthModal
        isOpen={isAuthModalOpen}
        onClose={() => setIsAuthModalOpen(false)}
      />
    </div>
  );
}
