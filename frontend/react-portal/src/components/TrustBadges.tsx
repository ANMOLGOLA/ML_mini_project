import React from 'react';
import { ShieldCheck, Link2, Lock } from 'lucide-react';

export const TrustBadges: React.FC = () => {
  return (
    <div className="bg-[#F4F7FC] rounded-xl border border-[#DCE5F0] shadow-[0_2px_8px_rgba(11,31,58,0.03)] px-3 sm:px-4 py-2.5">
      <div className="flex flex-wrap items-center justify-center gap-x-4 gap-y-2 lg:grid lg:grid-cols-5 lg:gap-0 lg:divide-x lg:divide-slate-300/70">
        <div className="flex items-center justify-center gap-2 py-1 lg:py-0.5 px-2 sm:px-3">
          <ShieldCheck className="w-4 h-4 sm:w-5 sm:h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-xs sm:text-sm text-[#0B1F3A] tracking-tight whitespace-nowrap">CERT-In Compliant</span>
        </div>

        <div className="flex items-center justify-center gap-2 py-1 lg:py-0.5 px-2 sm:px-3">
          <svg viewBox="0 0 32 32" className="w-4 h-4 sm:w-5 sm:h-5 flex-shrink-0" aria-label="RBI Seal">
            <circle cx="16" cy="16" r="15" fill="#0B1F3A" stroke="#D97706" strokeWidth="1.8" />
            <circle cx="16" cy="16" r="11" fill="#FEF3C7" stroke="#B45309" strokeWidth="1" />
            <circle cx="16" cy="16" r="7.5" fill="#0B1F3A" />
            <path d="M16 10 L16 21 M13 13 Q16 10 19 13" stroke="#F59E0B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          </svg>
          <span className="font-bold text-xs sm:text-sm text-[#0B1F3A] tracking-tight whitespace-nowrap">RBI CTS-2010</span>
        </div>

        <div className="flex items-center justify-center gap-2 py-1 lg:py-0.5 px-2 sm:px-3">
          <Link2 className="w-4 h-4 sm:w-5 sm:h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-xs sm:text-sm text-[#0B1F3A] tracking-tight whitespace-nowrap">NPCI</span>
        </div>

        <div className="flex items-center justify-center gap-2 py-1 lg:py-0.5 px-2 sm:px-3">
          <svg viewBox="0 0 24 20" className="w-4 h-3.5 sm:w-5 sm:h-4 flex-shrink-0" aria-label="NIC Emblem">
            <rect x="1" y="2" width="22" height="2.6" rx="1" fill="#1D4ED8" />
            <rect x="1" y="6.8" width="22" height="2.6" rx="1" fill="#2563EB" />
            <rect x="1" y="11.6" width="22" height="2.6" rx="1" fill="#1D4ED8" />
            <rect x="1" y="16.4" width="15" height="2.6" rx="1" fill="#0B1F3A" />
          </svg>
          <span className="font-bold text-xs sm:text-sm text-[#0B1F3A] tracking-tight whitespace-nowrap">NIC</span>
        </div>

        <div className="flex items-center justify-center gap-2 py-1 lg:py-0.5 px-2 sm:px-3">
          <Lock className="w-4 h-4 sm:w-5 sm:h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-xs sm:text-sm text-[#0B1F3A] tracking-tight whitespace-nowrap">256-Bit SHA-2</span>
        </div>
      </div>
    </div>
  );
};
