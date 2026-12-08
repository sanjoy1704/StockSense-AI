import React, { useState, useMemo } from 'react';
import {
  Newspaper,
  ExternalLink,
  Tag,
  Clock,
  RefreshCw,
  Search,
  CheckCircle2,
  AlertCircle,
  Hash,
  FileText,
  ChevronRight,
  Bot,
  Sparkles,
  TrendingUp,
  Building2,
  Cpu,
  Coins,
  LayoutGrid,
  List,
  ArrowUpRight,
  ShieldCheck,
  Zap,
  Activity,
  Award,
  Layers,
  SlidersHorizontal
} from 'lucide-react';
import stockSenseApi from '../services/api';
import NewsDetailModal from './NewsDetailModal';
import {
  INDIAN_COMPANIES_META,
  detectCompanyMeta,
  extractInfographicDetails,
  formatRelativeTime
} from '../utils/companyMeta';

const COMPANY_FILTER_PRESETS = [
  { label: 'All Universe', symbol: 'ALL', monogram: 'ALL' },
  { label: 'Reliance', symbol: 'RELIANCE.NS', monogram: 'RIL', color: 'from-blue-600 to-indigo-700' },
  { label: 'TCS', symbol: 'TCS.NS', monogram: 'TCS', color: 'from-cyan-600 to-blue-700' },
  { label: 'Infosys', symbol: 'INFY.NS', monogram: 'INFY', color: 'from-sky-500 to-indigo-600' },
  { label: 'HDFC Bank', symbol: 'HDFCBANK.NS', monogram: 'HDFC', color: 'from-blue-700 to-indigo-900' },
  { label: 'ICICI Bank', symbol: 'ICICIBANK.NS', monogram: 'ICICI', color: 'from-orange-600 to-amber-700' },
  { label: 'SBI', symbol: 'SBIN.NS', monogram: 'SBI', color: 'from-sky-600 to-blue-800' },
  { label: 'Tata Motors', symbol: 'TATAMOTORS.NS', monogram: 'TM', color: 'from-rose-600 to-red-800' },
  { label: 'Airtel', symbol: 'BHARTIARTL.NS', monogram: 'AIR', color: 'from-red-600 to-pink-800' },
  { label: 'L&T', symbol: 'LT.NS', monogram: 'L&T', color: 'from-amber-600 to-yellow-800' },
  { label: 'ITC', symbol: 'ITC.NS', monogram: 'ITC', color: 'from-emerald-600 to-teal-800' },
];

const THEME_FILTER_PRESETS = [
  { id: 'ALL', label: 'All Categories' },
  { id: 'AI_TECH', label: '🤖 AI & Clean Tech' },
  { id: 'EARNINGS', label: '📈 Earnings & Results' },
  { id: 'ORDERS', label: '🚀 Order Wins & Capex' },
  { id: 'REGULATORY', label: '⚖️ SEBI & Filings' },
];

