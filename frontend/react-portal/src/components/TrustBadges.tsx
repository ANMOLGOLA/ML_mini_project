import React from 'react';
import { ShieldCheck, Lock, Award, Server, CheckCircle2 } from 'lucide-react';

export const TrustBadges: React.FC = () => {
  const badges = [
    {
      title: 'CERT-In Certified',
      icon: <ShieldCheck className="w-5 h-5 text-emerald-600" />,
      tag: 'ISO 27001',
      bg: 'bg-emerald-50/70 border-emerald-200',
    },
    {
      title: 'RBI CTS-2010',
      icon: <Award className="w-5 h-5 text-amber-600" />,
      tag: 'Statutory Standard',
      bg: 'bg-amber-50/70 border-amber-200',
    },
    {
      title: 'NPCI Grid',
      icon: <CheckCircle2 className="w-5 h-5 text-blue-600" />,
      tag: '100+ Banks',
      bg: 'bg-blue-50/70 border-blue-200',
    },
    {
      title: 'NIC Sovereign Hosting',
      icon: <Server className="w-5 h-5 text-purple-600" />,
      tag: 'Tier-IV Centre',
      bg: 'bg-purple-50/70 border-purple-200',
    },
    {
      title: '256-Bit SHA Encryption',
      icon: <Lock className="w-5 h-5 text-indigo-600" />,
      tag: 'Tamper-Proof',
      bg: 'bg-indigo-50/70 border-indigo-200',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm">
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {badges.map((b, i) => (
          <div
            key={i}
            className={`p-3 rounded-xl border ${b.bg} flex items-center justify-between space-x-2`}
          >
            <div className="flex items-center space-x-2.5">
              <span className="p-1.5 rounded-lg bg-white shadow-xs border border-slate-200">
                {b.icon}
              </span>
              <span className="font-bold text-xs text-[#0A2540]">{b.title}</span>
            </div>
            <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700">
              {b.tag}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
};
