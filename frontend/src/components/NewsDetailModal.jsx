import React, { useState, useEffect } from 'react';
import {
  X,
  Newspaper,
  ExternalLink,
  Clock,
  Tag,
  Building2,
  TrendingUp,
  BrainCircuit,
  Hash,
  Copy,
  Check,
  Bot,
  FileText,
  Percent,
  Coins,
  Sparkles,
  ShieldCheck,
  ArrowUpRight,
  Zap,
  Activity,
  Layers
} from 'lucide-react';
import stockSenseApi from '../services/api';
import {
  detectCompanyMeta,
  extractInfographicDetails
} from '../utils/companyMeta';

export default function NewsDetailModal({ article, onClose, onSelectSymbol, onAskAI }) {
  const [detailData, setDetailData] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [copiedHash, setCopiedHash] = useState(false);

  useEffect(() => {
    if (!article) {
      setDetailData(null);
      return;
    }

    // Set immediate data
    setDetailData(article);

    // Fetch deep metadata if ID exists
    if (article.id) {
      setIsLoading(true);
      stockSenseApi.getNewsDetail(article.id)
        .then((res) => {
          if (res) {
            setDetailData((prev) => ({ ...prev, ...res }));
          }
        })
        .catch((err) => {
          console.warn('Could not fetch deep article details:', err);
        })
        .finally(() => {
          setIsLoading(false);
        });
    }
  }, [article]);

  if (!article) return null;

  const current = detailData || article;
  const comp = detectCompanyMeta(current);
  const info = extractInfographicDetails(current);

  const pubDate = current.published_at ? new Date(current.published_at) : new Date();
  const formattedTimeIST = pubDate.toLocaleString('en-IN', {
    timeZone: 'Asia/Kolkata',
    day: 'numeric',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });

  const eventCategory = current.event?.category || current.event_category || info.eventTheme.label;

  const handleCopyHash = async () => {
    const hash = current.content_hash || current.article_uid;
    if (!hash) return;
    try {
      await navigator.clipboard.writeText(hash);
      setCopiedHash(true);
      setTimeout(() => setCopiedHash(false), 2000);
    } catch (err) {
      console.warn('Copy hash error:', err);
    }
  };

  const handleAskAIClick = (e) => {
    if (e && e.preventDefault) e.preventDefault();
    const targetSymbol = comp.symbol || current?.related_symbols?.[0] || 'the Indian market';
    const articleTitle = current?.title || 'this market news disclosure';
    const prompt = `Provide an institutional executive news summary and valuation impact analysis for ${comp.name} (${targetSymbol}) regarding: "${articleTitle}". Disclose operating performance, margin direction, and capital allocation implications.`;
    if (onAskAI) {
      onAskAI(prompt, targetSymbol);
    }
    if (onClose) {
      onClose();
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-3 sm:p-4 bg-navy-950/85 backdrop-blur-md animate-fade-in">
      <div className="bg-[#141928] border border-navy-750 w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[92vh] relative">
        {/* Top Company Brand Ambient Line */}
        <div className={`h-1.5 w-full bg-gradient-to-r ${comp.gradient}`} />

        {/* Modal Header: Prominent Company Identification */}
        <div className="p-4 sm:p-5 border-b border-navy-800 flex items-center justify-between bg-gradient-to-r from-navy-950 via-[#161c2d] to-navy-950 shrink-0">
          <div className="flex items-center gap-3.5 min-w-0">
            {/* Monogram Avatar */}
            <div
              className={`w-11 h-11 rounded-xl bg-gradient-to-br ${comp.gradient} flex items-center justify-center text-white font-mono font-bold text-sm shadow-md shrink-0 border border-white/20`}
            >
              {comp.monogram}
            </div>

            <div className="min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-base font-bold text-white tracking-tight truncate">
                  {comp.name}
                </span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-bold shrink-0">
                  {comp.exchange}: {comp.ticker}
                </span>
              </div>
              <div className="flex items-center gap-2 text-xs text-slate-400 mt-0.5 flex-wrap">
                <span className="text-slate-300 font-medium">{comp.sector}</span>
                <span>&bull;</span>
                <span className="font-mono text-[11px] text-slate-400">{formattedTimeIST} (IST)</span>
              </div>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-2 rounded-xl text-slate-400 hover:text-white hover:bg-navy-800 transition-colors shrink-0 cursor-pointer"
            title="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body: Infographic Presentation */}
        <div className="p-5 sm:p-6 overflow-y-auto space-y-5 scrollbar-thin">
          {/* Article Title */}
          <div>
            <h1 className="text-lg sm:text-xl font-bold text-white leading-snug">
              {current.title}
            </h1>
          </div>

          {/* Badges: Publisher, Category, Grounding */}
          <div className="flex flex-wrap items-center gap-2">
            <span className="px-2.5 py-1 rounded-lg text-xs font-mono font-bold bg-navy-850 text-emerald-400 border border-emerald-500/30 flex items-center gap-1.5">
              <Newspaper className="w-3.5 h-3.5 text-emerald-400" />
              <span>{current.publisher || 'Market Wire'}</span>
            </span>

            <span className={`px-2.5 py-1 rounded-lg text-xs font-mono font-semibold border ${info.eventTheme.gradient}`}>
              {eventCategory}
            </span>

            <span className="px-2.5 py-1 rounded-lg text-xs font-mono bg-navy-850 text-slate-300 border border-navy-750 flex items-center gap-1.5">
              <ShieldCheck className="w-3.5 h-3.5 text-cyan-400" />
              <span>Grounded Disclosure</span>
            </span>
          </div>

          {/* Infographic AI Executive Brief Container */}
          <div className="rounded-2xl bg-navy-950/90 border border-emerald-500/30 p-4 sm:p-5 space-y-3.5 shadow-lg">
            <div className="flex items-center justify-between pb-2 border-b border-navy-800 text-xs font-mono">
              <span className="flex items-center gap-2 text-emerald-400 font-bold uppercase tracking-wider">
                <Sparkles className="w-4 h-4 text-emerald-400" />
                <span>AI Executive News Brief</span>
              </span>
              <span className="text-[10px] text-slate-400 font-mono">
                StockSense Intelligence
              </span>
            </div>

            {/* Core Summary Paragraph */}
            <p className="text-sm sm:text-[15px] leading-relaxed text-slate-100 font-sans">
              {current.summary || current.raw_content || 'No detailed content provided by publisher.'}
            </p>

            {/* Structured Infographic Takeaway Bullets */}
            {info.keyPoints.length > 0 && (
              <div className="space-y-2 pt-2 border-t border-navy-800/80">
                <div className="text-[11px] font-mono text-emerald-400/90 uppercase tracking-wider font-semibold">
                  Key Strategic Implications:
                </div>
                <div className="space-y-1.5">
                  {info.keyPoints.map((pt, idx) => (
                    <div key={idx} className="flex items-start gap-2.5 text-xs sm:text-sm text-slate-200 leading-relaxed">
                      <span className="text-emerald-400 text-base leading-none select-none mt-0.5">&bull;</span>
                      <span className="flex-1">{pt}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>

          {/* Grounded Financial Figures (If present) */}
          {(current.numerical_figures?.length > 0 || current.percentages?.length > 0 || info.metrics.length > 0) && (
            <div className="p-4 rounded-xl bg-navy-950/60 border border-navy-800 space-y-2.5">
              <div className="text-xs font-mono text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                <Coins className="w-4 h-4 text-amber-400" />
                <span>Extracted Financial Figures &amp; Multiples:</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {current.numerical_figures?.map((fig, idx) => (
                  <span
                    key={`num-${idx}`}
                    className="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 text-xs font-mono font-semibold"
                  >
                    {fig}
                  </span>
                ))}
                {current.percentages?.map((pct, idx) => (
                  <span
                    key={`pct-${idx}`}
                    className="px-2.5 py-1 rounded-lg bg-cyan-500/15 text-cyan-300 border border-cyan-500/30 text-xs font-mono font-semibold"
                  >
                    {pct}
                  </span>
                ))}
                {(!current.numerical_figures?.length && !current.percentages?.length) && info.metrics.map((m, idx) => (
                  <span
                    key={`metric-${idx}`}
                    className="px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/30 text-xs font-mono font-semibold"
                  >
                    {m}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Affected Indian Equities Tickers */}
          {current.related_symbols && current.related_symbols.length > 0 && (
            <div className="p-4 rounded-xl bg-navy-950/60 border border-navy-800 space-y-2.5">
              <div className="text-xs font-mono text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
                <Building2 className="w-4 h-4 text-emerald-400" />
                <span>Affected Indian Equities &amp; Market Peers:</span>
              </div>
              <div className="flex flex-wrap gap-2">
                {current.related_symbols.map((sym) => (
                  <button
                    key={sym}
                    onClick={() => {
                      if (onSelectSymbol) {
                        onSelectSymbol(sym);
                        onClose();
                      }
                    }}
                    className="flex items-center space-x-2 px-3 py-1.5 rounded-xl text-xs font-mono bg-navy-850 hover:bg-emerald-500/15 text-emerald-300 hover:text-emerald-400 border border-navy-750 hover:border-emerald-500/40 transition-colors cursor-pointer"
                    title={`Inspect ${sym} live technical chart and valuation`}
                  >
                    <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />
                    <span className="font-bold">${sym.split('.')[0]}</span>
                    <span className="text-[10px] text-slate-400">({sym})</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Cryptographic SHA-256 Provenance & Verification */}
          {current.content_hash && (
            <div className="flex items-center justify-between p-3.5 rounded-xl bg-navy-950/60 border border-navy-800 text-xs font-mono">
              <div className="flex items-center space-x-2 truncate mr-2">
                <Hash className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                <span className="text-slate-400 shrink-0">SHA-256 Provenance:</span>
                <span className="text-slate-300 truncate font-mono" title={current.content_hash}>
                  {current.content_hash}
                </span>
              </div>
              <button
                onClick={handleCopyHash}
                className="flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-navy-850 hover:bg-navy-800 text-slate-300 hover:text-white border border-navy-750 transition-colors shrink-0 cursor-pointer"
                title="Copy SHA-256 hash"
              >
                {copiedHash ? (
                  <>
                    <Check className="w-3.5 h-3.5 text-emerald-400" />
                    <span className="text-[10px] text-emerald-400 font-bold">Copied</span>
                  </>
                ) : (
                  <>
                    <Copy className="w-3.5 h-3.5 text-slate-400" />
                    <span className="text-[10px]">Copy Hash</span>
                  </>
                )}
              </button>
            </div>
          )}

          {/* External Publisher Link */}
          {current.url && current.url.startsWith('http') && (
            <div className="pt-1">
              <a
                href={current.url}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center space-x-1.5 text-xs text-sky-400 hover:text-sky-300 hover:underline font-mono"
              >
                <span>Read Original Full Story on {current.publisher || 'Publisher Website'}</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            </div>
          )}
        </div>

        {/* Modal Footer: Action Center */}
        <div className="p-4 sm:p-5 border-t border-navy-800 bg-gradient-to-r from-navy-950 via-[#161c2d] to-navy-950 flex flex-col sm:flex-row items-center justify-between gap-3 shrink-0">
          <div className="flex items-center gap-2 w-full sm:w-auto">
            <button
              onClick={handleAskAIClick}
              className="flex-1 sm:flex-initial flex items-center justify-center space-x-2 px-4 py-2.5 rounded-xl bg-gradient-to-r from-emerald-500 to-teal-500 hover:from-emerald-400 hover:to-teal-400 text-navy-950 font-bold text-xs shadow-glow-emerald transition-all active:scale-95 cursor-pointer"
            >
              <Bot className="w-4 h-4 text-navy-950" />
              <span>Analyze with StockSense AI</span>
            </button>

            {comp.symbol && comp.symbol !== 'MARKET.NSE' && (
              <button
                onClick={() => {
                  if (onSelectSymbol) {
                    onSelectSymbol(comp.symbol);
                    onClose();
                  }
                }}
                className="flex items-center justify-center space-x-1.5 px-3.5 py-2.5 rounded-xl bg-navy-850 hover:bg-navy-800 text-cyan-300 border border-navy-750 text-xs font-mono font-medium transition-colors cursor-pointer"
                title={`View ${comp.shortName} Chart`}
              >
                <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
                <span className="hidden sm:inline">Inspect Chart</span>
              </button>
            )}
          </div>

          <button
            onClick={onClose}
            className="w-full sm:w-auto px-4 py-2.5 rounded-xl bg-navy-850 hover:bg-navy-800 text-slate-300 hover:text-white border border-navy-750 text-xs font-medium transition-colors cursor-pointer"
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
}
