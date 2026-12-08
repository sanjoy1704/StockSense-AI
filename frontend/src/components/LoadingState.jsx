import React from 'react';

export default function LoadingState({ type = 'all' }) {
  if (type === 'indices') {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="bg-navy-900 border border-navy-800 rounded-xl p-4 animate-pulse">
            <div className="h-3 w-16 bg-navy-800 rounded mb-2" />
            <div className="h-5 w-28 bg-navy-800 rounded mb-3" />
            <div className="h-8 w-36 bg-navy-800 rounded mb-3" />
            <div className="h-2 w-full bg-navy-800 rounded mt-4" />
          </div>
        ))}
      </div>
    );
  }

  if (type === 'table') {
    return (
      <div className="bg-navy-900 border border-navy-800 rounded-xl overflow-hidden p-4 space-y-3 animate-pulse">
        <div className="h-5 w-48 bg-navy-800 rounded mb-4" />
        {[1, 2, 3, 4, 5, 6].map((i) => (
          <div key={i} className="flex items-center justify-between py-2.5 border-b border-navy-800/60">
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded bg-navy-800" />
              <div className="space-y-1">
                <div className="h-3.5 w-24 bg-navy-800 rounded" />
                <div className="h-2.5 w-36 bg-navy-800 rounded" />
              </div>
            </div>
            <div className="h-4 w-20 bg-navy-800 rounded" />
            <div className="h-4 w-16 bg-navy-800 rounded" />
          </div>
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <LoadingState type="indices" />
      <LoadingState type="table" />
    </div>
  );
}
