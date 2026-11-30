import React from 'react';
import { ShieldCheck, Eye, Layers, Lock, FileCheck } from 'lucide-react';

export const SecurityHolograms: React.FC = () => {
  const specs = [
    {
      title: 'CTS-INDIA Watermark',
      clause: 'RBI Standard Clause 1.1',
      icon: <Layers className="w-5 h-5 text-blue-600" />,
      highlight: 'Transmitted Light Verified',
      status: 'Active Spec',
      color: 'from-blue-500/10 to-indigo-500/5 border-blue-200',
    },
    {
      title: 'Anti-Copy VOID Pantograph',
      clause: 'Anti-Scanner Clause 1.3',
      icon: <Eye className="w-5 h-5 text-amber-600" />,
      highlight: 'Photocopy Detection Pattern',
      status: 'Active Spec',
      color: 'from-amber-500/10 to-orange-500/5 border-amber-200',
    },
    {
      title: 'Zero Alteration Mandate',
      clause: 'RBI Clearing Circular 2010',
      icon: <FileCheck className="w-5 h-5 text-emerald-600" />,
      highlight: 'Strict No-Correction Policy',
      status: 'Mandatory',
      color: 'from-emerald-500/10 to-teal-500/5 border-emerald-200',
    },
    {
      title: '256-Bit Audit Trail',
      clause: 'IT Act 2000 Section 65B',
      icon: <Lock className="w-5 h-5 text-purple-600" />,
      highlight: 'Tamper-Evident SHA Hash',
      status: 'Cryptographic',
      color: 'from-purple-500/10 to-pink-500/5 border-purple-200',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-5 bg-[#D4AF37] rounded" />
          <h4 className="text-sm font-extrabold text-[#0A2540] uppercase tracking-wider">
            CTS-2010 Benchmark Security Standards
          </h4>
        </div>
        <span className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
          Reserve Bank of India Guidelines
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {specs.map((spec, i) => (
          <div
            key={i}
            className={`p-4 rounded-xl border bg-gradient-to-br ${spec.color} transition-all duration-200 hover:shadow-sm`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="p-2 rounded-lg bg-white shadow-xs border border-slate-200">
                {spec.icon}
              </span>
              <span className="text-[9px] font-black uppercase tracking-wider px-2 py-0.5 rounded-full bg-white text-slate-700 border border-slate-200">
                {spec.status}
              </span>
            </div>
            <h5 className="font-extrabold text-sm text-[#0A2540] mb-0.5">{spec.title}</h5>
            <div className="text-[11px] font-semibold text-slate-500 mb-2">{spec.clause}</div>
            <div className="inline-flex items-center text-[11px] font-bold text-slate-700 bg-white/80 px-2 py-1 rounded border border-slate-200/80 w-full">
              <ShieldCheck className="w-3.5 h-3.5 mr-1 text-emerald-600" />
              {spec.highlight}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
