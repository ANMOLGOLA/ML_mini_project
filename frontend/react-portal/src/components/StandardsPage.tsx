import React from 'react';
import { ShieldCheck, FileCheck, Layers, Eye, Cpu, AlertTriangle } from 'lucide-react';

export const StandardsPage: React.FC = () => {
  const specs = [
    {
      title: 'CTS-INDIA Watermark',
      clause: 'Clause 1.1 & 1.2',
      icon: <Layers className="w-5 h-5 text-blue-600" />,
      badges: ['Transmitted Light', 'Chemical Sensitisation'],
      mandate: 'Standardized paper with oval "CTS-INDIA" watermark visible against light. Resistant to acids, alkalis, bleaches, and organic solvents.',
      aiCheck: 'Sobel edge-gradient texture consistency & bilateral luminance validation.',
      color: 'border-blue-200 bg-blue-50/50',
    },
    {
      title: 'Anti-Copy VOID Pantograph',
      clause: 'Clause 1.3',
      icon: <Eye className="w-5 h-5 text-amber-600" />,
      badges: ['Photocopy Proof', 'High-Frequency Pattern'],
      mandate: 'Concealed "VOID" or "COPY" micro-pattern that manifests automatically upon color photocopying or desktop scanner duplication.',
      aiCheck: 'Error Level Analysis (ELA) & DCT quantization delta mapping.',
      color: 'border-amber-200 bg-amber-50/50',
    },
    {
      title: 'Alteration Prohibition',
      clause: 'Circular 1832/2010',
      icon: <FileCheck className="w-5 h-5 text-emerald-600" />,
      badges: ['No Overwriting', 'Strict Rejection'],
      mandate: 'Strict zero-tolerance policy on corrections in Payee name, numeric amount, or legal words. Any correction requires fresh instrument.',
      aiCheck: 'Dual-layer OCR comparing numeric digits vs. Indian legal currency words.',
      color: 'border-emerald-200 bg-emerald-50/50',
    },
    {
      title: 'Dual-Stage Signature Biometrics',
      clause: 'NPCI Benchmark',
      icon: <Cpu className="w-5 h-5 text-purple-600" />,
      badges: ['SSIM & ORB', 'PyTorch Siamese CNN'],
      mandate: 'Mandatory automated similarity index matching captured drawer signature against bank account opening card specimen.',
      aiCheck: '128-d Euclidean embedding distance evaluation & stroke curvature analysis.',
      color: 'border-purple-200 bg-purple-50/50',
    },
  ];

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Top Header */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex items-center justify-between flex-wrap gap-3">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-[#FF9933]/15 text-[#FF9933] border border-[#FF9933]/30 uppercase">
              RBI CTS-2010 Guidelines
            </span>
            <span className="text-xs text-slate-500 font-mono">DPSS.CO.CHD.No. 2010</span>
          </div>
          <h1 className="text-xl font-black text-[#0A2540] mt-1">
            CTS-2010 Cheque Security Specifications
          </h1>
        </div>

        <div className="flex items-center gap-2 text-xs font-bold text-emerald-800 bg-emerald-50 px-3 py-1.5 rounded-xl border border-emerald-200">
          <ShieldCheck className="w-4 h-4 text-emerald-600" />
          <span>Statutory Clearing Standard</span>
        </div>
      </div>

      {/* Grid of Clean Spec Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {specs.map((s, idx) => (
          <div key={idx} className={`rounded-2xl border p-5 ${s.color} space-y-3`}>
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-2">
                <span className="p-2 rounded-xl bg-white shadow-xs border border-slate-200">
                  {s.icon}
                </span>
                <div>
                  <h3 className="font-extrabold text-sm text-[#0A2540]">{s.title}</h3>
                  <div className="text-[10px] font-bold text-slate-500">{s.clause}</div>
                </div>
              </div>

              <div className="flex flex-wrap gap-1">
                {s.badges.map((b, bi) => (
                  <span
                    key={bi}
                    className="text-[9px] font-black uppercase px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700"
                  >
                    {b}
                  </span>
                ))}
              </div>
            </div>

            <div className="text-xs text-slate-700 font-medium bg-white/70 p-2.5 rounded-xl border border-slate-200/60 leading-relaxed">
              {s.mandate}
            </div>

            <div className="flex items-center gap-2 text-xs text-slate-800 bg-white p-2.5 rounded-xl border border-slate-200">
              <span className="font-bold text-[#0A2540] whitespace-nowrap text-[11px] uppercase">
                AI Validation:
              </span>
              <span className="text-[11px] font-mono font-medium text-slate-600 truncate">
                {s.aiCheck}
              </span>
            </div>
          </div>
        ))}
      </div>

      {/* Decision-Support Policy Strip (Minimal Text) */}
      <div className="bg-amber-50 rounded-2xl border border-amber-300 p-4 flex items-center justify-between gap-4 flex-wrap">
        <div className="flex items-center space-x-3">
          <AlertTriangle className="w-5 h-5 text-amber-600 flex-shrink-0" />
          <div className="text-xs text-amber-900 font-semibold">
            <span className="font-black uppercase tracking-wide">Decision-Support Mandate:</span> System provides calibrated statistical indices; final negotiable instrument settlement remains with authorized Human Clearing Officers.
          </div>
        </div>

        <div className="flex items-center gap-2 text-xs font-mono font-bold text-amber-900">
          <span className="px-2 py-1 rounded bg-amber-100 border border-amber-200">&lt; 30 Auto-Clear</span>
          <span className="px-2 py-1 rounded bg-amber-200 border border-amber-300">30-65 Review</span>
          <span className="px-2 py-1 rounded bg-red-100 text-red-900 border border-red-200">&ge; 65 Alert</span>
        </div>
      </div>
    </div>
  );
};
