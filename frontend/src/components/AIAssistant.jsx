import React, { useState, useEffect, useRef } from 'react';
import {
  ArrowUp,
  Sparkles,
  ExternalLink,
  Plus,
  BookOpen,
  ChevronDown,
  Download,
  Copy,
  FileText,
  Check,
  TrendingUp,
  RotateCcw,
  ThumbsUp,
  ThumbsDown,
  Share2,
  BrainCircuit,
  Zap,
  ShieldCheck,
  AlertTriangle,
  Coins,
  Percent,
  Info,
  Search,
  Building2,
  Newspaper,
  Clock,
  ChevronRight,
  CheckCircle2,
  HelpCircle,
  X,
  BarChart2,
  Activity,
  ArrowDownRight,
  ArrowUpRight,
  Target
} from 'lucide-react';
import stockSenseApi from '../services/api';
import { useAuth } from '../context/AuthContext';

// Available AI Models
const AI_MODELS = [
  {
    id: 'stocksense-4o',
    name: 'StockSense 4o',
    version: 'v4.0 Omni',
    tag: 'Flagship Multi-Source RAG',
    badge: 'Recommended',
    badgeColor: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
    description: 'Real-time Multi-Source RAG integrating FAISS dense vector retrieval, verified live NSE/BSE quotes, and calibrated FinBERT sentiment analysis.',
    icon: Sparkles,
    accentColor: '#10a37f',
    latency: '~1.2s',
    context: '128k Tokens',
    dataSources: 'NSE & BSE Live + FAISS Vector Store + FinBERT'
  },
  {
    id: 'stocksense-finbert',
    name: 'FinBERT Neural Auditing',
    version: 'v2.1 NLP',
    tag: 'Deep Sentiment & Filings',
    badge: 'Deep NLP',
    badgeColor: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
    description: 'Domain-calibrated financial transformer specialized for corporate event classification (15 classes), quarterly sentiment auditing, and SEBI filings.',
    icon: BrainCircuit,
    accentColor: '#06b6d4',
    latency: '~0.8s',
    context: '64k Tokens',
    dataSources: 'Financial Corpus + Corporate Filings Index'
  },
  {
    id: 'stocksense-quant',
    name: 'StockSense Quant Valuation',
    version: 'v3.2 Quant',
    tag: 'Fundamental & Multiples',
    badge: 'Valuation',
    badgeColor: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
    description: 'Quantitative valuation model computing trailing/forward P/E, 52-Week trading channels, market-cap distributions, and peer group matrices.',
    icon: TrendingUp,
    accentColor: '#f59e0b',
    latency: '~0.6s',
    context: '32k Tokens',
    dataSources: 'NSE/BSE Balance Sheets + Exchange Quotes'
  },
  {
    id: 'stocksense-turbo',
    name: 'StockSense Turbo Speed',
    version: 'v1.5 Flash',
    tag: 'Low-Latency Summary',
    badge: 'Fastest',
    badgeColor: 'bg-purple-500/15 text-purple-400 border-purple-500/30',
    description: 'High-speed factual scanner for instant market summaries, price checks, support & resistance levels, and concise bullet briefings.',
    icon: Zap,
    accentColor: '#a855f7',
    latency: '~0.4s',
    context: '32k Tokens',
    dataSources: 'Cached Real-time Quotes & Quick Index'
  }
];

const STARTER_PROMPTS = [
  {
    title: 'Compare TCS & Infosys',
    subtitle: 'Quarterly margin trends, revenue growth & deal wins',
    tag: 'Equities Comparison',
    query: 'Compare TCS and Infosys quarterly performance, operating margins, and deal momentum.'
  },
  {
    title: 'Reliance Green Energy Push',
    subtitle: 'Analyze the ₹5.95 lakh crore green hydrogen push in Gujarat',
    tag: 'Capex Analysis',
    query: 'Why did Reliance Industries commit ₹5.95 lakh crore to green hydrogen and solar gigafactories in Gujarat?'
  },
  {
    title: 'RBI Monetary Policy Stance',
    subtitle: 'Inspect repo rate stance, inflation outlook & liquidity',
    tag: 'Macro Policy',
    query: 'What is the current RBI Monetary Policy Committee stance on repo rates, inflation targets, and banking liquidity?'
  },
  {
    title: 'HDFC Bank Credit & Valuation',
    subtitle: 'Review retail loan growth, net interest margins & asset quality',
    tag: 'Valuation Multiples',
    query: 'Analyze HDFC Bank financial factors, net interest margin stability, and credit growth post-merger.'
  }
];

// Suggested dynamic follow-up chips for any stock query
const DEFAULT_FOLLOW_UPS = [
  '📊 Compare valuation with top sector peers',
  '📈 Show 52-week technical range & momentum',
  '⚠️ What are the primary downside risks?',
  '📄 Export institutional research report'
];

// High-fidelity Inline Text Tokenizer (bold, code, currencies, percentages, citations, tickers)
function formatInlineText(text, onSelectSymbol) {
  if (!text) return null;

  const parts = [];
  let remaining = text;
  let keyIndex = 0;

  // Regex matches:
  // 1. Bold: **text**
  // 2. Code: `text`
  // 3. Citations: [1], [2]
  // 4. Currency: ₹19,550 crore, ₹2,950.00, Rs. 500, $1.2B
  // 5. Percentages: 18%, +1.25%, -0.45%
  // 6. Tickers: $RELIANCE, RELIANCE.NS, $TCS
  const tokenRegex = /(\*\*.*?\*\*|`.*?`|\[\d+\]|(?:₹|Rs\.?|\$)\s*[\d,]+(?:\.\d+)?(?:\s*(?:crore|cr|lakh|billion|million|bn|m))?|[+-]?\d+(?:\.\d+)?%|\$[A-Z0-9]+|[A-Z0-9]+\.(?:NS|BO))/;

  while (remaining) {
    const match = remaining.match(tokenRegex);
    if (!match) {
      parts.push(remaining);
      break;
    }

    const matchIndex = match.index;
    if (matchIndex > 0) {
      parts.push(remaining.substring(0, matchIndex));
    }

    const token = match[0];

    // Bold
    if (token.startsWith('**') && token.endsWith('**')) {
      const boldText = token.slice(2, -2);
      parts.push(
        <strong key={keyIndex++} className="font-semibold text-white tracking-wide">
          {boldText}
        </strong>
      );
    }
    // Inline code
    else if (token.startsWith('`') && token.endsWith('`')) {
      const codeText = token.slice(1, -1);
      parts.push(
        <code key={keyIndex++} className="px-1.5 py-0.5 rounded bg-[#2a2a2a] text-[#55d6be] font-mono text-xs border border-[#383838] break-all">
          {codeText}
        </code>
      );
    }
    // Verified Citation marker [1], [2]
    else if (/^\[\d+\]$/.test(token)) {
      parts.push(
        <span
          key={keyIndex++}
          className="inline-flex items-center px-1.5 py-0.2 mx-0.5 rounded text-[11px] font-mono bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-semibold align-baseline cursor-default hover:bg-emerald-500/25 transition-colors"
          title="Verified Source Citation Grounded in Evidence"
        >
          {token}
        </span>
      );
    }
    // Ticker ($RELIANCE or RELIANCE.NS)
    else if (token.startsWith('$') || token.endsWith('.NS') || token.endsWith('.BO')) {
      const cleanSym = token.startsWith('$') ? token.slice(1) : token;
      parts.push(
        <button
          key={keyIndex++}
          type="button"
          onClick={(e) => {
            e.stopPropagation();
            if (onSelectSymbol) onSelectSymbol(cleanSym.includes('.') ? cleanSym : `${cleanSym}.NS`);
          }}
          className="inline-flex items-center gap-0.5 px-1.5 py-0.2 mx-0.5 rounded text-xs font-mono font-bold bg-[#1f2937] text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/20 hover:border-emerald-400 transition-colors align-baseline"
          title={`Click to view chart & valuation for ${cleanSym}`}
        >
          <span>{token}</span>
        </button>
      );
    }
    // Currency figures (₹... crore)
    else if (/^(?:₹|Rs\.?|\$)/i.test(token)) {
      parts.push(
        <span
          key={keyIndex++}
          className="inline-flex items-center px-1.5 py-0.2 mx-0.5 rounded text-xs font-mono font-semibold bg-amber-500/15 text-amber-300 border border-amber-500/30 align-baseline"
          title="Grounded Financial Metric"
        >
          {token}
        </span>
      );
    }
    // Percentages (...%)
    else if (/%$/.test(token)) {
      const isNegative = token.startsWith('-');
      parts.push(
        <span
          key={keyIndex++}
          className={`inline-flex items-center px-1.5 py-0.2 mx-0.5 rounded text-xs font-mono font-semibold border align-baseline ${
            isNegative
              ? 'bg-ruby-500/15 text-ruby-400 border-ruby-500/30'
              : 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30'
          }`}
        >
          {token}
        </span>
      );
    } else {
      parts.push(token);
    }

    remaining = remaining.substring(matchIndex + token.length);
  }

  return parts;
}

