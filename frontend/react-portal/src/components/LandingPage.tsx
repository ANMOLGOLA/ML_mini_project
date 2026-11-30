import React from 'react';
import { ArrowRight, Search, DollarSign, PenTool, Flame, Cpu } from 'lucide-react';

interface LandingPageProps {
  onLaunchTerminal: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onLaunchTerminal }) => {
  return (
    <div className="space-y-8 animate-fadeIn">
      {/* High-Impact Government Hero Card */}
      <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-[#0A2540] via-[#0F355A] to-[#1E3A8A] text-white p-8 md:p-12 shadow-xl border border-slate-700/50">
        <div className="absolute right-0 bottom-0 translate-x-12 translate-y-12 w-80 h-80 bg-[#FF9933]/10 rounded-full blur-3xl pointer-events-none" />

        <div className="max-w-4xl relative z-10 space-y-4">
          <div className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-[#FF9933]/20 text-amber-300 border border-amber-400/30 font-devanagari">
            केंद्रीय चेक समाशोधन एवं जालसाजी निवारण पोर्टल
          </div>

          <h2 className="text-2xl md:text-4xl font-extrabold tracking-tight leading-tight">
            Automated Cheque Forgery & Payee Discrepancy Audit Terminal
          </h2>

          <p className="text-slate-200 text-sm md:text-base leading-relaxed max-w-3xl">
            Empowering authorized clearing officers across Scheduled Commercial Banks with real-time digital forensics,
            multi-bank CTS-2010 layout parsing, semantic Indian legal currency validation, and deep Siamese biometric signature verification.
            Designed strictly as an explainable decision-support engine under RBI CTS guidelines.
          </p>

          {/* Quick Metrics Bar */}
          <div className="pt-2 grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="bg-white/10 backdrop-blur-md border border-white/15 rounded-lg p-3">
              <div className="text-lg font-black text-sky-300">CTS-2010</div>
              <div className="text-[10px] uppercase font-bold text-slate-300 tracking-wider">Mandate Standard</div>
            </div>
            <div className="bg-white/10 backdrop-blur-md border border-white/15 rounded-lg p-3">
              <div className="text-lg font-black text-sky-300">3.82 s</div>
              <div className="text-[10px] uppercase font-bold text-slate-300 tracking-wider">Median Latency</div>
            </div>
            <div className="bg-white/10 backdrop-blur-md border border-white/15 rounded-lg p-3">
              <div className="text-lg font-black text-sky-300">96.8%</div>
              <div className="text-[10px] uppercase font-bold text-slate-300 tracking-wider">Amount Discrepancy</div>
            </div>
            <div className="bg-white/10 backdrop-blur-md border border-white/15 rounded-lg p-3">
              <div className="text-lg font-black text-sky-300">100% PII Free</div>
              <div className="text-[10px] uppercase font-bold text-slate-300 tracking-wider">Privacy Mandated</div>
            </div>
          </div>

          <div className="pt-4 flex flex-wrap gap-4">
            <button
              onClick={onLaunchTerminal}
              className="inline-flex items-center px-6 py-3 rounded-lg font-bold text-sm bg-[#FF9933] text-slate-950 hover:bg-amber-400 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5"
            >
              <span>Launch Live Audit Terminal</span>
              <ArrowRight className="w-4 h-4 ml-2" />
            </button>
          </div>
        </div>
      </div>

      {/* Core Capabilities Grid */}
      <div>
        <h3 className="text-lg font-extrabold text-[#0A2540] mb-4 flex items-center">
          <span className="w-1.5 h-5 bg-[#FF9933] rounded mr-2.5 inline-block" />
          National CTS-2010 Audit Capabilities
        </h3>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="bg-white border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center mb-3">
              <Search className="w-5 h-5" />
            </div>
            <h4 className="font-bold text-sm text-[#0A2540] mb-1">Multi-Bank Layout Slicing</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Supports Public (SBI) and Private (HDFC/ICICI) templates using resolution-independent normalized coordinates (0.0 to 1.0) with automated deskewing.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center mb-3">
              <DollarSign className="w-5 h-5" />
            </div>
            <h4 className="font-bold text-sm text-[#0A2540] mb-1">Indian Legal Words Parser</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Reconciles numerical amounts against legal words (Crores, Lakhs, Thousands, Paise, "Only") to catch extra-zero injection fraud instantly.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center mb-3">
              <PenTool className="w-5 h-5" />
            </div>
            <h4 className="font-bold text-sm text-[#0A2540] mb-1">Siamese Biometric Match</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Dual-branch PyTorch Siamese CNN evaluating 128-d stroke curvature embeddings alongside classical SSIM to isolate forged variations.
            </p>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl p-5 hover:shadow-md transition-shadow">
            <div className="w-10 h-10 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center mb-3">
              <Flame className="w-5 h-5" />
            </div>
            <h4 className="font-bold text-sm text-[#0A2540] mb-1">Forensic Anomaly Heatmap</h4>
            <p className="text-xs text-slate-600 leading-relaxed">
              Error Level Analysis (ELA) and ORB shift-vector clustering reveal copy-move patches, chemical erasures, and compression splices in color overlays.
            </p>
          </div>
        </div>
      </div>

      {/* Operational 4-Stage Clearing Flow */}
      <div className="bg-white border border-slate-200 rounded-xl p-6">
        <h3 className="text-base font-extrabold text-[#0A2540] mb-4 flex items-center">
          <Cpu className="w-5 h-5 text-blue-600 mr-2" />
          End-to-End CTS-2010 Clearing Verification Pipeline
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="p-4 rounded-lg bg-slate-50 border-l-4 border-sky-500">
            <div className="text-xs font-bold text-sky-800 uppercase mb-1">Stage 1 &bull; Hygiene</div>
            <div className="text-sm font-bold text-slate-800">Scan Validation</div>
            <div className="text-xs text-slate-600 mt-1">Aspect ratio check, min 600x250, deskewing up to 15°, and CLAHE contrast.</div>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border-l-4 border-emerald-500">
            <div className="text-xs font-bold text-emerald-800 uppercase mb-1">Stage 2 &bull; Extraction</div>
            <div className="text-sm font-bold text-slate-800">Layout Field OCR</div>
            <div className="text-xs text-slate-600 mt-1">Slices Payee, Figures, Words, and Signature crops using normalized coordinates.</div>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border-l-4 border-amber-500">
            <div className="text-xs font-bold text-amber-800 uppercase mb-1">Stage 3 &bull; Verification</div>
            <div className="text-sm font-bold text-slate-800">Triad AI Audit</div>
            <div className="text-xs text-slate-600 mt-1">Executes Amount Discrepancy, Siamese Signature verification, and ELA Forensics.</div>
          </div>

          <div className="p-4 rounded-lg bg-slate-50 border-l-4 border-purple-500">
            <div className="text-xs font-bold text-purple-800 uppercase mb-1">Stage 4 &bull; Decision</div>
            <div className="text-sm font-bold text-slate-800">Risk Score & Report</div>
            <div className="text-xs text-slate-600 mt-1">Computes 0-100 risk score, logs metadata in SQLite, and emits ReportLab PDF.</div>
          </div>
        </div>
      </div>
    </div>
  );
};
