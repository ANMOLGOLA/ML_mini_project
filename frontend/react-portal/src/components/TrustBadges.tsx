import React from 'react';
import { ShieldCheck, Landmark, Link2, Monitor, Lock } from 'lucide-react';

export const TrustBadges: React.FC = () => {
  const badges = [
    { title: 'CERT-In', icon: <ShieldCheck className="w-5 h-5 text-[#0B1F3A]" /> },
    { title: 'RBI CTS-2010', icon: <Landmark className="w-5 h-5 text-[#0B1F3A]" /> },
    { title: 'NPCI', icon: <Link2 className="w-5 h-5 text-[#0B1F3A]" /> },
    { title: 'NIC', icon: <Monitor className="w-5 h-5 text-[#0B1F3A]" /> },
    { title: 'SHA-256', icon: <Lock className="w-5 h-5 text-[#0B1F3A]" /> },
  ];

  return (
    <div className="bg-white rounded-2xl border border-[#DCE5F0] shadow-xs px-4 py-3.5">
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 divide-y sm:divide-y-0 lg:divide-x divide-slate-200">
        {badges.map((b, i) => (
          <div
            key={i}
            className="flex items-center justify-center gap-2.5 py-2 lg:py-1 px-3"
          >
            <span className="flex-shrink-0">{b.icon}</span>
            <span className="font-bold text-sm text-[#0B1F3A] tracking-tight">{b.title}</span>
          </div>
        ))}
      </div>
    </div>
  );
};
