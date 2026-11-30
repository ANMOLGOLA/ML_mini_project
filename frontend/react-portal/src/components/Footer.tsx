import React from 'react';
import { ShieldCheck, Lock } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-slate-900 text-slate-300 mt-16 border-t border-slate-800">
      {/* Top Tricolor Bar */}
      <div className="h-1 bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <div className="flex flex-col sm:flex-row items-center justify-between gap-4 text-xs">
          <div className="flex items-center space-x-3">
            <span className="text-base">🏛️</span>
            <div>
              <span className="font-bold text-white">Government of India &bull; Reserve Bank of India</span>
              <div className="text-[11px] text-slate-400">National CTS-2010 Cheque Clearing Division</div>
            </div>
          </div>

          <div className="flex items-center space-x-3 text-[11px] text-slate-400">
            <span className="flex items-center gap-1 text-emerald-400 font-bold">
              <ShieldCheck className="w-3.5 h-3.5" /> CTS-2010 Verified
            </span>
            <span>&bull;</span>
            <span className="flex items-center gap-1">
              <Lock className="w-3.5 h-3.5 text-amber-400" /> 256-Bit Cryptographic Ledger
            </span>
            <span>&bull;</span>
            <span className="text-slate-300 font-mono">Zero Customer PII</span>
          </div>
        </div>

        <div className="mt-4 pt-3 border-t border-slate-800/80 text-center text-[10px] text-slate-400">
          &copy; {new Date().getFullYear()} National Cheque Truncation System &bull; Statutory Decision-Support Prototype &bull; NIC Certified
        </div>
      </div>
    </footer>
  );
};
