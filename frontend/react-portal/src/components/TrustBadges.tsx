import React from 'react';
import { ShieldCheck, Lock, Award, Server, CheckCircle2 } from 'lucide-react';

export const TrustBadges: React.FC = () => {
  const badges = [
    {
      title: 'CERT-In Certified',
      subtitle: 'Cyber Security Audited',
      code: 'IT Act 2000 &bull; Sec 65B',
      icon: <ShieldCheck className="w-5 h-5 text-emerald-600" />,
      tag: 'ISO 27001',
      bg: 'bg-emerald-50/70 border-emerald-200',
    },
    {
      title: 'RBI CTS-2010 Compliant',
      subtitle: 'Mandatory Standards',
      code: 'Circular DPSS.CO.CHD',
      icon: <Award className="w-5 h-5 text-amber-600" />,
      tag: 'Statutory Standard',
      bg: 'bg-amber-50/70 border-amber-200',
    },
    {
      title: 'NPCI National Grid',
      subtitle: 'Interoperable Clearing',
      code: 'North / West / South Grids',
      icon: <CheckCircle2 className="w-5 h-5 text-blue-600" />,
      tag: '100+ Banks',
      bg: 'bg-blue-50/70 border-blue-200',
    },
    {
      title: 'NIC Sovereign Hosting',
      subtitle: 'National Data Centre',
      code: 'Tier-IV Infrastructure',
      icon: <Server className="w-5 h-5 text-purple-600" />,
      tag: 'MeitY Approved',
      bg: 'bg-purple-50/70 border-purple-200',
    },
    {
      title: '256-Bit SHA Cryptography',
      subtitle: 'Tamper-Evident Ledger',
      code: 'Cryptographic Audit Trail',
      icon: <Lock className="w-5 h-5 text-indigo-600" />,
      tag: 'Zero-PII Privacy',
      bg: 'bg-indigo-50/70 border-indigo-200',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4 pb-2 border-b border-slate-100">
        <div className="flex items-center space-x-2">
          <span className="w-2.5 h-4 bg-[#FF9933] rounded" />
          <span className="text-xs font-black uppercase text-[#0A2540] tracking-wider">
            Statutory Trust & Security Accreditations
          </span>
        </div>
        <span className="text-[10px] font-bold text-slate-500 uppercase tracking-widest">
          Government of India &bull; Ministry of Finance
        </span>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        {badges.map((b, i) => (
          <div
            key={i}
            className={`p-3 rounded-xl border ${b.bg} flex flex-col justify-between space-y-2 hover:shadow-md transition-all duration-200`}
          >
            <div className="flex items-center justify-between">
              <span className="p-1.5 rounded-lg bg-white shadow-xs border border-slate-200">
                {b.icon}
              </span>
              <span className="text-[9px] font-black uppercase tracking-wider px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700">
                {b.tag}
              </span>
            </div>
            <div>
              <div className="font-extrabold text-xs text-[#0A2540]">{b.title}</div>
              <div className="text-[10px] font-bold text-slate-600">{b.subtitle}</div>
              <div
                className="text-[9px] font-mono text-slate-500 mt-1 truncate"
                dangerouslySetInnerHTML={{ __html: b.code }}
              />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
