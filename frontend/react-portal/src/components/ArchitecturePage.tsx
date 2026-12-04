import React from 'react';
import { ShieldCheck, Zap, Database, Lock } from 'lucide-react';
import { VisualPipeline } from './VisualPipeline';

export const ArchitecturePage: React.FC = () => {
  const models = [
    {
      title: 'Preprocessing & Image Hygiene',
      tech: 'OpenCV + Bilateral + LAB CLAHE',
      chips: ['>=600x250 Guard', 'minAreaRect Deskew', '8x8 CLAHE'],
      metric: '100.0%',
      label: 'Hygiene & Deskew Pass Rate',
    },
    {
      title: 'Layout-Aware OCR & Currency Engine',
      tech: 'EasyOCR + Indian Place-Value Parser',
      chips: ['CRAFT + CRNN', 'Crores / Lakhs / Paise', 'Conf < 0.40 Abstain'],
      metric: '100.0%',
      label: 'Clean Payee & Digits OCR',
    },
    {
      title: 'Trained Siamese Signature CNN',
      tech: 'PyTorch + SSIM/ORB Hybrid',
      chips: ['128-D L2 Embeddings', 'Vault / Uploaded Ref', 'Cosine Loss'],
      metric: '0.9772',
      label: 'Disjoint-Signer Val ROC-AUC',
      accent: 'border-l-[#6366F1]',
    },
    {
      title: 'Multi-Spectral Image Forensics',
      tech: 'ELA Q=90 + Shift-Vector ORB',
      chips: ['JPEG Q=90 Residual', '>=5 Vector Copy-Move', 'Jet Heatmap'],
      metric: '0.842 F1',
      label: 'Held-Out Tamper Forensics',
      accent: 'border-l-[#F59E0B]',
    },
  ];

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      {/* Header */}
      <div className="bg-white rounded-2xl border border-[#DCE5F0] p-6 shadow-sm flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-[#E3EEFA] text-[#0B1F3A] border border-[#C6DAF0] uppercase">
              ML Engine & Cloud Stack
            </span>
            <span className="text-xs text-slate-500 font-mono">3.08s Median &bull; 93/93 Tests</span>
          </div>
          <h1 className="text-2xl font-bold text-[#0B1F3A] mt-2">
            Multi-Bank Forensic Audit Architecture
          </h1>
        </div>
        <div className="flex flex-wrap gap-2 text-xs font-mono font-bold">
          <span className="px-3 py-1.5 rounded-xl bg-[#F2F6FB] text-[#0B1F3A] border border-[#DCE5F0]">
            Vercel CDN (React 19 + WebRTC)
          </span>
          <span className="px-3 py-1.5 rounded-xl bg-emerald-50 text-emerald-800 border border-emerald-200">
            HF ZeroGPU (FastAPI + SQLite + ReportLab)
          </span>
        </div>
      </div>

      {/* 5-Stage Visual Pipeline */}
      <VisualPipeline />

      {/* Deep-Dive Model Components */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {models.map((m, idx) => (
          <div
            key={idx}
            className={`bg-white rounded-2xl border border-[#DCE5F0] border-l-4 ${
              idx === 0 ? 'border-l-[#2563EB]' : idx === 1 ? 'border-l-[#22C55E]' : idx === 2 ? 'border-l-[#6366F1]' : 'border-l-[#F59E0B]'
            } p-5 shadow-sm space-y-3`}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-[#E3EEFA] text-[#0B1F3A]">
                Stage 0{idx + 1}
              </span>
              <span className="text-xs font-mono font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                {m.tech}
              </span>
            </div>

            <h3 className="text-base font-bold text-[#0B1F3A]">{m.title}</h3>

            <div className="flex flex-wrap gap-1.5">
              {m.chips.map((c, ci) => (
                <span
                  key={ci}
                  className="text-xs font-semibold px-2.5 py-1 rounded-md bg-[#F2F6FB] border border-[#DCE5F0] text-[#0B1F3A]"
                >
                  {c}
                </span>
              ))}
            </div>

            <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
              <span className="text-xs text-slate-500 font-semibold">{m.label}</span>
              <span className="text-sm font-bold font-mono text-[#0B1F3A]">{m.metric}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Privacy & Governance Safeguards */}
      <div className="bg-[#0B1F3A] text-white rounded-2xl p-6 shadow-lg border border-[#1B355C] space-y-4">
        <div className="flex items-center space-x-2 text-[#FF9933]">
          <ShieldCheck className="w-5 h-5" />
          <h3 className="text-base font-bold text-white">Governance & Compliance Safeguards</h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
          <div className="bg-white/5 p-3.5 rounded-xl border border-white/10 flex items-center gap-2.5">
            <Lock className="w-4 h-4 text-[#FF9933] flex-shrink-0" />
            <span className="font-bold text-white">Zero Customer PII (100% Synthetic)</span>
          </div>

          <div className="bg-white/5 p-3.5 rounded-xl border border-white/10 flex items-center gap-2.5">
            <Database className="w-4 h-4 text-sky-300 flex-shrink-0" />
            <span className="font-bold text-white">SQLite Officer Stamps & PDF Trail</span>
          </div>

          <div className="bg-white/5 p-3.5 rounded-xl border border-white/10 flex items-center gap-2.5">
            <Zap className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            <span className="font-bold text-white">Decision-Support Only (Abstains on Doubt)</span>
          </div>
        </div>
      </div>
    </div>
  );
};
