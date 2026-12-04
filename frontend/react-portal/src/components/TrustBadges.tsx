import React from 'react';
import { ShieldCheck, Link2, Lock } from 'lucide-react';

export const TrustBadges: React.FC = () => {
  return (
    <div className="bg-[#F4F7FC] rounded-xl border border-[#DCE5F0] shadow-[0_2px_8px_rgba(11,31,58,0.03)] px-4 py-2.5">
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 divide-y sm:divide-y-0 lg:divide-x divide-slate-300/70">
        {/* 1. CERT-In Compliant */}
        <div className="flex items-center justify-center gap-2.5 py-1.5 lg:py-0.5 px-3">
          <ShieldCheck className="w-5 h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">CERT-In Compliant</span>
        </div>

        {/* 2. RBI CTS-2010 with Mini Gold Seal */}
        <div className="flex items-center justify-center gap-2.5 py-1.5 lg:py-0.5 px-3">
          <svg viewBox="0 0 32 32" className="w-5 h-5 flex-shrink-0" aria-label="RBI Seal">
            <circle cx="16" cy="16" r="15" fill="#0B1F3A" stroke="#D97706" strokeWidth="1.8" />
            <circle cx="16" cy="16" r="11" fill="#FEF3C7" stroke="#B45309" strokeWidth="1" />
            <circle cx="16" cy="16" r="7.5" fill="#0B1F3A" />
            <path d="M16 10 L16 21 M13 13 Q16 10 19 13" stroke="#F59E0B" strokeWidth="1.4" fill="none" strokeLinecap="round" />
          </svg>
          <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">RBI CTS-2010</span>
        </div>

        {/* 3. NPCI */}
        <div className="flex items-center justify-center gap-2.5 py-1.5 lg:py-0.5 px-3">
          <Link2 className="w-5 h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">NPCI</span>
        </div>

        {/* 4. NIC with Sovereign Blue Stripes Mark */}
        <div className="flex items-center justify-center gap-2.5 py-1.5 lg:py-0.5 px-3">
          <svg viewBox="0 0 24 20" className="w-5 h-4 flex-shrink-0" aria-label="NIC Emblem">
            <rect x="1" y="2" width="22" height="2.6" rx="1" fill="#1D4ED8" />
            <rect x="1" y="6.8" width="22" height="2.6" rx="1" fill="#2563EB" />
            <rect x="1" y="11.6" width="22" height="2.6" rx="1" fill="#1D4ED8" />
            <rect x="1" y="16.4" width="15" height="2.6" rx="1" fill="#0B1F3A" />
          </svg>
          <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">NIC</span>
        </div>

        {/* 5. 256-Bit SHA-2 */}
        <div className="flex items-center justify-center gap-2.5 py-1.5 lg:py-0.5 px-3">
          <Lock className="w-5 h-5 text-[#0B1F3A] flex-shrink-0" />
          <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">256-Bit SHA-2</span>
        </div>
      </div>
    </div>
  );
};
