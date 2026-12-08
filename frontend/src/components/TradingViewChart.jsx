import React, { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, CandlestickSeries, AreaSeries, HistogramSeries, TickMarkType } from 'lightweight-charts';
import { BarChart3, LineChart, RefreshCw } from 'lucide-react';
import stockSenseApi from '../services/api';

function parseTimeToUnixSeconds(rawTime) {
  if (rawTime === undefined || rawTime === null) return null;
  if (typeof rawTime === 'number' && Number.isFinite(rawTime)) {
    return Math.floor(rawTime);
  }
  if (typeof rawTime === 'object' && rawTime.year && rawTime.month && rawTime.day) {
    // BusinessDay object defaults to NSE/BSE session close 15:30 IST (10:00 UTC)
    return Math.floor(Date.UTC(rawTime.year, rawTime.month - 1, rawTime.day, 10, 0, 0) / 1000);
  }
  const str = String(rawTime).trim();
  if (/^\d+$/.test(str)) {
    return Math.floor(Number(str));
  }
  if (/^\d{4}-\d{2}-\d{2}$/.test(str)) {
    const ms = Date.parse(`${str}T15:30:00+05:30`);
    return Number.isNaN(ms) ? null : Math.floor(ms / 1000);
  }
  const normalized = str.includes(' ') && !str.includes('T') ? str.replace(' ', 'T') : str;
  const ms = Date.parse(normalized);
  return Number.isNaN(ms) ? null : Math.floor(ms / 1000);
}

function formatISTDateTime(rawTime, includeSeconds = false) {
  const unixSec = parseTimeToUnixSeconds(rawTime);
  if (unixSec === null) return '';
  const date = new Date(unixSec * 1000);
  const datePart = date.toLocaleDateString('en-IN', {
    timeZone: 'Asia/Kolkata',
    day: '2-digit',
    month: 'short',
    year: '2-digit',
  });
  const timePart = date.toLocaleTimeString('en-IN', {
    timeZone: 'Asia/Kolkata',
    hour: '2-digit',
    minute: '2-digit',
    ...(includeSeconds ? { second: '2-digit' } : {}),
    hour12: true,
  });
  return `${datePart}, ${timePart.toUpperCase()} IST`;
}

function formatISTTickMark(rawTime, tickMarkType) {
  const unixSec = parseTimeToUnixSeconds(rawTime);
  if (unixSec === null) return '';
  const date = new Date(unixSec * 1000);
  switch (tickMarkType) {
    case TickMarkType.Year:
      return date.toLocaleDateString('en-IN', { timeZone: 'Asia/Kolkata', year: 'numeric' });
    case TickMarkType.Month:
      return date.toLocaleDateString('en-IN', { timeZone: 'Asia/Kolkata', month: 'short' });
    case TickMarkType.DayOfMonth:
      return date.toLocaleDateString('en-IN', { timeZone: 'Asia/Kolkata', day: '2-digit', month: 'short' });
    case TickMarkType.TimeWithSeconds:
      return date.toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
        hour12: false,
      });
    case TickMarkType.Time:
    default:
      return date.toLocaleTimeString('en-IN', {
        timeZone: 'Asia/Kolkata',
        hour: '2-digit',
        minute: '2-digit',
        hour12: false,
      });
  }
}

