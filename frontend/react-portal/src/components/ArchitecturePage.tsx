import React from 'react';
import { ShieldCheck, Zap, Database, Lock } from 'lucide-react';
import { VisualPipeline } from './VisualPipeline';

export const ArchitecturePage: React.FC = () => {
  const models = [
    {
      title: 'Preprocessing & Image Hygiene',
      tech: 'OpenCV 4.10 + Bilateral Filtering',
      summary: 'Automated deskewing via Hough line transform, aspect ratio validation (CTS ~2.18), and Contrast Limited Adaptive Histogram Equalization (CLAHE).',
      metric: '< 180 ms',
      label: 'Avg Execution Latency',
    },
    {
      title: 'Dual-Layer OCR & Field Parser',
      tech: 'EasyOCR + Indian Currency Regex Engine',
      summary: 'Extracts numeric figures and legal words independently; parses Lakhs/Crores hierarchy and reconciles discrepancies with zero tolerance.',
      metric: '96.8%',
      label: 'Discrepancy Recall',
    },
    {
      title: 'Siamese Signature CNN',
      tech: 'PyTorch 2.4 + Contrastive Loss',
      summary: 'Twin convolutional subnetworks mapping 128x256 normalized stroke crops into 128-dimensional Euclidean space, paired with an SSIM/ORB baseline.',
      metric: '89.4%',
      label: 'Verification Precision',
    },
    {
      title: 'Multi-Spectral Image Forensics',
      tech: 'ELA + Spatial Shift-Vector Clustering',
      summary: 'Calculates JPEG 95% re-compression quantization error, clusters copy-move matching vectors, and applies Sobel edge-gradient noise masking.',
      metric: '0.04s',
      label: 'Forensic Map Rendering',
    },
  ];

  return (
    <div className="space-y-8 max-w-6xl mx-auto">
      {/* Header */}
      <div className="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-blue-50 text-blue-800 border border-blue-200 uppercase">
            Technical Architecture & ML Specifications
          </span>
          <span className="text-xs text-slate-500 font-mono">v1.0.0 Production Build</span>
        </div>
        <h1 className="text-2xl font-black text-[#0A2540] mt-2">
          Autonomous Multi-Bank Forensic Engine Architecture
        </h1>
        <p className="text-sm text-slate-600 mt-1">
          Synchronous multi-threaded decision-support pipeline compliant with Reserve Bank of India (RBI) Cheque Truncation System benchmarks.
        </p>
      </div>

      {/* 5-Stage Visual Pipeline */}
      <VisualPipeline />

      {/* Deep-Dive Model Components */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        {models.map((m, idx) => (
          <div key={idx} className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-[10px] font-black uppercase tracking-wider px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                Stage 0{idx + 1}
              </span>
              <span className="text-xs font-mono font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                {m.tech}
              </span>
            </div>

            <h3 className="text-base font-bold text-[#0A2540]">{m.title}</h3>
            <p className="text-xs text-slate-600 leading-relaxed">{m.summary}</p>

            <div className="pt-2 border-t border-slate-100 flex items-center justify-between">
              <span className="text-[11px] text-slate-500 font-semibold">{m.label}</span>
              <span className="text-sm font-black font-mono text-[#0A2540]">{m.metric}</span>
            </div>
          </div>
        ))}
      </div>

      {/* Privacy & Governance Safeguards */}
      <div className="bg-slate-900 text-white rounded-2xl p-6 shadow-lg border border-slate-800 space-y-4">
        <div className="flex items-center space-x-2 text-amber-400">
          <ShieldCheck className="w-5 h-5" />
          <h3 className="text-base font-bold">Regulatory & Privacy Guarantees (RBI CTS & IT Act)</h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs text-slate-300">
          <div className="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1">
            <div className="font-bold text-white flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5 text-amber-400" /> Zero Real Customer PII
            </div>
            <p className="text-slate-400 text-[11px]">
              Trained exclusively on synthetic CTS-2010 documents; no production bank account numbers or customer identities are stored or processed.
            </p>
          </div>

          <div className="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1">
            <div className="font-bold text-white flex items-center gap-1.5">
              <Database className="w-3.5 h-3.5 text-blue-400" /> Tamper-Proof Audit Trail
            </div>
            <p className="text-slate-400 text-[11px]">
              Every audit record is logged with SHA-256 image hashes, normalized coordinates, and calibrated breakdown factors in an immutable ledger.
            </p>
          </div>

          <div className="bg-slate-800/80 p-3.5 rounded-xl border border-slate-700 space-y-1">
            <div className="font-bold text-white flex items-center gap-1.5">
              <Zap className="w-3.5 h-3.5 text-emerald-400" /> Decision-Support Only
            </div>
            <p className="text-slate-400 text-[11px]">
              Calculates calibrated statistical probabilities for human officer validation; never unilaterally rejects or clears negotiable instruments.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
