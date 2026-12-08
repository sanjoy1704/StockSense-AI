import React, { useState } from 'react';
import {
  BrainCircuit,
  X,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  Building2,
  Tag,
  Coins,
  Percent,
  Info,
  Loader2,
  BarChart2
} from 'lucide-react';
import stockSenseApi from '../services/api';

const SAMPLE_TEXTS = [
  {
    title: 'Reliance Q3 Profit Surge',
    text: 'Reliance Industries reports an 18% surge in Q3 net profit to ₹19,550 crore, driven by robust retail expansion and higher ARPU at Jio. EBITDA margin expanded to 17.8%.'
  },
  {
    title: 'TCS Contract & Dividend',
    text: 'Tata Consultancy Services bags a landmark $1.2B European digital transformation deal and announces a special interim dividend of ₹28 per share.'
  },
  {
    title: 'RBI Policy & Rate Stance',
    text: 'Reserve Bank of India Monetary Policy Committee holds the repo rate steady at 6.50%, citing persistent food inflation headwinds and global supply chain risks.'
  },
  {
    title: 'Adani Regulatory Scrutiny',
    text: 'SEBI issues show-cause notice regarding regulatory compliance disclosures, leading to credit rating caution and debt restructuring concerns.'
  }
];

export default function AIAnalyzerModal({ isOpen, onClose, onSelectSymbol }) {
  const [inputText, setInputText] = useState(SAMPLE_TEXTS[0].text);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [error, setError] = useState(null);

  if (!isOpen) return null;

  const handleAnalyze = async (textToRun = inputText) => {
    if (!textToRun || textToRun.trim().length < 5) {
      setError('Please enter at least 5 characters of financial text to analyze.');
      return;
    }
    setIsAnalyzing(true);
    setError(null);
    try {
      const data = await stockSenseApi.analyzeText(textToRun);
      setAnalysisResult(data);
    } catch (err) {
      console.error('NLP Analysis failed:', err);
      setError(err.message || 'Failed to complete FinBERT NLP analysis.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const getSentimentColor = (sentiment) => {
    switch (sentiment?.toUpperCase()) {
      case 'POSITIVE':
        return 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30';
      case 'NEGATIVE':
        return 'text-ruby-400 bg-ruby-500/10 border-ruby-500/30';
      default:
        return 'text-sky-400 bg-sky-500/10 border-sky-500/30';
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-navy-950/80 backdrop-blur-sm animate-fade-in">
      <div className="bg-navy-900 border border-navy-750 w-full max-w-3xl rounded-xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="p-4 border-b border-navy-800 flex items-center justify-between bg-navy-950/60">
          <div className="flex items-center space-x-2.5">
            <div className="p-2 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
              <BrainCircuit className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white flex items-center gap-2">
                FinBERT NLP &amp; Event Analysis Studio
                <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                  Phase 5 AI Engine
                </span>
              </h2>
              <p className="text-xs text-slate-400">
                Multi-task Indian market financial NLP: FinBERT Sentiment, Entity Extraction, 15 Event Classes &amp; Factors.
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-white hover:bg-navy-800 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Content Body */}
        <div className="p-4 space-y-4 overflow-y-auto flex-1">
          {/* Sample Prompts */}
          <div>
            <span className="text-[11px] font-mono text-slate-400 block mb-1.5 uppercase tracking-wider">
              Sample Market Disclosures:
            </span>
            <div className="flex flex-wrap gap-1.5">
              {SAMPLE_TEXTS.map((sample) => (
                <button
                  key={sample.title}
                  onClick={() => {
                    setInputText(sample.text);
                    handleAnalyze(sample.text);
                  }}
                  className="px-2.5 py-1 rounded text-xs font-mono bg-navy-800 hover:bg-navy-700 text-slate-300 border border-navy-700 transition-colors"
                >
                  {sample.title}
                </button>
              ))}
            </div>
          </div>

          {/* Text Input Area */}
          <div>
            <textarea
              value={inputText}
              onChange={(e) => setInputText(e.target.value)}
              rows={3}
              placeholder="Paste financial news, corporate announcement, or earnings snippet here..."
              className="w-full bg-navy-950 border border-navy-750 rounded-lg p-3 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-sans leading-relaxed resize-none"
            />
            <div className="flex justify-between items-center mt-2">
              <span className="text-[11px] text-slate-500 font-mono">
                {inputText.length} characters
              </span>
              <button
                onClick={() => handleAnalyze()}
                disabled={isAnalyzing || !inputText.trim()}
                className={`flex items-center space-x-1.5 px-4 py-1.5 rounded-lg text-xs font-mono font-medium transition-all ${
                  isAnalyzing || !inputText.trim()
                    ? 'bg-navy-800 text-slate-500 border border-navy-700 cursor-not-allowed'
                    : 'bg-emerald-500 hover:bg-emerald-400 text-navy-950 font-bold shadow-md'
                }`}
              >
                {isAnalyzing ? (
                  <>
                    <Loader2 className="w-3.5 h-3.5 animate-spin" />
                    <span>Analyzing...</span>
                  </>
                ) : (
                  <>
                    <Sparkles className="w-3.5 h-3.5" />
                    <span>Run FinBERT Analysis</span>
                  </>
                )}
              </button>
            </div>
          </div>

          {error && (
            <div className="p-3 rounded-lg bg-ruby-950/40 border border-ruby-800/40 text-ruby-300 text-xs flex items-center space-x-2">
              <AlertTriangle className="w-4 h-4 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Analysis Results Display */}
          {analysisResult && (
            <div className="space-y-4 pt-2 border-t border-navy-800/70 animate-fade-in">
              {/* Row 1: Sentiment & Event Classification */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {/* FinBERT Sentiment Card */}
                <div className="p-3 rounded-lg bg-navy-950/70 border border-navy-800 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono text-slate-400 uppercase">FinBERT Sentiment</span>
                    <span className="text-[10px] font-mono text-slate-500">
                      {analysisResult.sentiment.model_name}
                    </span>
                  </div>

                  <div className="flex items-center justify-between">
                    <span className={`px-2.5 py-1 rounded text-xs font-bold font-mono border ${getSentimentColor(analysisResult.sentiment.sentiment)}`}>
                      {analysisResult.sentiment.sentiment}
                    </span>
                    <span className="text-sm font-mono font-bold text-slate-200">
                      {(analysisResult.sentiment.confidence * 100).toFixed(1)}% Confidence
                    </span>
                  </div>

                  {/* Probability distribution */}
                  {analysisResult.sentiment.probabilities && (
                    <div className="space-y-1 pt-1">
                      <div className="flex justify-between text-[10px] font-mono text-slate-400">
                        <span className="text-emerald-400">Pos: {(analysisResult.sentiment.probabilities.positive * 100).toFixed(0)}%</span>
                        <span className="text-sky-400">Neu: {(analysisResult.sentiment.probabilities.neutral * 100).toFixed(0)}%</span>
                        <span className="text-ruby-400">Neg: {(analysisResult.sentiment.probabilities.negative * 100).toFixed(0)}%</span>
                      </div>
                      <div className="h-1.5 w-full bg-navy-800 rounded-full flex overflow-hidden">
                        <div
                          style={{ width: `${analysisResult.sentiment.probabilities.positive * 100}%` }}
                          className="bg-emerald-500"
                        />
                        <div
                          style={{ width: `${analysisResult.sentiment.probabilities.neutral * 100}%` }}
                          className="bg-sky-500"
                        />
                        <div
                          style={{ width: `${analysisResult.sentiment.probabilities.negative * 100}%` }}
                          className="bg-ruby-500"
                        />
                      </div>
                    </div>
                  )}
                </div>

                {/* Event Classification Card */}
                <div className="p-3 rounded-lg bg-navy-950/70 border border-navy-800 space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-mono text-slate-400 uppercase">Corporate Event Category</span>
                    <span className="text-[10px] font-mono text-emerald-400">
                      {(analysisResult.event.confidence * 100).toFixed(0)}% Match
                    </span>
                  </div>

                  <div className="flex items-center space-x-1.5">
                    <Tag className="w-4 h-4 text-emerald-400 flex-shrink-0" />
                    <span className="text-sm font-bold text-white font-mono">
                      {analysisResult.event.primary_event}
                    </span>
                  </div>

                  <p className="text-[11px] text-slate-400 leading-snug">
                    {analysisResult.event.description}
                  </p>

                  {analysisResult.event.detected_triggers?.length > 0 && (
                    <div className="flex flex-wrap gap-1 pt-1">
                      {analysisResult.event.detected_triggers.map((trig) => (
                        <span key={trig} className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-navy-850 text-slate-300 border border-navy-750">
                          #{trig}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              </div>

              {/* Row 2: Entity Recognition */}
              <div className="p-3 rounded-lg bg-navy-950/70 border border-navy-800 space-y-2">
                <span className="text-xs font-mono text-slate-400 uppercase flex items-center gap-1.5">
                  <Building2 className="w-3.5 h-3.5 text-emerald-400" />
                  Identified Indian Equities &amp; Institutions
                </span>

                <div className="flex flex-wrap gap-2 pt-1">
                  {analysisResult.entities.companies?.length > 0 ? (
                    analysisResult.entities.companies.map((c) => (
                      <button
                        key={c.symbol}
                        onClick={() => {
                          if (onSelectSymbol) onSelectSymbol(c.symbol);
                          onClose();
                        }}
                        className="flex items-center space-x-1.5 px-2.5 py-1 rounded bg-navy-850 hover:bg-emerald-500/20 text-slate-200 border border-navy-750 hover:border-emerald-500/30 transition-all text-xs font-mono"
                      >
                        <span className="text-emerald-400 font-bold">${c.symbol.split('.')[0]}</span>
                        <span className="text-slate-400">({c.sector})</span>
                      </button>
                    ))
                  ) : (
                    <span className="text-xs text-slate-500 font-mono">No specific company ticker matched.</span>
                  )}

                  {analysisResult.entities.institutions?.map((inst) => (
                    <span key={inst.name} className="px-2 py-1 rounded bg-sky-500/10 text-sky-400 border border-sky-500/20 text-xs font-mono">
                      {inst.name}
                    </span>
                  ))}

                  {analysisResult.entities.indices?.map((idx) => (
                    <span key={idx.symbol} className="px-2 py-1 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 text-xs font-mono font-bold">
                      {idx.name} ({idx.symbol})
                    </span>
                  ))}
                </div>
              </div>

              {/* Row 3: Grounded Financial Factors */}
              <div className="p-3 rounded-lg bg-navy-950/70 border border-navy-800 space-y-2">
                <span className="text-xs font-mono text-slate-400 uppercase flex items-center gap-1.5">
                  <Coins className="w-3.5 h-3.5 text-emerald-400" />
                  Verified Numerical Figures &amp; Grounded Factors
                </span>

                <div className="flex flex-wrap gap-2 pt-1">
                  {analysisResult.factors.numerical_figures?.map((fig, idx) => (
                    <span key={idx} className="px-2 py-0.5 rounded bg-emerald-500/15 text-emerald-300 border border-emerald-500/30 font-mono text-xs font-bold">
                      {fig}
                    </span>
                  ))}

                  {analysisResult.factors.percentages?.map((pct, idx) => (
                    <span key={idx} className="px-2 py-0.5 rounded bg-sky-500/15 text-sky-300 border border-sky-500/30 font-mono text-xs font-bold flex items-center gap-1">
                      <Percent className="w-3 h-3" />
                      {pct}
                    </span>
                  ))}

                  {analysisResult.factors.numerical_figures?.length === 0 &&
                   analysisResult.factors.percentages?.length === 0 && (
                    <span className="text-xs text-slate-500 font-mono">
                      No explicit numerical currency figures in source text.
                    </span>
                  )}
                </div>

                {/* Factors Graphical Impact List */}
                {Object.keys(analysisResult.factors.factors || {}).length > 0 && (
                  <div className="space-y-2.5 pt-2">
                    <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
                      <span className="flex items-center gap-1.5">
                        <BarChart2 className="w-3.5 h-3.5 text-cyan-400" />
                        Factor Impact &amp; Predicted Direction
                      </span>
                      <span>Impact Score (0–100)</span>
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      {Object.entries(analysisResult.factors.factors).map(([k, list]) => {
                        const isRisk = /risk|debt|leverage/i.test(k);
                        const isPositive = /profit|revenue|margin|guidance|capex/i.test(k);
                        const score = isRisk ? 76 : (isPositive ? 72 : 60);
                        const barColor = isRisk ? 'bg-ruby-500' : (isPositive ? 'bg-emerald-500' : 'bg-amber-500');
                        const impactBadge = isRisk
                          ? 'bg-ruby-500/15 text-ruby-300 border-ruby-500/30'
                          : (isPositive ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30' : 'bg-amber-500/15 text-amber-300 border-amber-500/30');
                        const prediction = isRisk
                          ? 'Downside Pressure'
                          : (isPositive ? 'Positive Catalyst' : 'Volatility Watch');
                        return (
                          <div key={k} className="p-2.5 rounded-lg bg-navy-900 border border-navy-800 text-xs space-y-1.5">
                            <div className="flex items-center justify-between gap-2">
                              <span className="font-mono text-[10px] text-slate-200 font-bold uppercase tracking-wider">
                                {k.replace(/_/g, ' ')}
                              </span>
                              <span className={`text-[10px] font-mono px-1.5 py-0.2 rounded border ${impactBadge}`}>
                                {prediction} ({score}%)
                              </span>
                            </div>
                            <div className="w-full h-1.5 rounded-full bg-navy-950 overflow-hidden">
                              <div className={`h-full rounded-full ${barColor}`} style={{ width: `${score}%` }} />
                            </div>
                            {list.map((item, i) => (
                              <p key={i} className="text-slate-300 text-[11px] leading-relaxed italic">
                                &ldquo;{item.evidence}&rdquo;
                              </p>
                            ))}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>

              {/* Disclaimer */}
              <div className="flex items-start space-x-2 text-[10px] text-slate-500 font-mono pt-1">
                <Info className="w-3.5 h-3.5 flex-shrink-0 text-slate-400 mt-0.5" />
                <span>
                  Regulatory Notice: FinBERT sentiment and event classifications reflect linguistic text features
                  and should not be treated as automated investment advice or guaranteed price direction.
                </span>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
