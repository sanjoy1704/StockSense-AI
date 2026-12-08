import { useState, useEffect } from 'react';

/**
 * Returns comprehensive Indian Stock Market (NSE & BSE) operational status.
 * Standard NSE/BSE Trading Hours:
 * - Pre-Market: 09:00 - 09:15 IST
 * - Regular Continuous Trading: 09:15 - 15:30 IST
 * - Closing Session: 15:30 - 15:40 IST
 * - Post-Market / Block Deals: 15:40 - 16:00 IST
 * - Closed: Weekends (Sat/Sun) and after 16:00 / before 09:00 IST on weekdays
 */
export function getIndianMarketStatus(date = new Date()) {
  const formatter = new Intl.DateTimeFormat('en-US', {
    timeZone: 'Asia/Kolkata',
    hour12: false,
    weekday: 'short',
    year: 'numeric',
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });

  const parts = formatter.formatToParts(date);
  const partMap = {};
  parts.forEach((p) => {
    partMap[p.type] = p.value;
  });

  const weekday = partMap.weekday; // 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'
  const hour = parseInt(partMap.hour, 10);
  const minute = parseInt(partMap.minute, 10);
  const second = parseInt(partMap.second, 10);
  const timeInMinutes = hour * 60 + minute;

  const isWeekend = weekday === 'Sat' || weekday === 'Sun';

  let status = 'CLOSED';
  let label = 'Market Closed';
  let badgeColor = 'bg-amber-500/15 text-amber-300 border-amber-500/30';
  let subtext = 'Trading Hours: 09:15 AM – 03:30 PM IST';
  let isLive = false;

  if (isWeekend) {
    status = 'CLOSED';
    label = 'Market Closed (Weekend)';
    badgeColor = 'bg-amber-500/15 text-amber-300 border-amber-500/30';
    subtext = 'Next Session Opens Monday 09:15 AM IST';
  } else if (timeInMinutes >= 540 && timeInMinutes < 555) {
    // 09:00 - 09:15 IST (Pre-Market)
    status = 'PRE_OPEN';
    label = 'Pre-Market (09:00 – 09:15)';
    badgeColor = 'bg-cyan-500/15 text-cyan-300 border-cyan-500/30';
    const remSec = (555 - timeInMinutes) * 60 - second;
    const m = Math.floor(remSec / 60);
    const s = remSec % 60;
    subtext = `Regular Trading Opens in ${m}m ${s}s (at 09:15 AM IST)`;
  } else if (timeInMinutes >= 555 && timeInMinutes < 930) {
    // 09:15 - 15:30 IST (Regular Live Trading)
    status = 'OPEN';
    label = 'Market Live (NSE & BSE)';
    badgeColor = 'bg-emerald-500/15 text-emerald-300 border-emerald-500/30 shadow-glow-emerald';
    isLive = true;
    const remainingMin = 930 - timeInMinutes;
    const remH = Math.floor(remainingMin / 60);
    const remM = remainingMin % 60;
    subtext = `Trading Active • Closes in ${remH > 0 ? `${remH}h ` : ''}${remM}m (at 03:30 PM IST)`;
  } else if (timeInMinutes >= 930 && timeInMinutes < 960) {
    // 15:30 - 16:00 IST (Post-Close / Settlement)
    status = 'POST_CLOSE';
    label = 'Post-Close / Settlement';
    badgeColor = 'bg-purple-500/15 text-purple-300 border-purple-500/30';
    const nextDay = weekday === 'Fri' ? 'Monday' : 'Tomorrow';
    subtext = `Next Session Opens ${nextDay} 09:15 AM IST`;
  } else {
    // Weekday outside trading hours (before 09:00 or after 16:00)
    status = 'CLOSED';
    label = 'Market Closed';
    badgeColor = 'bg-amber-500/15 text-amber-300 border-amber-500/30';
    const nextDay = weekday === 'Fri' ? 'Monday' : (timeInMinutes < 540 ? 'Today' : 'Tomorrow');
    subtext = `Next Session Opens ${nextDay} 09:15 AM IST`;
  }

  // 12-hour formatted time for human readability
  const h12 = hour % 12 || 12;
  const ampm = hour >= 12 ? 'PM' : 'AM';
  const pad = (n) => String(n).padStart(2, '0');
  const timeString = `${pad(h12)}:${pad(minute)}:${pad(second)} ${ampm} IST`;
  const dateString = `${weekday}, ${partMap.day} ${partMap.month} ${partMap.year}`;

  return {
    status,
    label,
    badgeColor,
    subtext,
    timeString,
    dateString,
    isLive,
    hoursNote: 'NSE / BSE Trading Hours: 09:15 AM – 03:30 PM IST (Mon–Fri)',
  };
}

/**
 * Custom React Hook that returns ticking real-time Indian Market status (updates every 1000ms)
 */
export function useIndianMarketTime() {
  const [marketInfo, setMarketInfo] = useState(() => getIndianMarketStatus(new Date()));

  useEffect(() => {
    const update = () => setMarketInfo(getIndianMarketStatus(new Date()));
    const timer = setInterval(update, 1000);
    return () => clearInterval(timer);
  }, []);

  return marketInfo;
}