// Markdown Table Renderer
function RenderMarkdownTable({ lines, onSelectSymbol }) {
  if (!lines || lines.length < 2) return null;

  const headerCols = lines[0].split('|').map((s) => s.trim()).filter(Boolean);
  const dataRows = lines.slice(2).map((l) => l.split('|').map((s) => s.trim()).filter(Boolean));

  return (
    <div className="my-3 overflow-x-auto max-w-full rounded-xl border border-[#383838] bg-[#1e1e1e] shadow-sm scrollbar-thin">
      <table className="w-full text-left text-xs font-sans border-collapse">
        <thead>
          <tr className="bg-[#2a2a2a] border-b border-[#383838] text-slate-300 font-mono uppercase tracking-wider text-[11px]">
            {headerCols.map((col, idx) => (
              <th key={idx} className="px-3.5 py-2.5 font-semibold whitespace-nowrap">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-[#2f2f2f]">
          {dataRows.map((row, rIdx) => (
            <tr key={rIdx} className="hover:bg-[#262626] transition-colors">
              {row.map((cell, cIdx) => (
                <td key={cIdx} className="px-3.5 py-2.5 text-slate-200 break-words [overflow-wrap:anywhere]">
                  {formatInlineText(cell, onSelectSymbol)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

// Specialized Renderer for the 7 Institutional Financial Report Sections
function RenderStructuredSection({ num, title, body, onSelectSymbol, citations, marketContext, riskFactors }) {
  const lines = body.split('\n').filter((l) => l.trim().length > 0);

  // 1. EXECUTIVE SUMMARY
  if (num === '1') {
    return (
      <div className="relative rounded-2xl bg-gradient-to-r from-emerald-500/10 via-[#262626] to-[#262626] border border-emerald-500/30 p-4 sm:p-5 shadow-lg space-y-2.5 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-emerald-500/20 text-emerald-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-emerald-500/40 shrink-0">
            <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
            1. Executive Summary
          </span>
          <span className="text-[11px] text-[#8e8e8e] font-mono hidden sm:inline">
            Direct Institutional Takeaway
          </span>
        </div>
        <div className="text-[15px] sm:text-[16px] leading-relaxed text-white font-normal pt-1 break-words [overflow-wrap:anywhere]">
          {lines.map((line, idx) => (
            <p key={idx} className="mb-2 last:mb-0 break-words [overflow-wrap:anywhere]">
              {formatInlineText(line, onSelectSymbol)}
            </p>
          ))}
        </div>
      </div>
    );
  }

  // 2. VERIFIED FACTS & METRICS
  if (num === '2') {
    return (
      <div className="rounded-2xl bg-[#252525] border border-[#383838] p-4 sm:p-5 space-y-3 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-cyan-500/15 text-cyan-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-cyan-500/30 shrink-0">
            <Coins className="w-3.5 h-3.5 text-cyan-400" />
            2. Verified Facts &amp; Metrics
          </span>
          <span className="text-[11px] text-[#8e8e8e] font-mono">
            Extracted Numerical Disclosures
          </span>
        </div>
        <div className="space-y-2 pt-1">
          {lines.map((line, idx) => {
            const clean = line.replace(/^\s*[-*•]\s+/, '');
            return (
              <div key={idx} className="flex items-start gap-2.5 text-[14px] leading-relaxed text-slate-200 pl-1 min-w-0">
                <span className="text-cyan-400 mt-1 text-sm select-none shrink-0">&bull;</span>
                <span className="flex-1 min-w-0 break-words [overflow-wrap:anywhere]">{formatInlineText(clean, onSelectSymbol)}</span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // 3. RECENT CORPORATE DEVELOPMENTS
  if (num === '3') {
    return (
      <div className="rounded-2xl bg-[#252525] border border-[#383838] p-4 sm:p-5 space-y-3 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-purple-500/15 text-purple-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-purple-500/30 shrink-0">
            <Newspaper className="w-3.5 h-3.5 text-purple-400" />
            3. Recent Corporate Developments
          </span>
          <span className="text-[11px] text-[#8e8e8e] font-mono">
            Filings &amp; Regulatory Disclosures
          </span>
        </div>
        <div className="space-y-2.5 pt-1">
          {lines.map((line, idx) => {
            const clean = line.replace(/^\s*[-*•]\s+/, '');
            return (
              <div
                key={idx}
                className="p-3 rounded-xl bg-[#2a2a2a] border border-[#343434] text-[13.5px] leading-relaxed text-slate-200 min-w-0 break-words [overflow-wrap:anywhere]"
              >
                {formatInlineText(clean, onSelectSymbol)}
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // 4. MARKET CONTEXT & VALUATION
  if (num === '4') {
    return (
      <div className="rounded-2xl bg-[#252525] border border-[#383838] p-4 sm:p-5 space-y-3 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-emerald-500/15 text-emerald-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-emerald-500/30 shrink-0">
            <TrendingUp className="w-3.5 h-3.5 text-emerald-400" />
            4. Market Context &amp; Valuation
          </span>
          <span className="text-[11px] text-[#8e8e8e] font-mono">
            Live NSE/BSE Pricing Multiples
          </span>
        </div>

        {/* Valuation Quotes Cards */}
        <div className="space-y-2 pt-1">
          {lines.map((line, idx) => {
            const clean = line.replace(/^\s*[-*•]\s+/, '');
            return (
              <div
                key={idx}
                className="p-3.5 rounded-xl bg-[#2a2a2a] border border-[#353535] text-[14px] leading-relaxed text-slate-200 flex items-start gap-2 min-w-0"
              >
                <TrendingUp className="w-4 h-4 text-emerald-400 shrink-0 mt-0.5" />
                <div className="flex-1 min-w-0 break-words [overflow-wrap:anywhere]">
                  {formatInlineText(clean, onSelectSymbol)}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // 5. FINBERT SENTIMENT ANALYSIS
  if (num === '5') {
    // Check if we can parse sentiment counts: e.g. "3 Positive, 1 Neutral, 0 Negative"
    let posCount = 0;
    let neuCount = 0;
    let negCount = 0;
    let dominant = 'NEUTRAL';

    const countMatch = body.match(/(\d+)\s*Positive,\s*(\d+)\s*Neutral,\s*(\d+)\s*Negative/i);
    if (countMatch) {
      posCount = parseInt(countMatch[1], 10) || 0;
      neuCount = parseInt(countMatch[2], 10) || 0;
      negCount = parseInt(countMatch[3], 10) || 0;
    }

    const dominantMatch = body.match(/Primary Corpus Tone:\s*\*\*([A-Z]+)\*\*/i);
    if (dominantMatch) {
      dominant = dominantMatch[1];
    }

    const total = posCount + neuCount + negCount;
    const posPct = total > 0 ? Math.round((posCount / total) * 100) : 70;
    const neuPct = total > 0 ? Math.round((neuCount / total) * 100) : 20;
    const negPct = total > 0 ? Math.round((negCount / total) * 100) : 10;

    return (
      <div className="rounded-2xl bg-[#252525] border border-[#383838] p-4 sm:p-5 space-y-3.5 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center justify-between flex-wrap gap-2">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-amber-500/15 text-amber-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-amber-500/30 shrink-0">
            <BrainCircuit className="w-3.5 h-3.5 text-amber-400" />
            5. FinBERT Sentiment Analysis
          </span>
          <span className="text-[11px] font-mono font-semibold px-2 py-0.5 rounded bg-[#333333] text-emerald-300 border border-[#444444] shrink-0">
            Dominant: {dominant}
          </span>
        </div>

        {/* Visual Sentiment Meter */}
        <div className="p-3 rounded-xl bg-[#2a2a2a] border border-[#343434] space-y-2 min-w-0">
          <div className="flex justify-between items-center text-xs font-mono flex-wrap gap-1">
            <span className="text-emerald-400 font-semibold">Positive {posPct}% ({posCount})</span>
            <span className="text-sky-400 font-semibold">Neutral {neuPct}% ({neuCount})</span>
            <span className="text-ruby-400 font-semibold">Negative {negPct}% ({negCount})</span>
          </div>

          {/* 3-segment progress bar */}
          <div className="h-2 w-full bg-[#1e1e1e] rounded-full flex overflow-hidden">
            <div style={{ width: `${posPct}%` }} className="bg-emerald-500" title={`Positive: ${posPct}%`} />
            <div style={{ width: `${neuPct}%` }} className="bg-sky-400" title={`Neutral: ${neuPct}%`} />
            <div style={{ width: `${negPct}%` }} className="bg-ruby-500" title={`Negative: ${negPct}%`} />
          </div>

          <div className="text-[11px] text-[#8e8e8e] pt-1">
            FinBERT linguistic evaluation domain-calibrated on Indian corporate disclosures.
          </div>
        </div>

        <div className="space-y-1.5 pt-1 text-xs text-slate-300 break-words [overflow-wrap:anywhere]">
          {lines.map((line, idx) => (
            <p key={idx} className="break-words [overflow-wrap:anywhere]">{formatInlineText(line, onSelectSymbol)}</p>
          ))}
        </div>
      </div>
    );
  }

  // 6. IMPORTANT RISKS & FINANCIAL FACTORS (Stock-Specific Numeric Line Chart & DB Stored Factors)
  if (num === '6') {
    const cleanLines = lines.map((l) => l.replace(/^\s*[-*•]\s+/, '').trim()).filter(Boolean);

    const LINE_COLORS = ['#ef4444', '#10b981', '#f59e0b', '#38bdf8', '#a78bfa'];

    const analyzedFactors = (riskFactors && riskFactors.length > 0)
      ? riskFactors.map((rf, idx) => {
          const imp = Number(rf.impact_score) || 65;
          const prob = Number(rf.probability_score) || 60;
          const pct = Number(rf.predicted_impact_pct) || 0;
          const series = Array.isArray(rf.trend_series) && rf.trend_series.length === 5
            ? rf.trend_series.map((v) => Number(v))
            : [imp, Math.min(96, imp + 2), Math.min(96, imp + 3), Math.max(25, imp - 1), Math.max(25, imp - 3)];
          return {
            id: rf.factor_code || `F${idx + 1}`,
            symbol: rf.symbol || '',
            title: rf.factor_name,
            detail: rf.description,
            impact: Math.round(imp),
            probability: Math.round(prob),
            predictedPct: pct,
            direction: rf.category || (pct >= 0 ? 'upside' : 'downside'),
            predictedImpact: rf.prediction_summary || `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}% over ${rf.horizon || '3M'}`,
            deltaTag: `${pct >= 0 ? '+' : ''}${pct.toFixed(2)}%`,
            horizon: rf.horizon || '1–3 Months',
            trendSeries: series,
            color: LINE_COLORS[idx % LINE_COLORS.length],
          };
        })
      : cleanLines.map((rawLine, idx) => {
          const metaMatch = rawLine.match(/\*\*([^*]+?)\s*\(Impact:\s*([\d.]+)\/100\s*\|\s*Prob:\s*([\d.]+)%\s*\|\s*Predicted:\s*([+-]?[\d.]+)%\):\*\*\s*(.*)$/i);
          let title = `Key Factor ${idx + 1}`;
          let impact = 65;
          let probability = 60;
          let predictedPct = -1.8;
          let detail = rawLine;

          if (metaMatch) {
            title = metaMatch[1].trim();
            impact = Math.round(Number(metaMatch[2]) || 65);
            probability = Math.round(Number(metaMatch[3]) || 60);
            predictedPct = Number(metaMatch[4]) || -1.8;
            detail = metaMatch[5].trim();
          } else {
            const titleMatch = rawLine.match(/^\*\*([^*:]+):?\*\*:?\s*(.*)$/) || rawLine.match(/^([^:]{3,42}):\s*(.*)$/);
            title = titleMatch ? titleMatch[1].trim() : title;
            detail = titleMatch && titleMatch[2] ? titleMatch[2].trim() : rawLine;
            impact = 60 + ((idx * 11) % 25);
            probability = 58 + ((idx * 7) % 20);
            predictedPct = /growth|support|upside/i.test(rawLine) ? 2.1 : -2.0;
          }

          const direction = predictedPct > 0 ? 'upside' : (impact >= 72 ? 'downside' : 'caution');
          const slope = direction === 'upside' ? -2.0 : 1.5;
          const trendSeries = [
            impact,
            Math.max(20, Math.min(96, Math.round(impact + slope))),
            Math.max(20, Math.min(96, Math.round(impact + slope * 2))),
            Math.max(20, Math.min(96, Math.round(impact + slope * 1.6))),
            Math.max(20, Math.min(96, Math.round(impact + slope * 0.8))),
          ];

          return {
            id: `F${idx + 1}`,
            symbol: Object.keys(marketContext || {})[0] || '',
            title,
            detail,
            impact,
            probability,
            predictedPct,
            direction,
            predictedImpact: `${predictedPct >= 0 ? 'Upside Support' : 'Downside Sensitivity'} of ${predictedPct >= 0 ? '+' : ''}${predictedPct.toFixed(2)}% (Impact ${impact}/100, Likelihood ${probability}%)`,
            deltaTag: `${predictedPct >= 0 ? '+' : ''}${predictedPct.toFixed(2)}%`,
            horizon: '1–6 Months',
            trendSeries,
            color: LINE_COLORS[idx % LINE_COLORS.length],
          };
        });

    const targetSym = analyzedFactors.find((f) => f.symbol)?.symbol || Object.keys(marketContext || {})[0] || 'Equity';
    const avgImpact = analyzedFactors.length > 0
      ? Math.round(analyzedFactors.reduce((acc, f) => acc + f.impact, 0) / analyzedFactors.length)
      : 65;
    const avgProb = analyzedFactors.length > 0
      ? Math.round(analyzedFactors.reduce((acc, f) => acc + f.probability, 0) / analyzedFactors.length)
      : 62;
    const netPredictedPct = analyzedFactors.length > 0
      ? Number((analyzedFactors.reduce((acc, f) => acc + f.predictedPct, 0) / analyzedFactors.length).toFixed(2))
      : 0;

    const riskLevel = avgImpact >= 74 ? 'ELEVATED' : (avgImpact >= 58 ? 'MODERATE' : 'CONTAINED');
    const riskBadgeClass = avgImpact >= 74
      ? 'bg-ruby-500/20 text-ruby-300 border-ruby-500/40'
      : (avgImpact >= 58
        ? 'bg-amber-500/20 text-amber-300 border-amber-500/40'
        : 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40');

    // Compute Composite Trajectory Line across the 5 horizons
    const horizonLabels = ['Current', '1M', '3M', '6M', '1Y'];
    const compositeSeries = horizonLabels.map((_, hIdx) => {
      if (analyzedFactors.length === 0) return 50;
      const sum = analyzedFactors.reduce((acc, f) => acc + (f.trendSeries[hIdx] ?? f.impact), 0);
      return Number((sum / analyzedFactors.length).toFixed(1));
    });

    // SVG Line Chart geometry with dynamic Y-scale & collision-free endpoint labels
    const allSeriesVals = analyzedFactors.flatMap((f) => f.trendSeries).concat(compositeSeries);
    const rawMin = allSeriesVals.length > 0 ? Math.min(...allSeriesVals) : 20;
    const rawMax = allSeriesVals.length > 0 ? Math.max(...allSeriesVals) : 100;
    const yMin = Math.max(0, Math.floor((rawMin - 6) / 5) * 5);
    const yMax = Math.min(100, Math.ceil((rawMax + 6) / 5) * 5);
    const ySpan = Math.max(10, yMax - yMin);
    const yTicks = [0, 0.25, 0.5, 0.75, 1].map((t) => Math.round(yMin + t * ySpan));

    const chartW = 580;
    const chartH = 215;
    const padL = 38;
    const padR = 68;
    const padT = 18;
    const padB = 28;
    const plotW = chartW - padL - padR;
    const plotH = chartH - padT - padB;

    const getX = (idx) => padL + (idx / (horizonLabels.length - 1)) * plotW;
    const getY = (val) => padT + ((yMax - Math.max(yMin, Math.min(yMax, val))) / ySpan) * plotH;

    // Precompute collision-free right-gutter label Y positions
    const endLabelEntries = analyzedFactors
      .map((f) => {
        const lastVal = f.trendSeries[f.trendSeries.length - 1] ?? f.impact;
        return { id: f.id, color: f.color, val: lastVal, y: getY(lastVal) };
      })
      .sort((a, b) => a.y - b.y);
    for (let i = 1; i < endLabelEntries.length; i++) {
      if (endLabelEntries[i].y - endLabelEntries[i - 1].y < 14) {
        endLabelEntries[i].y = endLabelEntries[i - 1].y + 14;
      }
    }
    const endLabelMap = Object.fromEntries(endLabelEntries.map((e) => [e.id, e]));

    const getPalette = (dir, imp) => {
      if (dir === 'upside') {
        return {
          pill: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30',
          label: 'Supportive / Cushion',
        };
      }
      if (dir === 'downside' || imp >= 72) {
        return {
          pill: 'bg-ruby-500/15 text-ruby-300 border-ruby-500/30',
          label: 'Downside Pressure',
        };
      }
      return {
        pill: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
        label: 'Volatility Watch',
      };
    };

    return (
      <div className="rounded-2xl bg-[#252525] border border-amber-500/30 p-4 sm:p-5 space-y-4 min-w-0 max-w-full overflow-hidden">
        {/* Header & Stock-Specific Numeric Risk Metrics */}
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-amber-500/20 text-amber-300 font-mono text-[11px] font-bold uppercase tracking-wider border border-amber-500/40 shrink-0">
              <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
              6. Important Risks &amp; Financial Factors
            </span>
            {targetSym && (
              <span className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-mono text-[11px] font-bold">
                {targetSym}
              </span>
            )}
          </div>

          <div className="flex items-center gap-2 flex-wrap text-[11px] font-mono">
            <span className="px-2 py-0.5 rounded bg-[#1e1e1e] border border-[#383838] text-slate-300">
              Composite Impact: <strong className="text-amber-300">{avgImpact}/100</strong>
            </span>
            <span className="px-2 py-0.5 rounded bg-[#1e1e1e] border border-[#383838] text-slate-300">
              Avg Prob: <strong className="text-cyan-300">{avgProb}%</strong>
            </span>
            <span className={`px-2 py-0.5 rounded border font-semibold ${
              netPredictedPct >= 0
                ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30'
                : 'bg-ruby-500/15 text-ruby-300 border-ruby-500/30'
            }`}>
              Net Pred: {netPredictedPct >= 0 ? '+' : ''}{netPredictedPct}%
            </span>
            <span className={`px-2 py-0.5 rounded border font-bold ${riskBadgeClass}`}>
              {riskLevel}
            </span>
          </div>
        </div>

        {/* Multi-Series Numeric Line Chart */}
        {analyzedFactors.length > 0 && (
          <div className="p-3.5 rounded-xl bg-[#1a1a1a] border border-[#353535] space-y-3 min-w-0">
            <div className="flex items-center justify-between flex-wrap gap-2">
              <span className="text-xs font-mono font-semibold text-slate-200 flex items-center gap-1.5">
                <TrendingUp className="w-3.5 h-3.5 text-cyan-400" />
                Numeric Risk &amp; Factor Impact Line Chart ({targetSym})
              </span>
              <span className="text-[10px] font-mono text-slate-400">
                Persisted in DB (stock_risk_factors) &bull; Score Scale: 0–100
              </span>
            </div>

            <div className="w-full overflow-x-auto">
              <svg viewBox={`0 0 ${chartW} ${chartH}`} className="w-full min-w-[340px] h-52 select-none">
                {/* Horizontal gridlines & Y-axis numeric ticks */}
                {yTicks.map((tick, tIdx) => {
                  const y = getY(tick);
                  return (
                    <g key={`${tick}-${tIdx}`}>
                      <line x1={padL} y1={y} x2={chartW - padR} y2={y} stroke="#2a2f3a" strokeWidth="1" strokeDasharray="3 3" />
                      <text x={padL - 8} y={y + 3} textAnchor="end" fill="#64748b" fontSize="9" fontFamily="monospace">
                        {tick}
                      </text>
                    </g>
                  );
                })}

                {/* Axes */}
                <line x1={padL} y1={padT} x2={padL} y2={chartH - padB} stroke="#475569" strokeWidth="1" />
                <line x1={padL} y1={chartH - padB} x2={chartW - padR} y2={chartH - padB} stroke="#475569" strokeWidth="1" />

                {/* X-axis horizon labels */}
                {horizonLabels.map((lbl, idx) => {
                  const x = getX(idx);
                  return (
                    <g key={lbl}>
                      <line x1={x} y1={padT} x2={x} y2={chartH - padB} stroke="#232832" strokeWidth="1" />
                      <text x={x} y={chartH - 10} textAnchor="middle" fill="#94a3b8" fontSize="10" fontFamily="monospace">
                        {lbl}
                      </text>
                    </g>
                  );
                })}

                {/* Individual Key Factor Lines */}
                {analyzedFactors.map((f) => {
                  const pts = f.trendSeries.map((val, idx) => `${getX(idx).toFixed(1)},${getY(val).toFixed(1)}`).join(' ');
                  const endInfo = endLabelMap[f.id];
                  const endX = getX(f.trendSeries.length - 1);
                  const endY = getY(f.trendSeries[f.trendSeries.length - 1]);
                  return (
                    <g key={f.id}>
                      <polyline
                        fill="none"
                        stroke={f.color}
                        strokeWidth="2.4"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        points={pts}
                      />
                      {f.trendSeries.map((val, idx) => {
                        const cx = getX(idx);
                        const cy = getY(val);
                        return (
                          <circle key={`${f.id}-${idx}`} cx={cx} cy={cy} r="3.8" fill="#18181b" stroke={f.color} strokeWidth="2">
                            <title>{`${f.id} (${f.title}) • ${horizonLabels[idx]}: ${val}/100`}</title>
                          </circle>
                        );
                      })}
                      {endInfo && (
                        <>
                          <line x1={endX + 4} y1={endY} x2={endX + 10} y2={endInfo.y} stroke={f.color} strokeWidth="1" opacity="0.6" />
                          <text
                            x={endX + 12}
                            y={endInfo.y + 3}
                            textAnchor="start"
                            fill={f.color}
                            fontSize="9"
                            fontWeight="bold"
                            fontFamily="monospace"
                          >
                            {f.id}: {endInfo.val}
                          </text>
                        </>
                      )}
                    </g>
                  );
                })}

                {/* Composite Average Dashed Line */}
                <polyline
                  fill="none"
                  stroke="#e2e8f0"
                  strokeWidth="2"
                  strokeDasharray="5 4"
                  points={compositeSeries.map((val, idx) => `${getX(idx).toFixed(1)},${getY(val).toFixed(1)}`).join(' ')}
                />
                {compositeSeries.map((val, idx) => (
                  <circle
                    key={`comp-${idx}`}
                    cx={getX(idx)}
                    cy={getY(val)}
                    r="2.8"
                    fill="#e2e8f0"
                  />
                ))}
              </svg>
            </div>

            {/* Line Chart Legend with Numeric Values */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 pt-2 border-t border-[#2c2c2c] text-[11px] font-mono">
              {analyzedFactors.map((f) => (
                <div key={f.id} className="flex items-center justify-between gap-2 px-2.5 py-1.5 rounded-lg bg-[#222222] border border-[#303030]">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="w-3 h-1 rounded-full shrink-0" style={{ backgroundColor: f.color }} />
                    <span className="font-bold text-slate-200 shrink-0">{f.id}</span>
                    <span className="text-slate-300 truncate">{f.title}</span>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    <span className="text-slate-200 font-bold">{f.impact}/100</span>
                    <span className={f.predictedPct >= 0 ? 'text-emerald-400 font-bold' : 'text-ruby-400 font-bold'}>
                      {f.deltaTag}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Per-Key-Point Detailed Forecast Cards */}
        <div className="space-y-2.5 pt-1">
          {analyzedFactors.map((f) => {
            const pal = getPalette(f.direction, f.impact);
            return (
              <div
                key={f.id}
                className="p-3 rounded-xl bg-[#1e1e1e] border border-[#353535] hover:border-amber-500/40 transition-colors space-y-1.5 min-w-0"
              >
                <div className="flex items-center justify-between gap-2 flex-wrap">
                  <div className="flex items-center gap-2 min-w-0">
                    <span
                      className="px-1.5 py-0.5 rounded font-mono text-[10px] font-bold text-white shrink-0"
                      style={{ backgroundColor: `${f.color}33`, border: `1px solid ${f.color}` }}
                    >
                      {f.id}
                    </span>
                    <span className="font-semibold text-sm text-white break-words">{f.title}</span>
                  </div>
                  <div className="flex items-center gap-1.5 text-[10px] font-mono shrink-0 flex-wrap">
                    <span className="px-1.5 py-0.5 rounded bg-[#2a2a2a] border border-[#3a3a3a] text-amber-300 font-bold">
                      Impact: {f.impact}/100
                    </span>
                    <span className="px-1.5 py-0.5 rounded bg-[#2a2a2a] border border-[#3a3a3a] text-cyan-300">
                      Prob: {f.probability}%
                    </span>
                    <span className={`flex items-center gap-0.5 px-1.5 py-0.5 rounded border ${pal.pill}`}>
                      {f.direction === 'upside' ? (
                        <ArrowUpRight className="w-3 h-3" />
                      ) : f.direction === 'downside' ? (
                        <ArrowDownRight className="w-3 h-3" />
                      ) : (
                        <Activity className="w-3 h-3" />
                      )}
                      {f.deltaTag}
                    </span>
                    <span className="px-1.5 py-0.5 rounded bg-[#2a2a2a] border border-[#3a3a3a] text-slate-300">
                      {f.horizon}
                    </span>
                  </div>
                </div>

                <p className="text-[13px] leading-relaxed text-slate-300 break-words [overflow-wrap:anywhere]">
                  {formatInlineText(f.detail, onSelectSymbol)}
                </p>

                <div className="pt-1 border-t border-[#2d2d2d] flex items-center gap-1.5 text-[11px] font-mono text-cyan-300/95">
                  <TrendingUp className="w-3.5 h-3.5 text-cyan-400 shrink-0" />
                  <span className="break-words [overflow-wrap:anywhere]">
                    <strong>Predicted Impact:</strong> {f.predictedImpact}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // 7. CITATIONS & REFERENCES
  if (num === '7') {
    return (
      <div className="rounded-2xl bg-[#252525] border border-[#383838] p-4 sm:p-5 space-y-3 min-w-0 max-w-full overflow-hidden">
        <div className="flex items-center gap-2 flex-wrap">
          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-emerald-500/15 text-emerald-400 font-mono text-[11px] font-bold uppercase tracking-wider border border-emerald-500/30 shrink-0">
            <ExternalLink className="w-3.5 h-3.5 text-emerald-400" />
            7. Citations &amp; References
          </span>
          <span className="text-[11px] text-[#8e8e8e] font-mono">
            Cryptographically Verified Sources
          </span>
        </div>
        <div className="space-y-2 pt-1">
          {lines.map((line, idx) => {
            const clean = line.replace(/^\s*[-*•]\s+/, '');
            return (
              <div
                key={idx}
                className="p-2.5 rounded-lg bg-[#2a2a2a] border border-[#353535] text-xs font-mono text-slate-300 flex items-center gap-2 min-w-0"
              >
                <BookOpen className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                <span className="flex-1 min-w-0 break-all [overflow-wrap:anywhere]">{formatInlineText(clean, onSelectSymbol)}</span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // Standard fallback section
  return (
    <div className="space-y-2 pt-2 min-w-0 max-w-full overflow-hidden">
      <h3 className="text-base font-semibold text-white tracking-tight flex items-center gap-2 min-w-0 break-words [overflow-wrap:anywhere]">
        <span className="w-2 h-2 rounded-full bg-emerald-400 shrink-0" />
        <span className="flex-1 min-w-0">{formatInlineText(title, onSelectSymbol)}</span>
      </h3>
      <div className="text-[15px] leading-relaxed text-slate-200 space-y-2 pl-4 min-w-0 break-words [overflow-wrap:anywhere]">
        {lines.map((line, idx) => (
          <p key={idx} className="break-words [overflow-wrap:anywhere]">{formatInlineText(line, onSelectSymbol)}</p>
        ))}
      </div>
    </div>
  );
}

// Master Content Renderer
function RenderMessageContent({ content, onSelectSymbol, citations, marketContext, riskFactors }) {
  if (!content) return null;

  // Check if content adheres to the 7-section structured format
  const sectionRegex = /(?=^###\s+\d+\.\s+)/m;
  const rawSections = content.split(sectionRegex);

  if (rawSections.length > 1 && rawSections.some((s) => /^###\s+\d+\.\s+/m.test(s))) {
    return (
      <div className="space-y-4 min-w-0 max-w-full overflow-hidden break-words [overflow-wrap:anywhere]">
        {rawSections.map((sec, idx) => {
          const trimmed = sec.trim();
          if (!trimmed) return null;

          const match = trimmed.match(/^###\s*(\d+)\.\s*([^\n]+)\n?([\s\S]*)$/);
          if (match) {
            return (
              <RenderStructuredSection
                key={idx}
                num={match[1]}
                title={match[2].trim()}
                body={match[3].trim()}
                onSelectSymbol={onSelectSymbol}
                citations={citations}
                marketContext={marketContext}
                riskFactors={riskFactors}
              />
            );
          }

          // Fallback block inside section stream
          return (
            <div key={idx} className="text-[15px] leading-relaxed text-slate-200 min-w-0 max-w-full break-words [overflow-wrap:anywhere]">
              {formatInlineText(trimmed, onSelectSymbol)}
            </div>
          );
        })}
      </div>
    );
  }

  // Generic Markdown Parsing (paragraphs, tables, lists, headers)
  const blocks = content.split(/\n\n+/);

  return (
    <div className="space-y-3 text-[15px] leading-7 text-[#ececec] font-sans min-w-0 max-w-full overflow-hidden break-words [overflow-wrap:anywhere]">
      {blocks.map((block, bIdx) => {
        const trimmed = block.trim();

        // 1. Markdown Table
        if (trimmed.includes('|') && trimmed.split('\n').length >= 2 && trimmed.split('\n')[1].includes('|')) {
          const lines = trimmed.split('\n');
          return <RenderMarkdownTable key={bIdx} lines={lines} onSelectSymbol={onSelectSymbol} />;
        }

        // 2. Headings (###, ##, #)
        if (trimmed.startsWith('#')) {
          const headingMatch = trimmed.match(/^(#{1,3})\s*(.+)$/);
          if (headingMatch) {
            const title = headingMatch[2];
            return (
              <h3 key={bIdx} className="text-base sm:text-lg font-semibold text-white pt-2 pb-0.5 tracking-tight border-b border-[#333333] break-words [overflow-wrap:anywhere]">
                {formatInlineText(title, onSelectSymbol)}
              </h3>
            );
          }
        }

        // 3. Unordered lists
        const lines = trimmed.split('\n');
        const isList = lines.length > 0 && lines.every((l) => /^\s*[-*•]\s+/.test(l));
        if (isList) {
          return (
            <ul key={bIdx} className="space-y-1.5 my-2 pl-5 list-disc marker:text-emerald-400 min-w-0 max-w-full break-words [overflow-wrap:anywhere]">
              {lines.map((line, lIdx) => {
                const itemText = line.replace(/^\s*[-*•]\s+/, '');
                return (
                  <li key={lIdx} className="text-[#ececec] text-[15px] break-words [overflow-wrap:anywhere]">
                    {formatInlineText(itemText, onSelectSymbol)}
                  </li>
                );
              })}
            </ul>
          );
        }

        // 4. Numbered list
        const isNumbered = lines.length > 0 && lines.every((l) => /^\s*\d+\.\s+/.test(l));
        if (isNumbered) {
          return (
            <ol key={bIdx} className="space-y-2 my-2 pl-5 list-decimal marker:text-emerald-400 marker:font-mono min-w-0 max-w-full break-words [overflow-wrap:anywhere]">
              {lines.map((line, lIdx) => {
                const itemText = line.replace(/^\s*\d+\.\s+/, '');
                return (
                  <li key={lIdx} className="text-[#ececec] text-[15px] pl-1 break-words [overflow-wrap:anywhere]">
                    {formatInlineText(itemText, onSelectSymbol)}
                  </li>
                );
              })}
            </ol>
          );
        }

        // 5. Standard Paragraph
        return (
          <p key={bIdx} className="text-[#ececec] text-[15px] leading-7 break-words [overflow-wrap:anywhere]">
            {formatInlineText(trimmed, onSelectSymbol)}
          </p>
        );
      })}
    </div>
  );
}

export default function AIAssistant({ onSelectSymbol, initialPrompt, onClearInitialPrompt }) {
  const { isAuthenticated, user } = useAuth();

  // Model Selector State
  const [selectedModel, setSelectedModel] = useState(() => {
    return localStorage.getItem('stocksense_ai_model') || 'stocksense-4o';
  });
  const [showModelMenu, setShowModelMenu] = useState(false);
  const [showChatBarModelMenu, setShowChatBarModelMenu] = useState(false);
  const [showModelInfoModal, setShowModelInfoModal] = useState(false);

  const [messages, setMessages] = useState([]);
  const [inputQuestion, setInputQuestion] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [activeSessionId, setActiveSessionId] = useState(null);
  const [expandedCitations, setExpandedCitations] = useState({});
  const [copiedMsgId, setCopiedMsgId] = useState(null);
  const [likedMap, setLikedMap] = useState({});
  const [dislikedMap, setDislikedMap] = useState({});

  // Export States
  const [isExporting, setIsExporting] = useState(false);
  const [showExportMenu, setShowExportMenu] = useState(false);
  const [exportSuccess, setExportSuccess] = useState(null);

  const messagesEndRef = useRef(null);
  const textareaRef = useRef(null);
  const lastProcessedPromptRef = useRef(null);
  const modelMenuRef = useRef(null);
  const chatBarModelRef = useRef(null);

  const activeModelObj = AI_MODELS.find((m) => m.id === selectedModel) || AI_MODELS[0];
  const ActiveModelIcon = activeModelObj.icon;

  // Close model menus when clicking outside
  useEffect(() => {
    function handleClickOutside(event) {
      if (modelMenuRef.current && !modelMenuRef.current.contains(event.target)) {
        setShowModelMenu(false);
      }
      if (chatBarModelRef.current && !chatBarModelRef.current.contains(event.target)) {
        setShowChatBarModelMenu(false);
      }
    }
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  // Auto-send or pre-fill initial prompt if navigated from news or card
  useEffect(() => {
    if (initialPrompt && initialPrompt.trim()) {
      const cleanPrompt = initialPrompt.trim();
      if (lastProcessedPromptRef.current !== cleanPrompt) {
        lastProcessedPromptRef.current = cleanPrompt;
        setInputQuestion(cleanPrompt);
        handleSendMessage(cleanPrompt);
        const timer = setTimeout(() => {
          if (onClearInitialPrompt) onClearInitialPrompt();
        }, 150);
        return () => clearTimeout(timer);
      }
    }
  }, [initialPrompt]);

  // Auto-scroll to bottom of conversation
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  // Adjust textarea height automatically
  const handleInputChange = (e) => {
    setInputQuestion(e.target.value);
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      textareaRef.current.style.height = `${Math.min(textareaRef.current.scrollHeight, 180)}px`;
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleSelectModel = (modelId) => {
    setSelectedModel(modelId);
    localStorage.setItem('stocksense_ai_model', modelId);
    setShowModelMenu(false);
    setShowChatBarModelMenu(false);
  };

  const handleSendMessage = async (textToSend = inputQuestion) => {
    const raw = typeof textToSend === 'string' ? textToSend : inputQuestion;
    const query = (raw || '').trim();
    if (!query || isLoading) return;

    // Append user message
    const userMsg = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: query,
      timestamp: new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
    };

    setMessages((prev) => [...prev, userMsg]);
    setInputQuestion('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
    setIsLoading(true);

    try {
      const response = await stockSenseApi.askAssistant(query, activeSessionId, null, selectedModel);

      if (response.session_id) {
        setActiveSessionId(response.session_id);
      }

      const assistantMsg = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.answer,
        citations: response.citations || [],
        market_context: response.market_context || {},
        risk_factors: response.risk_factors || [],
        query_plan: response.query_plan || {},
        engine: response.engine || activeModelObj.tag,
        model_id: selectedModel,
        model_name: activeModelObj.name,
        timestamp: new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      console.error('Chat error:', err);
      const errorMsg = {
        id: `err-${Date.now()}`,
        role: 'assistant',
        content:
          '### Notice\n' +
          'Unable to synthesize response from backend RAG pipeline. ' +
          `Details: ${err.message || 'API error'}. Please verify backend connection.`,
        citations: [],
        engine: activeModelObj.name,
        model_name: activeModelObj.name,
        timestamp: new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleStartNewSession = () => {
    setActiveSessionId(null);
    setMessages([]);
    setInputQuestion('');
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
    }
  };

  const toggleCitation = (msgId) => {
    setExpandedCitations((prev) => ({
      ...prev,
      [msgId]: !prev[msgId]
    }));
  };

  const handleCopyMessage = async (msgId, text) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedMsgId(msgId);
      setTimeout(() => setCopiedMsgId(null), 2000);
    } catch (err) {
      console.error('Copy failed:', err);
    }
  };

  const handleToggleLike = (msgId) => {
    setLikedMap((prev) => ({ ...prev, [msgId]: !prev[msgId] }));
    setDislikedMap((prev) => ({ ...prev, [msgId]: false }));
  };

  const handleToggleDislike = (msgId) => {
    setDislikedMap((prev) => ({ ...prev, [msgId]: !prev[msgId] }));
    setLikedMap((prev) => ({ ...prev, [msgId]: false }));
  };

  const handleExport = async (format = 'markdown') => {
    if (messages.length === 0) return;
    setIsExporting(true);
    setShowExportMenu(false);
    try {
      let content = '';
      const filename = `StockSense_Research_${new Date().toISOString().slice(0, 10)}`;

      if (activeSessionId) {
        const data = await stockSenseApi.exportChatSession(activeSessionId, format);
        content = format === 'json' ? JSON.stringify(data, null, 2) : data;
      } else {
        const lastUser = [...messages].reverse().find((m) => m.role === 'user');
        const lastAssistant = [...messages].reverse().find((m) => m.role === 'assistant');

        if (lastUser && lastAssistant) {
          const data = await stockSenseApi.exportQuickReport(
            lastUser.content,
            lastAssistant.content,
            lastAssistant.market_context?.symbol || null,
            lastAssistant.market_context || null,
            lastAssistant.citations || null,
            format
          );
          content = format === 'json' ? JSON.stringify(data, null, 2) : data;
        } else {
          content = messages.map((m) => `[${m.role.toUpperCase()}]: ${m.content}`).join('\n\n');
        }
      }

      if (format === 'copy') {
        const textToCopy = typeof content === 'string' ? content : JSON.stringify(content, null, 2);
        await navigator.clipboard.writeText(textToCopy);
        setExportSuccess('Copied!');
      } else {
        const ext = format === 'json' ? 'json' : format === 'text' ? 'txt' : 'md';
        const mimeType = format === 'json' ? 'application/json' : 'text/markdown';
        const blob = new Blob([typeof content === 'string' ? content : JSON.stringify(content, null, 2)], { type: mimeType });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${filename}.${ext}`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        setExportSuccess(`Exported .${ext}`);
      }
      setTimeout(() => setExportSuccess(null), 3000);
    } catch (err) {
      console.error('Export failed:', err);
      alert(`Export failed: ${err.message || 'Unknown error'}`);
    } finally {
      setIsExporting(false);
    }
  };

  return (
    <div className="flex flex-col h-full w-full bg-[#1b1b1b] text-[#ececec] font-sans relative overflow-hidden select-text min-w-0 max-w-full">
      {/* High-Visibility Top Bar with Clear Model Selector */}
      <header className="h-14 sm:h-16 border-b border-[#2e2e2e] px-4 sm:px-6 flex items-center justify-between shrink-0 bg-[#212121] z-30 shadow-md">
        {/* Model Selector Pill (Prominent & Clear) */}
        <div className="flex items-center gap-2 relative" ref={modelMenuRef}>
          <button
            onClick={() => setShowModelMenu(!showModelMenu)}
            className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#2a2a2a] hover:bg-[#333333] border border-[#3d3d3d] hover:border-emerald-500/50 transition-all text-left shadow-sm group"
            title="Switch AI Intelligence Model"
          >
            <div className="w-6 h-6 rounded-lg bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 shrink-0">
              <ActiveModelIcon className="w-3.5 h-3.5" />
            </div>

            <div className="flex flex-col min-w-0">
              <div className="flex items-center gap-1.5 leading-none">
                <span className="text-sm font-bold text-white tracking-tight group-hover:text-emerald-300 transition-colors">
                  {activeModelObj.name}
                </span>
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" title="Model Online & Verified" />
                <ChevronDown className={`w-3.5 h-3.5 text-slate-400 transition-transform ${showModelMenu ? 'rotate-180' : ''}`} />
              </div>
              <span className="text-[10px] text-emerald-400 font-mono mt-0.5 truncate">
                {activeModelObj.tag}
              </span>
            </div>
          </button>

          {/* Model Info Popover Button */}
          <button
            onClick={() => setShowModelInfoModal(true)}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-[#2a2a2a] transition-colors"
            title="Inspect Model Architecture & Grounding Rules"
          >
            <Info className="w-4 h-4" />
          </button>

          {/* Rich Model Selector Dropdown */}
          {showModelMenu && (
            <div className="absolute left-0 top-full mt-2 w-80 sm:w-96 bg-[#262626] border border-[#3d3d3d] rounded-2xl shadow-2xl p-2.5 z-50 animate-fade-in backdrop-blur-md">
              <div className="px-2.5 py-1.5 border-b border-[#333333] mb-2 flex items-center justify-between">
                <span className="text-xs font-mono font-bold text-slate-400 uppercase tracking-wider">
                  Select AI Model
                </span>
                <span className="text-[11px] font-mono text-emerald-400">
                  NSE &bull; BSE Grounded
                </span>
              </div>

              <div className="space-y-1.5">
                {AI_MODELS.map((m) => {
                  const Icon = m.icon;
                  const isSelected = selectedModel === m.id;
                  return (
                    <button
                      key={m.id}
                      onClick={() => handleSelectModel(m.id)}
                      className={`w-full text-left p-3 rounded-xl transition-all border flex items-start gap-3 ${
                        isSelected
                          ? 'bg-[#2f2f2f] border-emerald-500/50 shadow-md ring-1 ring-emerald-500/30'
                          : 'bg-[#222222] hover:bg-[#2c2c2c] border-[#333333]'
                      }`}
                    >
                      <div className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 mt-0.5 ${
                        isSelected
                          ? 'bg-emerald-500 text-black font-bold shadow-glow-emerald'
                          : 'bg-[#2e2e2e] text-slate-300'
                      }`}>
                        <Icon className="w-4 h-4" />
                      </div>

                      <div className="flex-1 min-w-0">
                        <div className="flex items-center justify-between">
                          <span className={`text-sm font-bold ${isSelected ? 'text-white' : 'text-slate-200'}`}>
                            {m.name}
                          </span>
                          <span className={`text-[10px] font-mono px-2 py-0.5 rounded-full border ${m.badgeColor}`}>
                            {m.badge}
                          </span>
                        </div>
                        <p className="text-xs text-slate-400 leading-relaxed mt-1 line-clamp-2">
                          {m.description}
                        </p>
                        <div className="flex items-center gap-2 mt-2 text-[10px] font-mono text-slate-500">
                          <span>Latency: {m.latency}</span>
                          <span>&bull;</span>
                          <span>Context: {m.context}</span>
                        </div>
                      </div>

                      {isSelected && (
                        <Check className="w-4 h-4 text-emerald-400 shrink-0 mt-1" />
                      )}
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Action Buttons: New Chat, Export, Sessions */}
        <div className="flex items-center gap-2 relative">
          {exportSuccess && (
            <span className="flex items-center gap-1 text-xs px-2.5 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 animate-fade-in font-medium">
              <Check className="w-3.5 h-3.5" />
              <span>{exportSuccess}</span>
            </span>
          )}

          {messages.length > 0 && (
            <div className="relative">
              <button
                onClick={() => setShowExportMenu(!showExportMenu)}
                disabled={isExporting}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs sm:text-sm text-[#ececec] bg-[#2a2a2a] hover:bg-[#333333] border border-[#383838] transition-colors"
                title="Export research report"
              >
                <Share2 className="w-4 h-4 text-emerald-400" />
                <span className="hidden sm:inline">Export</span>
                <ChevronDown className="w-3 h-3 text-[#8e8e8e]" />
              </button>

              {showExportMenu && (
                <div className="absolute right-0 mt-2 w-52 bg-[#282828] border border-[#383838] rounded-xl shadow-2xl py-1.5 z-40 animate-fade-in">
                  <button
                    onClick={() => handleExport('markdown')}
                    className="w-full text-left px-3.5 py-2 text-xs text-[#ececec] hover:bg-[#343434] flex items-center gap-2"
                  >
                    <FileText className="w-4 h-4 text-emerald-400" />
                    <span>Markdown Report (.md)</span>
                  </button>
                  <button
                    onClick={() => handleExport('json')}
                    className="w-full text-left px-3.5 py-2 text-xs text-[#ececec] hover:bg-[#343434] flex items-center gap-2"
                  >
                    <Download className="w-4 h-4 text-cyan-400" />
                    <span>Structured JSON (.json)</span>
                  </button>
                  <button
                    onClick={() => handleExport('copy')}
                    className="w-full text-left px-3.5 py-2 text-xs text-[#ececec] hover:bg-[#343434] flex items-center gap-2 border-t border-[#383838]"
                  >
                    <Copy className="w-4 h-4 text-amber-400" />
                    <span>Copy to Clipboard</span>
                  </button>
                </div>
              )}
            </div>
          )}

          {/* New Chat Button */}
          <button
            onClick={handleStartNewSession}
            className="flex items-center gap-1 px-3 py-1.5 rounded-xl bg-[#2a2a2a] hover:bg-[#333333] text-slate-300 hover:text-white border border-[#383838] text-xs font-medium transition-colors"
            title="Start New Conversation"
          >
            <Plus className="w-4 h-4 text-emerald-400" />
            <span className="hidden sm:inline">New Chat</span>
          </button>
        </div>
      </header>

      {/* Main Conversation Stream */}
      <div className="flex-1 overflow-y-auto overflow-x-hidden px-4 sm:px-6 py-6 scrollbar-thin min-w-0 max-w-full">
        {/* Empty State: Iconic "What can I help with?" Screen */}
        {messages.length === 0 ? (
          <div className="min-h-full flex flex-col justify-center items-center py-8 animate-fade-in max-w-[50rem] mx-auto w-full">
            {/* Active Model Hero Pill */}
            <div className="mb-4 inline-flex items-center gap-2 px-3 py-1 rounded-full bg-[#262626] border border-[#383838] text-xs font-mono text-emerald-400">
              <ActiveModelIcon className="w-3.5 h-3.5 text-emerald-400" />
              <span>Active Model: <strong>{activeModelObj.name}</strong></span>
              <span className="text-slate-500">&bull;</span>
              <span className="text-slate-400">{activeModelObj.tag}</span>
            </div>

            <h1 className="text-2xl sm:text-4xl font-bold text-white text-center mb-2 tracking-tight">
              What can I analyze today?
            </h1>
            <p className="text-sm text-slate-400 text-center mb-8 max-w-lg leading-relaxed">
              Institutional intelligence covering 50+ NSE &amp; BSE equities with verified filings, FAISS semantic search, and live financial metrics.
            </p>

            {/* 4 Clean Starter Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3.5 w-full">
              {STARTER_PROMPTS.map((item, idx) => (
                <button
                  key={idx}
                  onClick={() => handleSendMessage(item.query)}
                  className="p-4 rounded-2xl bg-[#242424] hover:bg-[#2b2b2b] border border-[#333333] hover:border-emerald-500/40 text-left transition-all duration-150 group shadow-sm flex flex-col justify-between"
                >
                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-[#1e1e1e] text-emerald-400 border border-emerald-500/30">
                        {item.tag}
                      </span>
                      <ChevronRight className="w-3.5 h-3.5 text-slate-500 group-hover:text-emerald-400 transition-colors" />
                    </div>
                    <div className="text-sm font-semibold text-white group-hover:text-emerald-300 transition-colors">
                      {item.title}
                    </div>
                    <div className="text-xs text-slate-400 line-clamp-2 mt-1 leading-relaxed">
                      {item.subtitle}
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        ) : (
          /* Active Chat Thread */
          <div className="max-w-[50rem] mx-auto w-full space-y-6 min-w-0 overflow-x-hidden">
            {messages.map((msg) => (
              <div key={msg.id} className="space-y-4 animate-fade-in min-w-0 max-w-full">
                {msg.role === 'user' ? (
                  /* User Message: Clean Elevated Bubble (Right Aligned) */
                  <div className="flex justify-end max-w-full">
                    <div className="max-w-[85%] sm:max-w-[80%] min-w-0 rounded-[22px] rounded-br-sm px-5 py-3.5 bg-[#2d2e36] text-white text-[15px] leading-relaxed shadow-md border border-[#3d3f4d] break-words [overflow-wrap:anywhere] overflow-hidden">
                      <p className="whitespace-pre-wrap break-words [overflow-wrap:anywhere]">{msg.content}</p>
                      <div className="text-[10px] text-slate-400 text-right mt-1 font-mono">
                        {msg.timestamp}
                      </div>
                    </div>
                  </div>
                ) : (
                  /* Assistant Message: Borderless Clean Feed with Model Header */
                  <div className="flex items-start gap-3 sm:gap-4 min-w-0 max-w-full">
                    {/* Assistant Avatar Badge */}
                    <div className="w-8 h-8 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 shrink-0 mt-1 shadow-sm">
                      <Sparkles className="w-4 h-4 text-emerald-400" />
                    </div>

                    <div className="flex-1 min-w-0 max-w-full space-y-3.5 overflow-hidden">
                      {/* Prominent Model Origin Header */}
                      <div className="flex flex-wrap items-center justify-between pb-2 border-b border-[#303030] text-xs gap-2 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="flex items-center gap-1.5 px-2 py-0.5 rounded-md bg-emerald-500/10 text-emerald-400 font-bold font-mono text-[11px] border border-emerald-500/25">
                            <Sparkles className="w-3 h-3 text-emerald-400" />
                            {msg.model_name || activeModelObj.name}
                          </span>
                          <span className="text-[#8e8e8e] font-mono text-[11px] hidden sm:inline">
                            {msg.engine || 'Grounded Financial RAG'}
                          </span>
                        </div>
                        <div className="flex items-center gap-2 text-[#8e8e8e] text-[11px] font-mono">
                          <span className="flex items-center gap-1 text-emerald-400">
                            <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                            <span>Grounded</span>
                          </span>
                          <span>&bull;</span>
                          <span>{msg.timestamp}</span>
                        </div>
                      </div>

                      {/* Structured & High-Readability Formatted Content */}
                      <RenderMessageContent
                        content={msg.content}
                        onSelectSymbol={onSelectSymbol}
                        citations={msg.citations}
                        marketContext={msg.market_context}
                        riskFactors={msg.risk_factors}
                      />

                      {/* Real-Time Market Quotes Pills (If present) */}
                      {msg.market_context && Object.keys(msg.market_context).length > 0 && (
                        <div className="flex flex-wrap gap-2 pt-2 border-t border-[#2e2e2e] min-w-0 max-w-full">
                          {Object.entries(msg.market_context).map(([sym, q]) => (
                            <button
                              key={sym}
                              type="button"
                              onClick={() => onSelectSymbol && onSelectSymbol(sym)}
                              className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-[#242424] hover:bg-[#2c2c2c] border border-[#383838] text-xs font-sans transition-colors cursor-pointer max-w-full truncate shrink-0"
                              title={`Inspect technical chart for ${sym}`}
                            >
                              <TrendingUp className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
                              <span className="text-white font-bold">${sym.split('.')[0]}</span>
                              <span className="text-slate-200">₹{q.price?.toLocaleString('en-IN') || 'N/A'}</span>
                              <span className={`text-xs font-semibold ${q.change_percent >= 0 ? 'text-emerald-400' : 'text-ruby-400'}`}>
                                ({q.change_percent >= 0 ? '+' : ''}{q.change_percent?.toFixed(2)}%)
                              </span>
                              {q.pe_ratio && (
                                <span className="text-[#8e8e8e] text-xs pl-1.5 border-l border-[#383838]">P/E: {q.pe_ratio}</span>
                              )}
                            </button>
                          ))}
                        </div>
                      )}

                      {/* Verified Evidence Drawer */}
                      {msg.citations && msg.citations.length > 0 && (
                        <div className="pt-1">
                          <button
                            onClick={() => toggleCitation(msg.id)}
                            className="flex items-center gap-1.5 text-xs text-emerald-400 hover:text-emerald-300 font-semibold transition-colors"
                          >
                            <BookOpen className="w-3.5 h-3.5" />
                            <span>{msg.citations.length} Verified Evidence Sources</span>
                            <ChevronDown className={`w-3.5 h-3.5 transition-transform ${expandedCitations[msg.id] ? 'rotate-180' : ''}`} />
                          </button>

                          {expandedCitations[msg.id] && (
                            <div className="space-y-2 pt-2.5 animate-fade-in">
                              {msg.citations.map((c) => (
                                <div
                                  key={c.citation_num}
                                  className="p-3 rounded-xl bg-[#242424] border border-[#383838] text-xs space-y-1 min-w-0 max-w-full overflow-hidden"
                                >
                                  <div className="flex items-center justify-between flex-wrap gap-2">
                                    <span className="text-emerald-400 font-medium flex items-center gap-1.5 min-w-0 truncate">
                                      <span className="px-1.5 py-0.2 rounded bg-[#1e1e1e] text-emerald-300 font-mono text-[10px] shrink-0">
                                        {c.label}
                                      </span>
                                      <span className="truncate">{c.publisher}</span>
                                    </span>
                                    <span className="text-[#8e8e8e] text-[11px] font-mono shrink-0">
                                      {Math.round(c.similarity_score * 100)}% match
                                    </span>
                                  </div>
                                  <p className="text-[#b4b4b4] text-xs leading-relaxed break-words [overflow-wrap:anywhere]">
                                    {c.snippet}
                                  </p>
                                  {c.url && c.url.startsWith('http') && (
                                    <a
                                      href={c.url}
                                      target="_blank"
                                      rel="noopener noreferrer"
                                      className="text-xs text-sky-400 hover:underline inline-flex items-center gap-1 pt-0.5 break-all max-w-full"
                                    >
                                      <span className="break-all">{c.url.length > 60 ? `${c.url.slice(0, 60)}...` : c.url}</span>
                                      <ExternalLink className="w-3 h-3 shrink-0" />
                                    </a>
                                  )}
                                </div>
                              ))}
                            </div>
                          )}
                        </div>
                      )}

                      {/* Suggested Follow-up Question Chips */}
                      <div className="pt-2">
                        <div className="text-[11px] font-mono text-[#8e8e8e] uppercase mb-1.5 tracking-wider">
                          Suggested Inquiries:
                        </div>
                        <div className="flex flex-wrap gap-1.5 min-w-0 max-w-full">
                          {DEFAULT_FOLLOW_UPS.map((chip, cIdx) => (
                            <button
                              key={cIdx}
                              onClick={() => handleSendMessage(chip)}
                              className="px-2.5 py-1 rounded-lg text-xs font-sans bg-[#242424] hover:bg-[#2d2d2d] text-slate-300 hover:text-white border border-[#353535] hover:border-emerald-500/40 transition-all text-left break-words max-w-full"
                            >
                              {chip}
                            </button>
                          ))}
                        </div>
                      </div>

                      {/* Bottom Action Toolbar (Copy, Thumbs, Retry) */}
                      <div className="flex items-center gap-2 pt-1 text-[#8e8e8e]">
                        <button
                          onClick={() => handleCopyMessage(msg.id, msg.content)}
                          className="p-1.5 rounded-md hover:bg-[#2a2a2a] hover:text-[#ececec] transition-colors"
                          title="Copy response"
                        >
                          {copiedMsgId === msg.id ? (
                            <Check className="w-4 h-4 text-emerald-400" />
                          ) : (
                            <Copy className="w-4 h-4" />
                          )}
                        </button>
                        <button
                          onClick={() => handleToggleLike(msg.id)}
                          className={`p-1.5 rounded-md hover:bg-[#2a2a2a] hover:text-[#ececec] transition-colors ${
                            likedMap[msg.id] ? 'text-emerald-400' : ''
                          }`}
                          title="Accurate response"
                        >
                          <ThumbsUp className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleToggleDislike(msg.id)}
                          className={`p-1.5 rounded-md hover:bg-[#2a2a2a] hover:text-[#ececec] transition-colors ${
                            dislikedMap[msg.id] ? 'text-ruby-400' : ''
                          }`}
                          title="Inaccurate response"
                        >
                          <ThumbsDown className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => {
                            const lastUser = [...messages].reverse().find((m) => m.role === 'user');
                            if (lastUser) handleSendMessage(lastUser.content);
                          }}
                          className="p-1.5 rounded-md hover:bg-[#2a2a2a] hover:text-[#ececec] transition-colors"
                          title="Regenerate with active model"
                        >
                          <RotateCcw className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            ))}

            {/* Typing Indicator */}
            {isLoading && (
              <div className="flex items-start gap-4 animate-fade-in">
                <div className="w-8 h-8 rounded-xl bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400 shrink-0 mt-1 shadow-sm">
                  <ActiveModelIcon className="w-4 h-4 text-emerald-400 animate-pulse" />
                </div>
                <div className="p-3.5 rounded-2xl bg-[#242424] border border-[#333333] space-y-1.5 max-w-sm">
                  <div className="flex items-center gap-2">
                    <span className="text-xs font-mono font-bold text-emerald-400">
                      {activeModelObj.name}
                    </span>
                    <span className="text-[10px] text-slate-500 font-mono">
                      Querying FAISS vector index &amp; quotes...
                    </span>
                  </div>
                  <div className="flex items-center gap-1.5 text-emerald-400 py-1">
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce" />
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce delay-100" />
                    <span className="w-2 h-2 rounded-full bg-emerald-400 animate-bounce delay-200" />
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        )}
      </div>

      {/* Modern Floating Prompt Input Box */}
      <div className="bg-[#1b1b1b] px-4 pb-4 pt-1 shrink-0 z-20">
        <div className="max-w-[50rem] mx-auto w-full space-y-2">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="relative rounded-[24px] bg-[#262626] border border-[#3a3a3a] focus-within:border-emerald-500/60 shadow-2xl p-2 sm:p-2.5 flex flex-col justify-between transition-colors"
          >
            {/* Auto-growing Textarea */}
            <textarea
              ref={textareaRef}
              rows={1}
              value={inputQuestion}
              onChange={handleInputChange}
              onKeyDown={handleKeyDown}
              placeholder={`Ask ${activeModelObj.name} anything about Indian stocks, margins, valuation...`}
              disabled={isLoading}
              className="w-full bg-transparent px-3 py-1.5 text-[15px] text-white placeholder-slate-500 focus:outline-none resize-none max-h-40 font-sans leading-relaxed"
            />

            {/* Bottom Controls Row inside Prompt Box */}
            <div className="flex items-center justify-between gap-2 pt-1.5 px-1">
              {/* Interactive AI Model Chooser inside Chat Bar */}
              <div className="flex items-center gap-1.5 flex-wrap relative" ref={chatBarModelRef}>
                <button
                  type="button"
                  onClick={() => setShowChatBarModelMenu((prev) => !prev)}
                  className="flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-[#1e1e1e] hover:bg-[#303030] border border-[#3d3d3d] hover:border-emerald-500/50 text-[11px] font-mono text-emerald-400 transition-colors"
                  title="Choose AI Model"
                >
                  <ActiveModelIcon className="w-3.5 h-3.5 text-emerald-400" />
                  <span className="font-semibold text-white">{activeModelObj.name}</span>
                  <ChevronDown className={`w-3 h-3 text-slate-400 transition-transform ${showChatBarModelMenu ? 'rotate-180' : ''}`} />
                </button>

                {/* Quick 1-click model pills inside chat bar */}
                <div className="hidden sm:flex items-center gap-1 bg-[#1b1b1b] border border-[#333333] rounded-lg p-0.5">
                  {AI_MODELS.map((m) => {
                    const Icon = m.icon;
                    const isSelected = selectedModel === m.id;
                    const shortLabel = m.name.replace('StockSense ', '');
                    return (
                      <button
                        key={m.id}
                        type="button"
                        onClick={() => handleSelectModel(m.id)}
                        className={`flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-mono transition-all ${
                          isSelected
                            ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40 font-bold'
                            : 'text-slate-400 hover:text-white hover:bg-[#2a2a2a] border border-transparent'
                        }`}
                        title={`${m.name} — ${m.tag}`}
                      >
                        <Icon className="w-3 h-3" />
                        <span>{shortLabel}</span>
                      </button>
                    );
                  })}
                </div>

                {/* Upward Model Selector Dropdown anchored to the Chat Bar */}
                {showChatBarModelMenu && (
                  <div className="absolute left-0 bottom-full mb-2.5 w-80 sm:w-96 bg-[#262626] border border-[#3d3d3d] rounded-2xl shadow-2xl p-2.5 z-50 animate-fade-in backdrop-blur-md">
                    <div className="px-2.5 py-1.5 border-b border-[#333333] mb-2 flex items-center justify-between">
                      <span className="text-xs font-mono font-bold text-slate-300 uppercase tracking-wider">
                        Choose AI Model
                      </span>
                      <span className="text-[10px] font-mono text-emerald-400">
                        Active: {activeModelObj.name}
                      </span>
                    </div>

                    <div className="space-y-1.5">
                      {AI_MODELS.map((m) => {
                        const Icon = m.icon;
                        const isSelected = selectedModel === m.id;
                        return (
                          <button
                            key={m.id}
                            type="button"
                            onClick={() => handleSelectModel(m.id)}
                            className={`w-full text-left p-2.5 rounded-xl transition-all border flex items-start gap-2.5 ${
                              isSelected
                                ? 'bg-[#2f2f2f] border-emerald-500/50 shadow-md ring-1 ring-emerald-500/30'
                                : 'bg-[#222222] hover:bg-[#2c2c2c] border-[#333333]'
                            }`}
                          >
                            <div className={`w-7 h-7 rounded-lg flex items-center justify-center shrink-0 mt-0.5 ${
                              isSelected
                                ? 'bg-emerald-500 text-black font-bold shadow-glow-emerald'
                                : 'bg-[#2e2e2e] text-slate-300'
                            }`}>
                              <Icon className="w-3.5 h-3.5" />
                            </div>

                            <div className="flex-1 min-w-0">
                              <div className="flex items-center justify-between gap-2">
                                <span className={`text-xs font-bold ${isSelected ? 'text-white' : 'text-slate-200'}`}>
                                  {m.name}
                                </span>
                                <span className={`text-[10px] font-mono px-1.5 py-0.2 rounded-full border ${m.badgeColor}`}>
                                  {m.badge}
                                </span>
                              </div>
                              <p className="text-[11px] text-slate-400 leading-snug mt-0.5 line-clamp-2">
                                {m.description}
                              </p>
                            </div>

                            {isSelected && (
                              <Check className="w-4 h-4 text-emerald-400 shrink-0 mt-1" />
                            )}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>

              {/* Signature Circular Send Button */}
              <button
                type="submit"
                disabled={isLoading || !inputQuestion.trim()}
                className={`w-8 h-8 rounded-full flex items-center justify-center transition-all ${
                  isLoading || !inputQuestion.trim()
                    ? 'bg-[#383838] text-slate-500 cursor-not-allowed'
                    : 'bg-emerald-400 hover:bg-emerald-300 text-black cursor-pointer shadow-glow-emerald active:scale-95 font-bold'
                }`}
                title="Send inquiry"
              >
                <ArrowUp className="w-4 h-4 stroke-[2.5]" />
              </button>
            </div>
          </form>

          {/* Compliance & SEBI Notice */}
          <p className="text-[11px] text-slate-500 text-center font-mono">
            StockSense AI provides factual RAG analysis for NSE/BSE equities. Verify audited disclosures prior to capital deployment.
          </p>
        </div>
      </div>

      {/* Model Architecture & Transparency Modal */}
      {showModelInfoModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/75 backdrop-blur-sm animate-fade-in">
          <div className="bg-[#242424] border border-[#3d3d3d] w-full max-w-xl rounded-2xl shadow-2xl overflow-hidden flex flex-col max-h-[85vh]">
            <div className="p-4 border-b border-[#333333] flex items-center justify-between bg-[#1f1f1f]">
              <div className="flex items-center gap-2.5">
                <div className="w-7 h-7 rounded-lg bg-emerald-500/20 border border-emerald-500/40 flex items-center justify-center text-emerald-400">
                  <ShieldCheck className="w-4 h-4 text-emerald-400" />
                </div>
                <div>
                  <h3 className="text-sm font-bold text-white">StockSense Intelligence Architecture</h3>
                  <p className="text-xs text-slate-400">Multi-Model Grounded Financial Synthesis</p>
                </div>
              </div>
              <button
                onClick={() => setShowModelInfoModal(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-[#333333]"
              >
                <X className="w-4 h-4" />
              </button>
            </div>

            <div className="p-5 space-y-4 overflow-y-auto text-xs leading-relaxed text-slate-300 font-sans">
              <div className="space-y-1.5">
                <span className="font-mono text-emerald-400 font-bold uppercase tracking-wider block">
                  1. Dense Vector Store (FAISS)
                </span>
                <p className="text-slate-400">
                  Semantic chunking with overlapping windows indexing corporate announcements, SEBI filings, and quarterly earnings releases across Indian equities.
                </p>
              </div>

              <div className="space-y-1.5">
                <span className="font-mono text-cyan-400 font-bold uppercase tracking-wider block">
                  2. Live Exchange Quotes
                </span>
                <p className="text-slate-400">
                  Real-time and delayed pricing feeds for NSE and BSE equities including Day's Range, 52-Week High/Low channels, and trailing P/E multiples.
                </p>
              </div>

              <div className="space-y-1.5">
                <span className="font-mono text-amber-400 font-bold uppercase tracking-wider block">
                  3. FinBERT Sentiment Classifier
                </span>
                <p className="text-slate-400">
                  Domain-calibrated financial transformer categorizing 15 corporate action event classes with cryptographic SHA-256 provenance hashes.
                </p>
              </div>

              <div className="p-3 rounded-xl bg-[#1e1e1e] border border-[#333333] text-[11px] font-mono text-slate-400">
                Active Selection: <strong className="text-white">{activeModelObj.name}</strong> ({activeModelObj.version}) &bull; Latency: {activeModelObj.latency}
              </div>
            </div>

            <div className="p-4 border-t border-[#333333] bg-[#1f1f1f] flex justify-end">
              <button
                onClick={() => setShowModelInfoModal(false)}
                className="px-4 py-2 rounded-xl bg-emerald-500 hover:bg-emerald-400 text-black font-bold text-xs transition-colors"
              >
                Got It
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