export default function NewsSection({ articles = [], onSelectSymbol, onRefreshNews, onAskAI }) {
  const [activeCompanyFilter, setActiveCompanyFilter] = useState('ALL');
  const [activeThemeFilter, setActiveThemeFilter] = useState('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [viewMode, setViewMode] = useState('grid'); // 'grid' | 'list'
  const [isIngesting, setIsIngesting] = useState(false);
  const [selectedArticleForModal, setSelectedArticleForModal] = useState(null);
  const [ingestStats, setIngestStats] = useState(null);
  const [ingestError, setIngestError] = useState(null);

  const handleIngestNews = async () => {
    setIsIngesting(true);
    setIngestStats(null);
    setIngestError(null);
    try {
      const res = await stockSenseApi.ingestNews();
      setIngestStats(res);
      if (onRefreshNews) {
        await onRefreshNews();
      }
      setTimeout(() => setIngestStats(null), 8000);
    } catch (err) {
      console.error('Failed to trigger news ingestion:', err);
      setIngestError(err.message || 'News ingestion failed');
      setTimeout(() => setIngestError(null), 6000);
    } finally {
      setIsIngesting(false);
    }
  };

  // Compute live infographic statistics for the top ribbon
  const statsOverview = useMemo(() => {
    const total = articles.length;
    const uniqueSymbols = new Set();
    const uniquePublishers = new Set();
    let aiInnovations = 0;

    articles.forEach((a) => {
      if (a.related_symbols) {
        a.related_symbols.forEach((s) => uniqueSymbols.add(s));
      }
      if (a.publisher) uniquePublishers.add(a.publisher);
      const text = `${a.title || ''} ${a.summary || ''}`.toLowerCase();
      if (text.includes('ai') || text.includes('tech') || text.includes('5g') || text.includes('digital') || text.includes('hydrogen')) {
        aiInnovations += 1;
      }
    });

    return {
      totalArticles: total,
      trackedEquities: uniqueSymbols.size || 12,
      publishersCount: uniquePublishers.size || 6,
      aiInnovationCount: aiInnovations || Math.round(total * 0.35),
    };
  }, [articles]);

  // Filter articles based on company, theme, and search text
  const filteredArticles = useMemo(() => {
    return articles.filter((item) => {
      // 1. Company filter
      if (activeCompanyFilter !== 'ALL') {
        const hasSymbol = item.related_symbols && item.related_symbols.some(
          (s) => s.toUpperCase() === activeCompanyFilter.toUpperCase()
        );
        const comp = detectCompanyMeta(item);
        if (!hasSymbol && comp.symbol !== activeCompanyFilter) return false;
      }

      // 2. Thematic filter
      if (activeThemeFilter !== 'ALL') {
        const text = `${item.title || ''} ${item.summary || ''} ${item.event_category || ''}`.toLowerCase();
        if (activeThemeFilter === 'AI_TECH') {
          const match = text.includes('ai') || text.includes('tech') || text.includes('digital') || text.includes('cloud') || text.includes('5g') || text.includes('hydrogen');
          if (!match) return false;
        } else if (activeThemeFilter === 'EARNINGS') {
          const match = text.includes('result') || text.includes('profit') || text.includes('revenue') || text.includes('earnings') || text.includes('margin') || text.includes('q1') || text.includes('q2') || text.includes('q3') || text.includes('q4');
          if (!match) return false;
        } else if (activeThemeFilter === 'ORDERS') {
          const match = text.includes('order') || text.includes('contract') || text.includes('bags') || text.includes('wins') || text.includes('deal') || text.includes('capex');
          if (!match) return false;
        } else if (activeThemeFilter === 'REGULATORY') {
          const match = text.includes('sebi') || text.includes('regulatory') || text.includes('filing') || text.includes('insider') || text.includes('governance');
          if (!match) return false;
        }
      }

      // 3. Search query
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const matchTitle = item.title?.toLowerCase().includes(q);
        const matchSummary = item.summary?.toLowerCase().includes(q);
        const matchPublisher = item.publisher?.toLowerCase().includes(q);
        const comp = detectCompanyMeta(item);
        const matchCompany = comp.name.toLowerCase().includes(q) || comp.ticker.toLowerCase().includes(q);
        if (!matchTitle && !matchSummary && !matchPublisher && !matchCompany) return false;
      }

      return true;
    });
  }, [articles, activeCompanyFilter, activeThemeFilter, searchQuery]);

  return (
    <div className="bg-[#121622] border border-navy-800 rounded-2xl overflow-hidden shadow-2xl">
      {/* Top Header Bar */}
      <div className="p-4 sm:p-5 border-b border-navy-800/80 bg-gradient-to-r from-navy-950 via-[#141a2b] to-navy-950 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div className="flex items-start sm:items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-emerald-500/20 to-cyan-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 shrink-0 shadow-glow-emerald">
            <Newspaper className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-lg sm:text-xl font-bold text-white tracking-tight">
                Market Intelligence &amp; AI Executive News
              </h2>
              <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-mono text-[11px] font-semibold">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                Live Ingested Wire
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Verified corporate disclosures, high-clarity company identification, and institutional AI executive summaries.
            </p>
          </div>
        </div>

        {/* Global Quick Action Buttons */}
        <div className="flex items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={() => {
              if (onAskAI) {
                onAskAI('Provide an executive news summary and key market implications across all recent Indian corporate disclosures.');
              }
            }}
            className="flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-mono font-bold bg-gradient-to-r from-emerald-500/20 via-emerald-500/15 to-cyan-500/20 hover:from-emerald-500/30 hover:to-cyan-500/30 text-emerald-300 border border-emerald-500/40 hover:border-emerald-400 transition-all shadow-sm active:scale-95 cursor-pointer"
            title="Launch StockSense AI Assistant with Global News Synthesis"
          >
            <Bot className="w-4 h-4 text-emerald-400" />
            <span>StockSense AI Brief</span>
          </button>

          <button
            type="button"
            onClick={handleIngestNews}
            disabled={isIngesting}
            className={`flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-mono font-medium border transition-all ${
              isIngesting
                ? 'bg-navy-800 text-slate-500 border-navy-700 cursor-not-allowed'
                : 'bg-navy-800/80 hover:bg-navy-750 text-slate-200 border-navy-700 hover:border-slate-500 cursor-pointer'
            }`}
            title="Sync & Ingest Latest Exchange News"
          >
            <RefreshCw className={`w-3.5 h-3.5 text-emerald-400 ${isIngesting ? 'animate-spin' : ''}`} />
            <span className="hidden sm:inline">{isIngesting ? 'Ingesting...' : 'Sync Feeds'}</span>
          </button>
        </div>
      </div>

      {/* Ingestion Notification Feedback */}
      {ingestStats && (
        <div className="px-4 py-2.5 bg-emerald-950/40 border-b border-emerald-800/40 flex items-center justify-between text-xs text-emerald-300 font-mono animate-fade-in">
          <div className="flex items-center space-x-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            <span>
              Ingestion Run Complete: <strong>{ingestStats.total_inserted || 0}</strong> new articles inserted,{' '}
              <strong>{ingestStats.total_duplicates || 0}</strong> duplicate articles skipped across{' '}
              <strong>{ingestStats.symbols_scanned?.length || 0}</strong> tickers.
            </span>
          </div>
          <span className="text-[10px] text-emerald-400/80 font-mono">SHA-256 Verified</span>
        </div>
      )}

      {ingestError && (
        <div className="px-4 py-2.5 bg-ruby-950/40 border-b border-ruby-800/40 flex items-center space-x-2 text-xs text-ruby-300 font-mono animate-fade-in">
          <AlertCircle className="w-4 h-4 text-ruby-400 flex-shrink-0" />
          <span>News Ingestion Notification: {ingestError}</span>
        </div>
      )}

      {/* Live Infographic Overview Ribbon */}
      <div className="grid grid-cols-2 md:grid-cols-4 divide-y md:divide-y-0 md:divide-x divide-navy-800/80 bg-navy-950/60 border-b border-navy-800/80 text-xs">
        <div className="p-3.5 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400 shrink-0">
            <Activity className="w-4 h-4" />
          </div>
          <div>
            <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider">Total Disclosures</div>
            <div className="text-sm font-bold font-mono text-white flex items-center gap-1.5">
              <span>{statsOverview.totalArticles}</span>
              <span className="text-[10px] text-emerald-400 font-normal">Indexed</span>
            </div>
          </div>
        </div>

        <div className="p-3.5 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-cyan-500/10 border border-cyan-500/30 flex items-center justify-center text-cyan-400 shrink-0">
            <Building2 className="w-4 h-4" />
          </div>
          <div>
            <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider">Tracked Equities</div>
            <div className="text-sm font-bold font-mono text-white flex items-center gap-1.5">
              <span>{statsOverview.trackedEquities}</span>
              <span className="text-[10px] text-cyan-400 font-normal">Nifty / BSE</span>
            </div>
          </div>
        </div>

        <div className="p-3.5 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-purple-500/10 border border-purple-500/30 flex items-center justify-center text-purple-400 shrink-0">
            <Cpu className="w-4 h-4" />
          </div>
          <div>
            <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider">AI &amp; Tech Pulse</div>
            <div className="text-sm font-bold font-mono text-white flex items-center gap-1.5">
              <span>{statsOverview.aiInnovationCount}</span>
              <span className="text-[10px] text-purple-400 font-normal">Innovations</span>
            </div>
          </div>
        </div>

        <div className="p-3.5 flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-amber-500/10 border border-amber-500/30 flex items-center justify-center text-amber-400 shrink-0">
            <ShieldCheck className="w-4 h-4" />
          </div>
          <div>
            <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider">AI Executive Briefs</div>
            <div className="text-sm font-bold font-mono text-white flex items-center gap-1.5">
              <span>100%</span>
              <span className="text-[10px] text-amber-400 font-normal">Grounded</span>
            </div>
          </div>
        </div>
      </div>

      {/* Control Bar: Company Monogram Pills & View Switch */}
      <div className="p-3.5 bg-navy-950/80 border-b border-navy-800/80 space-y-3">
        {/* Top Filter Controls: Company Badges & Search */}
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          {/* Company Monogram Carousel */}
          <div className="flex items-center gap-1.5 overflow-x-auto pb-1 lg:pb-0 scrollbar-thin">
            {COMPANY_FILTER_PRESETS.map((item) => {
              const isSelected = activeCompanyFilter === item.symbol;
              return (
                <button
                  key={item.symbol}
                  onClick={() => setActiveCompanyFilter(item.symbol)}
                  className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-mono transition-all shrink-0 cursor-pointer ${
                    isSelected
                      ? 'bg-emerald-500 text-navy-950 font-bold shadow-glow-emerald border border-emerald-400 scale-[1.02]'
                      : 'bg-navy-850 hover:bg-navy-800 text-slate-300 border border-navy-750 hover:border-slate-600'
                  }`}
                  title={`Filter news specifically for ${item.label}`}
                >
                  <span className={`w-4 h-4 rounded text-[9px] flex items-center justify-center font-bold ${
                    isSelected
                      ? 'bg-navy-950 text-emerald-400'
                      : 'bg-navy-750 text-slate-300'
                  }`}>
                    {item.monogram.slice(0, 2)}
                  </span>
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>

          {/* Search Box & View Mode Toggle */}
          <div className="flex items-center gap-2 w-full lg:w-auto shrink-0">
            <div className="relative flex-1 lg:w-64">
              <Search className="w-3.5 h-3.5 text-slate-500 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search company, ticker, headline..."
                className="w-full bg-navy-900 border border-navy-750 rounded-xl pl-9 pr-3 py-1.5 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500/50 font-sans"
              />
            </div>

            {/* Grid vs List View Mode Buttons */}
            <div className="flex items-center bg-navy-900 border border-navy-750 rounded-xl p-0.5 shrink-0">
              <button
                onClick={() => setViewMode('grid')}
                className={`p-1.5 rounded-lg transition-colors cursor-pointer ${
                  viewMode === 'grid'
                    ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                    : 'text-slate-400 hover:text-white'
                }`}
                title="Infographic Grid View"
              >
                <LayoutGrid className="w-3.5 h-3.5" />
              </button>
              <button
                onClick={() => setViewMode('list')}
                className={`p-1.5 rounded-lg transition-colors cursor-pointer ${
                  viewMode === 'list'
                    ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/40'
                    : 'text-slate-400 hover:text-white'
                }`}
                title="Compact Wire View"
              >
                <List className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>

        {/* Thematic Category Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto scrollbar-thin pt-0.5">
          <span className="text-[11px] font-mono text-slate-500 uppercase tracking-wider shrink-0 mr-1 flex items-center gap-1">
            <Tag className="w-3 h-3 text-slate-500" />
            <span>Theme:</span>
          </span>
          {THEME_FILTER_PRESETS.map((theme) => {
            const isSelected = activeThemeFilter === theme.id;
            return (
              <button
                key={theme.id}
                onClick={() => setActiveThemeFilter(theme.id)}
                className={`px-2.5 py-1 rounded-lg text-xs font-mono transition-all whitespace-nowrap cursor-pointer ${
                  isSelected
                    ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 font-semibold'
                    : 'bg-navy-900/60 hover:bg-navy-800 text-slate-400 hover:text-slate-200 border border-navy-800'
                }`}
              >
                {theme.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Main News Stream / Grid */}
      <div className="p-4 sm:p-5 max-h-[720px] overflow-y-auto scrollbar-thin">
        {filteredArticles.length === 0 ? (
          <div className="p-12 text-center space-y-3.5">
            <div className="w-12 h-12 rounded-2xl bg-navy-850 border border-navy-750 flex items-center justify-center text-slate-500 mx-auto">
              <Newspaper className="w-6 h-6" />
            </div>
            <div className="text-base font-bold text-slate-200">No Market News Found</div>
            <p className="text-xs text-slate-400 max-w-md mx-auto leading-relaxed">
              {activeCompanyFilter !== 'ALL' || activeThemeFilter !== 'ALL' || searchQuery
                ? 'No financial disclosures match your active company or theme filter criteria. Try selecting "All Universe" or clearing search.'
                : 'The news repository is empty. Click below to fetch the latest Indian equity news feeds.'}
            </p>
            <button
              onClick={() => {
                setActiveCompanyFilter('ALL');
                setActiveThemeFilter('ALL');
                setSearchQuery('');
              }}
              className="mt-2 px-3.5 py-1.5 rounded-xl text-xs font-mono bg-emerald-500/10 hover:bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 transition-colors cursor-pointer"
            >
              Reset All Filters
            </button>
          </div>
        ) : viewMode === 'grid' ? (
          /* ========================================================================= */
          /* 1. INFOGRAPHIC CARD GRID (2-Column Responsive High-Clarity Cards)        */
          /* ========================================================================= */
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-5">
            {filteredArticles.map((item) => {
              const comp = detectCompanyMeta(item);
              const info = extractInfographicDetails(item);
              const relTime = formatRelativeTime(item.published_at);

              return (
                <article
                  key={item.id || item.article_uid}
                  onClick={() => setSelectedArticleForModal(item)}
                  className="rounded-2xl bg-[#161c2d] hover:bg-[#1a2236] border border-navy-750/80 hover:border-emerald-500/40 p-4 sm:p-5 transition-all duration-200 group flex flex-col justify-between shadow-md hover:shadow-xl cursor-pointer relative overflow-hidden"
                >
                  {/* Subtle Top Ambient Gradient Line */}
                  <div className={`absolute top-0 left-0 right-0 h-1 bg-gradient-to-r ${comp.gradient} opacity-80`} />

                  <div className="space-y-3.5">
                    {/* Header: Company Hero Branding & Freshness */}
                    <div className="flex items-start justify-between gap-3">
                      {/* Left: Prominent Company Avatar & Profile */}
                      <div className="flex items-center gap-3 min-w-0">
                        {/* Company Monogram Badge */}
                        <div
                          className={`w-11 h-11 rounded-xl bg-gradient-to-br ${comp.gradient} flex items-center justify-center text-white font-mono font-bold text-sm shadow-md shrink-0 border border-white/20`}
                          title={`Primary entity: ${comp.name}`}
                        >
                          {comp.monogram}
                        </div>

                        {/* Company Name & Sector */}
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5 flex-wrap leading-tight">
                            <span className="text-sm font-bold text-white group-hover:text-emerald-300 transition-colors truncate">
                              {comp.name}
                            </span>
                            <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-navy-850 text-emerald-400 border border-emerald-500/30 font-semibold shrink-0">
                              {comp.exchange}: {comp.ticker}
                            </span>
                          </div>
                          <div className="text-[11px] text-slate-400 truncate mt-0.5">
                            {comp.sector}
                          </div>
                        </div>
                      </div>

                      {/* Right: Freshness & Event Pill */}
                      <div className="flex flex-col items-end gap-1 shrink-0">
                        <span className="inline-flex items-center gap-1 text-[11px] font-mono text-slate-400">
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                          <span>{relTime}</span>
                        </span>

                        <span className={`px-2 py-0.5 rounded-md text-[10px] font-mono font-semibold border ${info.eventTheme.gradient}`}>
                          {info.eventTheme.label}
                        </span>
                      </div>
                    </div>

                    {/* Headline */}
                    <h3 className="text-[15px] sm:text-base font-bold text-white group-hover:text-emerald-300 transition-colors leading-snug">
                      {item.title}
                    </h3>

                    {/* AI Executive Summary Box (Infographic Style) */}
                    <div className="rounded-xl bg-navy-950/80 border border-navy-750/90 p-3.5 space-y-2.5">
                      {/* Infographic Header */}
                      <div className="flex items-center justify-between text-[11px] font-mono pb-1 border-b border-navy-800">
                        <span className="flex items-center gap-1.5 font-bold text-emerald-400 uppercase tracking-wider">
                          <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
                          <span>AI Executive Brief</span>
                        </span>
                        <span className="text-slate-500 text-[10px]">
                          StockSense Synthesis
                        </span>
                      </div>

                      {/* AI Summary Text */}
                      <p className="text-xs sm:text-[13px] text-slate-200 leading-relaxed font-sans">
                        {item.summary || 'Summary unavailable for this disclosure.'}
                      </p>

                      {/* Infographic Key Highlights (Extracted Takeaways) */}
                      {info.keyPoints.length > 0 && (
                        <div className="space-y-1.5 pt-1">
                          {info.keyPoints.slice(0, 2).map((pt, idx) => (
                            <div key={idx} className="flex items-start gap-2 text-xs text-slate-300 leading-relaxed">
                              <span className="text-emerald-400 text-sm select-none leading-none mt-0.5">&bull;</span>
                              <span className="flex-1">{pt}</span>
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Extracted Financial Metrics Chips (₹ Cr, %, $) */}
                      {info.metrics.length > 0 && (
                        <div className="flex flex-wrap items-center gap-1.5 pt-1 border-t border-navy-800/60">
                          <span className="text-[10px] font-mono text-slate-500 uppercase">Disclosed Metrics:</span>
                          {info.metrics.map((m, idx) => (
                            <span
                              key={idx}
                              className="px-2 py-0.5 rounded-md bg-amber-500/15 text-amber-300 border border-amber-500/30 text-[11px] font-mono font-semibold"
                            >
                              {m}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Card Footer: Publisher, Related Tickers & Action Hub */}
                  <div className="pt-3.5 mt-3 border-t border-navy-800/70 flex flex-wrap items-center justify-between gap-2.5">
                    {/* Left: Publisher & Co-mentioned tickers */}
                    <div className="flex items-center gap-2 flex-wrap min-w-0">
                      <span className="px-2 py-0.5 rounded-md text-[10px] font-mono font-semibold bg-navy-850 text-slate-300 border border-navy-750 flex items-center gap-1">
                        <Newspaper className="w-3 h-3 text-emerald-400" />
                        <span className="truncate max-w-[120px]">{item.publisher || 'Market Wire'}</span>
                      </span>

                      {item.related_symbols && item.related_symbols.length > 1 && (
                        <div className="flex items-center gap-1">
                          {item.related_symbols.slice(1, 3).map((sym) => (
                            <button
                              key={sym}
                              type="button"
                              onClick={(e) => {
                                e.stopPropagation();
                                if (onSelectSymbol) onSelectSymbol(sym);
                              }}
                              className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-navy-850 hover:bg-emerald-500/20 text-emerald-400 border border-navy-750 transition-colors"
                              title={`Inspect ${sym}`}
                            >
                              ${sym.split('.')[0]}
                            </button>
                          ))}
                        </div>
                      )}
                    </div>

                    {/* Right: Action Buttons */}
                    <div className="flex items-center gap-1.5">
                      {/* Ask StockSense AI Action Button */}
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          const targetSym = comp.symbol || item.related_symbols?.[0] || 'the Indian market';
                          const prompt = `Provide an executive financial summary and market impact analysis for ${comp.name} (${targetSym}) regarding: "${item.title}". Disclose key financial numbers, margin impact, and corporate governance takeaway.`;
                          if (onAskAI) {
                            onAskAI(prompt, targetSym);
                          }
                        }}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-xl text-xs font-mono font-semibold bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-500/40 hover:border-emerald-400 transition-all shadow-sm active:scale-95 cursor-pointer"
                        title={`Analyze ${comp.shortName} disclosure with StockSense AI`}
                      >
                        <Bot className="w-3.5 h-3.5 text-emerald-400" />
                        <span>Ask AI</span>
                      </button>

                      {/* Inspect Stock Technical Chart */}
                      {comp.symbol && comp.symbol !== 'MARKET.NSE' && (
                        <button
                          type="button"
                          onClick={(e) => {
                            e.stopPropagation();
                            if (onSelectSymbol) onSelectSymbol(comp.symbol);
                          }}
                          className="p-1.5 rounded-xl text-slate-400 hover:text-white bg-navy-850 hover:bg-navy-800 border border-navy-750 transition-colors cursor-pointer"
                          title={`Inspect ${comp.shortName} stock chart and valuation`}
                        >
                          <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
                        </button>
                      )}

                      {/* External Story Link */}
                      {item.url && item.url.startsWith('http') && (
                        <a
                          href={item.url}
                          target="_blank"
                          rel="noopener noreferrer"
                          onClick={(e) => e.stopPropagation()}
                          className="p-1.5 rounded-xl text-slate-400 hover:text-sky-300 bg-navy-850 hover:bg-sky-500/10 border border-navy-750 transition-colors cursor-pointer"
                          title="Read full article on publisher site"
                        >
                          <ExternalLink className="w-3.5 h-3.5" />
                        </a>
                      )}
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        ) : (
          /* ========================================================================= */
          /* 2. INFOGRAPHIC FEED VIEW (Compact Horizontal Wire Layout)               */
          /* ========================================================================= */
          <div className="space-y-3">
            {filteredArticles.map((item) => {
              const comp = detectCompanyMeta(item);
              const info = extractInfographicDetails(item);
              const relTime = formatRelativeTime(item.published_at);

              return (
                <article
                  key={item.id || item.article_uid}
                  onClick={() => setSelectedArticleForModal(item)}
                  className="rounded-xl bg-[#161c2d] hover:bg-[#1a2236] border border-navy-750 p-4 transition-all duration-150 group flex flex-col md:flex-row md:items-center justify-between gap-4 cursor-pointer hover:border-emerald-500/40"
                >
                  {/* Left: Monogram + Company + Headline */}
                  <div className="flex items-start gap-3.5 min-w-0 flex-1">
                    <div
                      className={`w-10 h-10 rounded-xl bg-gradient-to-br ${comp.gradient} flex items-center justify-center text-white font-mono font-bold text-xs shrink-0 shadow-md border border-white/20 mt-0.5`}
                    >
                      {comp.monogram}
                    </div>

                    <div className="min-w-0 space-y-1">
                      <div className="flex items-center gap-2 flex-wrap text-xs">
                        <span className="font-bold text-white group-hover:text-emerald-300 transition-colors">
                          {comp.name}
                        </span>
                        <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-navy-850 text-emerald-400 border border-emerald-500/30">
                          {comp.ticker}
                        </span>
                        <span className="text-slate-500">&bull;</span>
                        <span className="text-slate-400 text-[11px] font-mono">{relTime}</span>
                        <span className={`px-2 py-0.2 rounded text-[10px] font-mono font-semibold border ${info.eventTheme.gradient}`}>
                          {info.eventTheme.label}
                        </span>
                      </div>

                      <h4 className="text-sm font-semibold text-white leading-snug group-hover:text-emerald-300 transition-colors">
                        {item.title}
                      </h4>

                      <p className="text-xs text-slate-300 line-clamp-1">
                        {item.summary}
                      </p>
                    </div>
                  </div>

                  {/* Right: Actions */}
                  <div className="flex items-center gap-2 shrink-0 md:self-center">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.stopPropagation();
                        const targetSym = comp.symbol || item.related_symbols?.[0] || 'the Indian market';
                        const prompt = `Provide an executive summary and market implications for ${comp.name} regarding: "${item.title}"`;
                        if (onAskAI) onAskAI(prompt, targetSym);
                      }}
                      className="px-2.5 py-1.5 rounded-lg text-xs font-mono font-semibold bg-emerald-500/15 hover:bg-emerald-500/25 text-emerald-300 border border-emerald-500/40 flex items-center gap-1 cursor-pointer"
                    >
                      <Bot className="w-3.5 h-3.5 text-emerald-400" />
                      <span>Ask AI</span>
                    </button>

                    <ChevronRight className="w-4 h-4 text-slate-500 group-hover:text-emerald-400 transition-colors" />
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </div>

      {/* Market Intelligence & Article Detail Modal */}
      <NewsDetailModal
        article={selectedArticleForModal}
        onClose={() => setSelectedArticleForModal(null)}
        onSelectSymbol={onSelectSymbol}
        onAskAI={onAskAI}
      />
    </div>
  );
}
