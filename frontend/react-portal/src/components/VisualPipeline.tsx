import React from 'react';
import { Sliders, Search, DollarSign, PenTool, Flame, ArrowRight, ShieldCheck } from 'lucide-react';

export const VisualPipeline: React.FC = () => {
  const steps = [
    {
      num: '01',
      title: 'Bilateral & CLAHE',
      tag: 'Preprocessing',
      icon: <Sliders className="w-5 h-5 text-blue-600" />,
      detail: 'Deskew & Noise Polish',
      color: 'border-blue-200 bg-blue-50/50',
    },
    {
      num: '02',
      title: 'Normalized OCR',
      tag: 'Field Slicing',
      icon: <Search className="w-5 h-5 text-indigo-600" />,
      detail: 'Payee, Amount & Date',
      color: 'border-indigo-200 bg-indigo-50/50',
    },
    {
      num: '03',
      title: 'Legal Word Parser',
      tag: 'Semantic Triad',
      icon: <DollarSign className="w-5 h-5 text-emerald-600" />,
      detail: 'Lakhs / Crores Match',
      color: 'border-emerald-200 bg-emerald-50/50',
    },
    {
      num: '04',
      title: 'Siamese CNN',
      tag: 'Biometric Triad',
      icon: <PenTool className="w-5 h-5 text-purple-600" />,
      detail: '128-d Stroke Curvature',
      color: 'border-purple-200 bg-purple-50/50',
    },
    {
      num: '05',
      title: 'ELA & Clone Forensics',
      tag: 'Spectral Triad',
      icon: <Flame className="w-5 h-5 text-amber-600" />,
      detail: 'Heatmap & Erasure Spotting',
      color: 'border-amber-200 bg-amber-50/50',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-2 mb-6">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-6 bg-[#FF9933] rounded" />
          <h3 className="text-base font-extrabold text-[#0A2540]">
            5-Stage Automated Forensic Audit Engine
          </h3>
          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-700 uppercase">
            Synchronous Multi-Threaded
          </span>
        </div>
        <div className="flex items-center text-xs font-semibold text-emerald-700 bg-emerald-50 px-2.5 py-1 rounded-md border border-emerald-200">
          <ShieldCheck className="w-3.5 h-3.5 mr-1" />
          Zero-PII Compliance Verified
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 relative">
        {steps.map((step, idx) => (
          <div
            key={idx}
            className={`relative rounded-xl border p-4 transition-all duration-200 hover:shadow-md hover:-translate-y-0.5 ${step.color}`}
          >
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] font-mono font-black text-slate-400">{step.num}</span>
              <span className="text-[9px] font-bold uppercase tracking-wider px-1.5 py-0.5 rounded bg-white/80 text-slate-600 border border-slate-200">
                {step.tag}
              </span>
            </div>

            <div className="w-9 h-9 rounded-lg bg-white shadow-sm flex items-center justify-center mb-2.5">
              {step.icon}
            </div>

            <h4 className="font-extrabold text-sm text-[#0A2540]">{step.title}</h4>
            <div className="text-xs font-medium text-slate-600 mt-0.5">{step.detail}</div>

            {idx < steps.length - 1 && (
              <div className="hidden lg:block absolute -right-3 top-1/2 -translate-y-1/2 z-10 text-slate-300">
                <ArrowRight className="w-4 h-4" />
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};
