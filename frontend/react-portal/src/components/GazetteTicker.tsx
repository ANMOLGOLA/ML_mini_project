import React from 'react';
import { Bell, ArrowRight } from 'lucide-react';

interface GazetteTickerProps {
  onNavigateToStandards?: () => void;
}

export const GazetteTicker: React.FC<GazetteTickerProps> = ({ onNavigateToStandards }) => {
  return (
    <div className="bg-[#002B49] text-white text-xs px-4 md:px-8 py-2 flex items-center justify-between border-b border-slate-700 shadow-inner">
      <div className="flex items-center space-x-3 overflow-hidden">
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded font-bold text-[10px] uppercase bg-[#FF9933] text-slate-950 flex-shrink-0">
          <Bell className="w-3 h-3" /> OFFICIAL BULLETIN
        </span>

        <span className="font-semibold text-slate-200 text-xs truncate">
          RBI CTS-2010 Forensic Clearing Grid Active Across North, West & South Zones.
        </span>
      </div>

      {onNavigateToStandards && (
        <button
          onClick={onNavigateToStandards}
          className="hidden sm:inline-flex items-center gap-1 text-xs font-bold text-amber-300 hover:text-white transition whitespace-nowrap ml-4"
        >
          <span>Standards</span>
          <ArrowRight className="w-3 h-3" />
        </button>
      )}
    </div>
  );
};