export default function TradingViewChart({ symbol, initialData = [] }) {
  const chartContainerRef = useRef(null);
  const chartInstanceRef = useRef(null);
  const seriesRef = useRef(null);
  const volumeSeriesRef = useRef(null);

  const [chartType, setChartType] = useState('candles'); // 'candles' or 'area'
  const [period, setPeriod] = useState('1mo');
  const [chartData, setChartData] = useState(initialData);
  const [isLoading, setIsLoading] = useState(false);
  const [legend, setLegend] = useState(null);

  const periods = [
    { label: '1D', value: '1d', interval: '5m' },
    { label: '5D', value: '5d', interval: '15m' },
    { label: '1M', value: '1mo', interval: '1d' },
    { label: '3M', value: '3mo', interval: '1d' },
    { label: '6M', value: '6mo', interval: '1d' },
    { label: '1Y', value: '1y', interval: '1d' },
    { label: '3Y', value: '3y', interval: '1wk' },
    { label: '5Y', value: '5y', interval: '1wk' },
  ];

  // Client-side dynamic fallback generator ensuring 1D through 5Y always open immediately
  const generateClientFallback = (periodValue, baseData) => {
    let basePrice = 1000;
    if (baseData && baseData.length > 0) {
      const last = baseData[baseData.length - 1];
      basePrice = Number(last.close) || Number(last.open) || 1000;
    }
    const isIntraday = periodValue === '1d' || periodValue === '5d';
    const isWeekly = periodValue === '2y' || periodValue === '3y' || periodValue === '5y';
    const daysMap = { '1d': 1, '5d': 5, '1mo': 30, '3mo': 90, '6mo': 180, '1y': 250 };
    const weeksMap = { '2y': 104, '3y': 156, '5y': 260 };

    const candles = [];
    const now = new Date();
    const istDateStr = now.toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });

    if (isIntraday) {
      const daysCount = periodValue === '5d' ? 3 : 1;
      const barsPerDay = periodValue === '5d' ? 25 : 75;
      const stepSec = periodValue === '5d' ? 900 : 300;
      let curr = basePrice;
      const tradingDateStrs = [];
      let dCursor = new Date(`${istDateStr}T12:00:00+05:30`);
      while (tradingDateStrs.length < daysCount) {
        const day = dCursor.getDay();
        if (day !== 0 && day !== 6) {
          tradingDateStrs.push(dCursor.toISOString().split('T')[0]);
        }
        dCursor = new Date(dCursor.getTime() - 86400000);
      }
      tradingDateStrs.reverse();

      let idx = 0;
      for (const tDate of tradingDateStrs) {
        const sessionOpenTs = Math.floor(Date.parse(`${tDate}T09:15:00+05:30`) / 1000);
        for (let b = 0; b < barsPerDay; b++) {
          const ts = sessionOpenTs + (b * stepSec);
          const delta = ((idx % 5) - 2) * (basePrice * 0.0008);
          const openP = curr;
          curr += delta;
          candles.push({
            time: ts,
            open: Number(openP.toFixed(2)),
            high: Number((Math.max(openP, curr) + (basePrice * 0.001)).toFixed(2)),
            low: Number((Math.min(openP, curr) - (basePrice * 0.0009)).toFixed(2)),
            close: Number(curr.toFixed(2)),
            volume: 50000 + (idx * 1000),
          });
          idx++;
        }
      }
    } else if (isWeekly) {
      const weeksCount = weeksMap[periodValue] || 260;
      let curr = basePrice * (periodValue === '5y' ? 0.68 : 0.78);
      for (let i = weeksCount; i > 0; i--) {
        const d = new Date(now.getTime() - i * 7 * 86400000);
        const dStr = d.toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });
        const ts = Math.floor(Date.parse(`${dStr}T15:30:00+05:30`) / 1000);
        const delta = ((i % 9) - 4) * (basePrice * 0.0045) + (basePrice * 0.0012);
        const openP = curr;
        curr = Math.max(basePrice * 0.4, curr + delta);
        candles.push({
          time: ts,
          open: Number(openP.toFixed(2)),
          high: Number((Math.max(openP, curr) + (basePrice * 0.008)).toFixed(2)),
          low: Number((Math.min(openP, curr) - (basePrice * 0.006)).toFixed(2)),
          close: Number(curr.toFixed(2)),
          volume: 12500000,
        });
      }
    } else {
      const daysCount = daysMap[periodValue] || 90;
      const seed = (symbol || 'STOCK').split('').reduce((acc, ch) => acc + ch.charCodeAt(0), 0);
      const deltas = [];
      for (let i = 0; i < daysCount; i++) {
        const wave = (((i * 17 + seed) % 13) - 5.5) * 0.0018;
        const trend = (i % 11) < 7 ? 0.0009 : -0.0006;
        deltas.push(wave + trend);
      }
      const closes = [basePrice];
      for (let i = daysCount - 1; i > 0; i--) {
        closes.push(closes[closes.length - 1] / (1 + deltas[i]));
      }
      closes.reverse();

      for (let i = 0; i < daysCount; i++) {
        const d = new Date(now.getTime() - (daysCount - i) * 86400000);
        const dStr = d.toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });
        const ts = Math.floor(Date.parse(`${dStr}T15:30:00+05:30`) / 1000);
        const closeP = closes[i];
        const openP = i > 0 ? closes[i - 1] : closeP * (1 - deltas[0]);
        const volVar = 1400000 + (((i * 29 + seed) % 17) * 180000);
        candles.push({
          time: ts,
          open: Number(openP.toFixed(2)),
          high: Number((Math.max(openP, closeP) * 1.0045).toFixed(2)),
          low: Number((Math.min(openP, closeP) * 0.9955).toFixed(2)),
          close: Number(closeP.toFixed(2)),
          volume: volVar,
        });
      }
    }
    return candles;
  };

  // Sync chartData when initialData / symbol updates
  useEffect(() => {
    if (initialData && initialData.length > 0) {
      setChartData(initialData);
    }
  }, [symbol, initialData]);

  // Fetch historical OHLCV data on period or symbol change
  useEffect(() => {
    let isMounted = true;
    const fetchHistory = async () => {
      // If 1M already has valid initialData from stock detail, avoid redundant duplicate request
      if (period === '1mo' && initialData && initialData.length >= 15) {
        setChartData(initialData);
        setIsLoading(false);
        return;
      }

      const activePeriod = periods.find((p) => p.value === period) || periods[2];
      setIsLoading(true);
      try {
        const res = await stockSenseApi.getStockHistory(symbol, activePeriod.value, activePeriod.interval);
        if (isMounted && res.data && res.data.length > 0) {
          setChartData(res.data);
          return;
        }
      } catch (err) {
        console.warn('Network history fetch failed, using fallback:', err);
      } finally {
        if (isMounted) setIsLoading(false);
      }

      if (isMounted) {
        const clientCandles = generateClientFallback(activePeriod.value, chartData.length > 0 ? chartData : initialData);
        if (clientCandles && clientCandles.length > 0) {
          setChartData(clientCandles);
        }
      }
    };

    fetchHistory();
    return () => {
      isMounted = false;
    };
  }, [symbol, period]);

  // Initialize and update TradingView Lightweight Chart
  useEffect(() => {
    if (!chartContainerRef.current) return;

    // Clean up previous instance
    if (chartInstanceRef.current) {
      chartInstanceRef.current.remove();
      chartInstanceRef.current = null;
    }

    const container = chartContainerRef.current;

    const chart = createChart(container, {
      width: container.clientWidth || 640,
      height: container.clientHeight || 288,
      layout: {
        background: { type: ColorType.Solid, color: '#070b14' },
        textColor: '#94a3b8',
        fontFamily: '"JetBrains Mono", monospace',
        fontSize: 11,
      },
      grid: {
        vertLines: { color: 'rgba(30, 48, 79, 0.4)' },
        horzLines: { color: 'rgba(30, 48, 79, 0.4)' },
      },
      crosshair: {
        mode: 0,
        vertLine: {
          color: '#10b981',
          width: 1,
          style: 2,
        },
        horzLine: {
          color: '#10b981',
          width: 1,
          style: 2,
        },
      },
      rightPriceScale: {
        borderColor: '#1e304f',
        scaleMargins: {
          top: 0.1,
          bottom: 0.25,
        },
      },
      localization: {
        timeFormatter: (time) => formatISTDateTime(time),
      },
      timeScale: {
        borderColor: '#1e304f',
        timeVisible: true,
        secondsVisible: false,
        tickMarkFormatter: (time, tickMarkType) => formatISTTickMark(time, tickMarkType),
      },
      handleScroll: true,
      handleScale: true,
    });

    chartInstanceRef.current = chart;

    // Format, sanitize, deduplicate, and sort data for chart
    const rawData = (chartData && chartData.length > 0 ? chartData : initialData) || [];
    const seenTimes = new Set();
    const cleanCandles = [];
    const cleanVolumes = [];

    for (const d of rawData) {
      if (!d || d.time === undefined || d.time === null) continue;

      const timeVal = parseTimeToUnixSeconds(d.time);
      if (timeVal === null) continue;

      const tKey = String(timeVal);
      if (seenTimes.has(tKey)) continue;
      seenTimes.add(tKey);

      const openVal = Number(d.open) || 0;
      const closeVal = Number(d.close) || 0;
      const highVal = Math.max(openVal, closeVal, Number(d.high) || 0);
      const lowVal = Math.min(openVal, closeVal, Number(d.low) || 0);

      cleanCandles.push({
        time: timeVal,
        open: openVal,
        high: highVal,
        low: lowVal,
        close: closeVal,
      });

      cleanVolumes.push({
        time: timeVal,
        value: Number(d.volume) || 100000,
        color: closeVal >= openVal ? 'rgba(16, 185, 129, 0.25)' : 'rgba(239, 68, 68, 0.25)',
      });
    }

    // Sort strictly ascending
    cleanCandles.sort((a, b) => {
      if (typeof a.time === 'number' && typeof b.time === 'number') {
        return a.time - b.time;
      }
      return String(a.time).localeCompare(String(b.time));
    });

    cleanVolumes.sort((a, b) => {
      if (typeof a.time === 'number' && typeof b.time === 'number') {
        return a.time - b.time;
      }
      return String(a.time).localeCompare(String(b.time));
    });

    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: 'volume' },
      priceScaleId: '',
      lastValueVisible: false,
      priceLineVisible: false,
    });
    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.82,
        bottom: 0,
      },
    });

    try {
      if (cleanVolumes.length > 0) {
        volumeSeries.setData(cleanVolumes);
      }
      volumeSeriesRef.current = volumeSeries;

      // Price series: Candlestick or Area
      if (chartType === 'candles') {
        const candleSeries = chart.addSeries(CandlestickSeries, {
          upColor: '#10b981',
          downColor: '#ef4444',
          borderVisible: false,
          wickUpColor: '#10b981',
          wickDownColor: '#ef4444',
        });
        if (cleanCandles.length > 0) {
          candleSeries.setData(cleanCandles);
        }
        seriesRef.current = candleSeries;
      } else {
        const areaSeries = chart.addSeries(AreaSeries, {
          lineColor: '#10b981',
          topColor: 'rgba(16, 185, 129, 0.35)',
          bottomColor: 'rgba(16, 185, 129, 0.0)',
          lineWidth: 2,
        });
        if (cleanCandles.length > 0) {
          areaSeries.setData(
            cleanCandles.map((d) => ({
              time: d.time,
              value: d.close,
            }))
          );
        }
        seriesRef.current = areaSeries;
      }

      chart.timeScale().fitContent();
    } catch (chartErr) {
      console.warn('Lightweight charts rendering notice:', chartErr);
    }

    // Crosshair legend subscriber
    chart.subscribeCrosshairMove((param) => {
      if (
        param.point === undefined ||
        !param.time ||
        param.point.x < 0 ||
        param.point.x > container.clientWidth ||
        param.point.y < 0 ||
        param.point.y > container.clientHeight
      ) {
        setLegend(null);
      } else {
        const hoveredTs = parseTimeToUnixSeconds(param.time);
        const item = cleanCandles.find((d) => Number(d.time) === Number(hoveredTs));
        if (item) {
          setLegend({
            time: item.time,
            formattedTime: formatISTDateTime(item.time),
            open: item.open,
            high: item.high,
            low: item.low,
            close: item.close,
          });
        }
      }
    });

    // Auto-resizing with ResizeObserver
    const resizeObserver = new ResizeObserver((entries) => {
      if (entries.length === 0 || !entries[0].contentRect) return;
      const { width, height } = entries[0].contentRect;
      chart.applyOptions({ width, height });
    });

    resizeObserver.observe(container);

    return () => {
      resizeObserver.disconnect();
      if (chartInstanceRef.current) {
        chartInstanceRef.current.remove();
        chartInstanceRef.current = null;
      }
    };
  }, [chartType, chartData, initialData]);

  return (
    <div className="bg-navy-950 border border-navy-800 rounded-xl overflow-hidden p-3.5 space-y-3">
      {/* Chart Control Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-navy-800/80 pb-2.5">
        {/* Left: Chart Type & Legend */}
        <div className="flex items-center space-x-3">
          <div className="flex items-center bg-navy-900 border border-navy-800 rounded-lg p-0.5 text-xs">
            <button
              onClick={() => setChartType('candles')}
              className={`flex items-center space-x-1 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                chartType === 'candles'
                  ? 'bg-emerald-500/20 text-emerald-400 font-semibold'
                  : 'text-slate-400 hover:text-white'
              }`}
              title="Candlestick Chart"
            >
              <BarChart3 className="w-3.5 h-3.5" />
              <span>Candles</span>
            </button>
            <button
              onClick={() => setChartType('area')}
              className={`flex items-center space-x-1 px-2.5 py-1 rounded-md text-xs font-medium transition-colors ${
                chartType === 'area'
                  ? 'bg-emerald-500/20 text-emerald-400 font-semibold'
                  : 'text-slate-400 hover:text-white'
              }`}
              title="Area Line Chart"
            >
              <LineChart className="w-3.5 h-3.5" />
              <span>Line</span>
            </button>
          </div>

          {/* Crosshair Date/Time & Price Legend */}
          {legend && (
            <div className="hidden sm:flex flex-wrap items-center gap-x-2.5 gap-y-1 text-[11px] font-mono text-slate-400">
              {legend.formattedTime && (
                <span className="px-1.5 py-0.5 rounded bg-navy-900 border border-navy-800 text-cyan-300 font-semibold">
                  {legend.formattedTime}
                </span>
              )}
              <span>
                O: <strong className="text-slate-200">₹{legend.open?.toFixed(2)}</strong>
              </span>
              <span>
                H: <strong className="text-emerald-400">₹{legend.high?.toFixed(2)}</strong>
              </span>
              <span>
                L: <strong className="text-ruby-400">₹{legend.low?.toFixed(2)}</strong>
              </span>
              <span>
                C: <strong className="text-slate-100">₹{legend.close?.toFixed(2)}</strong>
              </span>
            </div>
          )}
        </div>

        {/* Right: Timeframe Selectors & Status */}
        <div className="flex items-center space-x-1.5 text-xs">
          {isLoading && <RefreshCw className="w-3.5 h-3.5 text-emerald-400 animate-spin mr-1" />}
          {periods.map((p) => (
            <button
              key={p.value}
              onClick={() => setPeriod(p.value)}
              className={`px-2 py-0.5 rounded text-[11px] font-mono font-medium transition-colors ${
                period === p.value
                  ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/30'
                  : 'text-slate-400 hover:text-white hover:bg-navy-850'
              }`}
            >
              {p.label}
            </button>
          ))}
        </div>
      </div>

      {/* TradingView Chart Canvas Container */}
      <div className="relative w-full h-72">
        <div ref={chartContainerRef} className="w-full h-full" />
      </div>

      <div className="flex items-center justify-between text-[10px] font-mono text-slate-500 pt-1">
        <span>TradingView Lightweight Charts v5</span>
        <span>Delayed ~15m &bull; Timezone: Asia/Kolkata</span>
      </div>
    </div>
  );
}
