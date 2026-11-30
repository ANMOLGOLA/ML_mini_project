import React from 'react';
import { Bell, ArrowRight } from 'lucide-react';

interface GazetteTickerProps {
  onNavigateToStandards?: () => void;
}

export const GazetteTicker: React.FC<GazetteTickerProps> = ({ onNavigateToStandards }) => {
  return (
    <div className="bg-[#002B49] text-white text-xs px-4 md:px-8 py-2 flex items-center justify-between border-b border-slate-700 shadow-inner">
      <div className="flex items-center space-x-3 overflow-hidden">
        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded font-black text-[10px] uppercase tracking-wider bg-[#FF9933] text-slate-950 flex-shrink-0 shadow-xs">
          <Bell className="w-3 h-3" /> OFFICIAL BULLETIN
        </span>

        <div className="text-[11px] font-medium text-slate-200 truncate flex items-center space-x-3">
          <span className="font-bold text-amber-300">RBI/2026/DPSS:</span>
          <span className="truncate">
            Mandatory CTS-2010 Automated Forensic Screening active across North, South & West Clearing Hubs &bull; High-Value Cheques (&ge; ₹5,00,000) Subject to Positive Pay & Multi-Spectral ELA Validation.
          </span>
        </div>
      </div>

      {onNavigateToStandards && (
        <button
          onClick={onNavigateToStandards}
          className="hidden md:inline-flex items-center gap-1 text-[11px] font-bold text-amber-300 hover:text-white transition whitespace-nowrap ml-4"
        >
          <span>View Circular</span>
          <ArrowRight className="w-3 h-3" />
        </button>
      )}
    </div>
  );
};
