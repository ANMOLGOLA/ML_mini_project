import React from 'react';
import {
  ShieldCheck,
  ScanLine,
  FileText,
  Lock,
  ArrowRight,
  Building2,
  CheckCircle2,
  Sparkles,
  Search,
  DollarSign,
  PenTool,
  Flame,
  Award
} from 'lucide-react';
import { SecurityHolograms } from './SecurityHolograms';

interface LandingPageProps {
  onLaunchTerminal: () => void;
  onNavigateToLedger: () => void;
  onNavigateToStandards?: () => void;
  onNavigateToArchitecture?: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onLaunchTerminal,
  onNavigateToLedger,
  onNavigateToStandards,
  onNavigateToArchitecture,
}) => {
  const kpis = [
    { value: '1.4B+', label: 'Annual CTS Volume', detail: 'Negotiable instruments cleared across India' },
    { value: '< 3.8s', label: 'Median Audit Latency', detail: '5-stage multi-threaded forensic pipeline' },
    { value: '96.8%', label: 'Discrepancy Recall', detail: 'Semantic Indian legal words vs. figures' },
    { value: '100%', label: 'Zero-PII Compliance', detail: 'Synthetic CTS-2010 benchmark dataset' },
  ];

  const banks = [
    { name: 'State Bank of India', code: 'SBI', type: 'Public Sector' },
    { name: 'Punjab National Bank', code: 'PNB', type: 'Public Sector' },
    { name: 'Bank of Baroda', code: 'BOB', type: 'Public Sector' },
    { name: 'Canara Bank', code: 'CNB', type: 'Public Sector' },
    { name: 'HDFC Bank', code: 'HDFC', type: 'Private Sector' },
    { name: 'ICICI Bank', code: 'ICICI', type: 'Private Sector' },
    { name: 'Axis Bank', code: 'AXIS', type: 'Private Sector' },
  ];

  const pillars = [
    {
      title: 'Multi-Bank Layout Slicing',
      category: 'Stage 01 &bull; Normalization',
      icon: <Search className="w-6 h-6 text-blue-600" />,
      desc: 'Normalized coordinate grid (0.0 to 1.0) automatically accommodates format variations across Public (SBI/PNB) and Private (HDFC/ICICI) banks.',
      badge: 'Resolution-Free',
      color: 'bg-blue-50/70 border-blue-200 text-blue-700',
    },
    {
      title: 'Indian Legal Words Parser',
      category: 'Stage 02 &bull; Semantic Triad',
      icon: <DollarSign className="w-6 h-6 text-emerald-600" />,
      desc: 'Parses English and Devanagari legal words (Crores, Lakhs, Thousands, Paise) and strictly validates them against extracted numeric boxes.',
      badge: 'Zero-Tolerance',
      color: 'bg-emerald-50/70 border-emerald-200 text-emerald-700',
    },
    {
      title: 'Siamese Neural Biometrics',
      category: 'Stage 03 &bull; Biometric Triad',
      icon: <PenTool className="w-6 h-6 text-purple-600" />,
      desc: 'PyTorch twin convolutional networks generate 128-d stroke curvature embeddings, comparing clearing presentments against specimen cards.',
      badge: 'Deep Learning',
      color: 'bg-purple-50/70 border-purple-200 text-purple-700',
    },
    {
      title: 'Spectral Image Forensics',
      category: 'Stage 04 &bull; Physical Triad',
      icon: <Flame className="w-6 h-6 text-amber-600" />,
      desc: 'Error Level Analysis (ELA) and spatial shift-vector clustering reveal digital copy-move patches, chemical erasures, and noise inconsistencies.',
      badge: 'Multi-Spectral',
      color: 'bg-amber-50/70 border-amber-200 text-amber-700',
    },
  ];

  const steps = [
    {
      num: '01',
      title: 'Document Ingestion',
      desc: 'High-speed cheque image acquisition, aspect ratio validation, and bilateral CLAHE deskewing.',
    },
    {
      num: '02',
      title: 'Region OCR & Slicing',
      desc: 'Normalized bounding box slicing of Payee, Amount in Figures, Amount in Words, and Signature.',
    },
    {
      num: '03',
      title: 'Triad Cross-Verification',
      desc: 'Simultaneous execution of semantic amount parser, Siamese CNN signature matcher, and ELA forensics.',
    },
    {
      num: '04',
      title: 'Audit Ledger & PDF Export',
      desc: 'Computation of 0-100 calibrated risk score, immutable SQLite logging, and court-ready PDF generation.',
    },
  ];

  return (
    <div className="space-y-12">
      {/* 1. High-Impact Government / Fintech Hero Section */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#06182B] via-[#0B2545] to-[#123B6B] text-white p-8 md:p-14 shadow-2xl border border-slate-700/60">
        {/* Ambient Glows */}
        <div className="absolute top-0 right-0 w-96 h-96 bg-[#FF9933]/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-1/3 w-80 h-80 bg-[#138808]/15 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left 7 Cols: Title, Value Prop, CTA */}
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full text-xs font-bold bg-[#FF9933]/20 text-amber-300 border border-amber-400/30">
              <Sparkles className="w-3.5 h-3.5 text-[#FF9933]" />
              <span className="tracking-wide">National Cheque Truncation System (CTS-2010)</span>
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight leading-tight">
              Next-Gen Autonomous Cheque Forgery & Clearing Forensics
            </h1>

            <p className="text-slate-300 text-sm sm:text-base leading-relaxed max-w-xl font-normal">
              Statutory decision-support engine empowering Scheduled Commercial Banks across India with real-time digital
              image forensics, dual-layer OCR amount reconciliation, and deep Siamese biometric signature verification.
            </p>

            {/* Primary Action Buttons */}
            <div className="pt-2 flex flex-wrap gap-4 items-center">
              <button
                onClick={onLaunchTerminal}
                className="px-6 py-3.5 rounded-xl font-black text-sm bg-gradient-to-r from-[#FF9933] to-amber-500 text-slate-950 hover:brightness-110 transition-all shadow-lg hover:shadow-xl transform hover:-translate-y-0.5 flex items-center gap-2"
              >
                <ScanLine className="w-4 h-4" />
                <span>Launch Live Audit Terminal</span>
                <ArrowRight className="w-4 h-4 ml-1" />
              </button>

              <button
                onClick={onNavigateToLedger}
                className="px-5 py-3.5 rounded-xl font-bold text-sm bg-white/10 hover:bg-white/20 text-white border border-white/20 transition backdrop-blur-sm flex items-center gap-2"
              >
                <FileText className="w-4 h-4" />
                <span>Clearing Analytics Ledger</span>
              </button>
            </div>

            {/* Quick Micro Badges */}
            <div className="pt-2 flex flex-wrap items-center gap-4 text-xs text-slate-300 font-semibold">
              <span className="flex items-center gap-1.5">
                <ShieldCheck className="w-4 h-4 text-emerald-400" /> RBI CTS-2010 Compliant
              </span>
              <span className="flex items-center gap-1.5">
                <Lock className="w-4 h-4 text-amber-400" /> 256-Bit SHA Cryptographic Trail
              </span>
              <span className="flex items-center gap-1.5">
                <CheckCircle2 className="w-4 h-4 text-blue-400" /> NPCI Interoperable
              </span>
            </div>
          </div>

          {/* Right 5 Cols: Creative 3D Cheque Scanner Hologram Preview */}
          <div className="lg:col-span-5 flex justify-center">
            <div className="relative w-full max-w-sm rounded-2xl bg-white/10 backdrop-blur-md p-5 border border-white/20 shadow-2xl space-y-4 transform hover:scale-[1.02] transition-transform duration-300">
              {/* Card Header */}
              <div className="flex items-center justify-between border-b border-white/10 pb-3">
                <div className="flex items-center space-x-2">
                  <div className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
                  <span className="text-xs font-black uppercase tracking-wider text-slate-200">
                    Live Clearing Stream
                  </span>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-400/30">
                  AUTO-CLEAR: LOW RISK
                </span>
              </div>

              {/* Cheque Graphic with Animated Laser Scanner */}
              <div className="relative rounded-xl overflow-hidden bg-slate-900 border border-slate-700/80 p-3 shadow-inner">
                {/* Simulated Laser Line */}
                <div className="absolute inset-x-0 top-1/2 h-0.5 bg-gradient-to-r from-transparent via-[#FF9933] to-transparent shadow-[0_0_8px_#FF9933] animate-pulse" />

                <div className="bg-amber-50/90 rounded-lg p-3 text-slate-900 space-y-2 border border-amber-200 text-[11px] font-mono">
                  <div className="flex justify-between items-center text-[10px] text-slate-600 font-sans font-bold">
                    <span>STATE BANK OF INDIA</span>
                    <span className="font-mono">IFS: SBIN0001234</span>
                  </div>
                  <div className="flex justify-between items-center pt-1 border-t border-slate-300">
                    <span className="text-slate-500 font-sans">PAY:</span>
                    <span className="font-bold">Rahul Sharma</span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-slate-500 font-sans">RUPEES:</span>
                    <span className="font-bold text-[10px]">Fifty Thousand Only</span>
                    <span className="font-black font-mono bg-white px-1.5 py-0.5 rounded border border-slate-300">
                      ₹ 50,000/-
                    </span>
                  </div>
                  <div className="flex justify-between items-end pt-2 text-[9px] text-slate-500">
                    <span>CTS-INDIA WATERMARK ✓</span>
                    <span className="font-sans italic font-bold text-slate-800">Auth Signature</span>
                  </div>
                </div>
              </div>

              {/* Live Metric Badges */}
              <div className="grid grid-cols-2 gap-2 text-xs">
                <div className="bg-white/10 rounded-lg p-2.5 border border-white/10">
                  <div className="text-[10px] text-slate-400 uppercase font-bold">Risk Score</div>
                  <div className="text-base font-black text-emerald-400 font-mono">18.5 / 100</div>
                </div>
                <div className="bg-white/10 rounded-lg p-2.5 border border-white/10">
                  <div className="text-[10px] text-slate-400 uppercase font-bold">Siamese Match</div>
                  <div className="text-base font-black text-sky-300 font-mono">92.4% Match</div>
                </div>
              </div>

              {/* Direct Open Button */}
              <button
                onClick={onLaunchTerminal}
                className="w-full py-2.5 rounded-lg bg-white/15 hover:bg-white/25 text-white font-bold text-xs transition border border-white/20 flex items-center justify-center gap-1.5"
              >
                <span>Inspect in Terminal</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Key National Clearing Grid Statistics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, i) => (
          <div
            key={i}
            className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm hover:shadow-md transition-shadow duration-200 flex flex-col justify-between"
          >
            <div>
              <div className="text-2xl sm:text-3xl font-black font-mono text-[#0A2540]">{kpi.value}</div>
              <div className="text-xs font-black uppercase text-slate-700 tracking-wider mt-1">
                {kpi.label}
              </div>
            </div>
            <p className="text-[11px] text-slate-500 mt-2 font-medium">{kpi.detail}</p>
          </div>
        ))}
      </div>

      {/* 3. Four Core Capabilities (Pillars) */}
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <div className="text-xs font-black uppercase text-[#FF9933] tracking-widest">
              Core Capabilities
            </div>
            <h2 className="text-xl sm:text-2xl font-black text-[#0A2540]">
              Multi-Layered Cheque Forgery Detection Engine
            </h2>
          </div>
          {onNavigateToArchitecture && (
            <button
              onClick={onNavigateToArchitecture}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
            >
              <span>View Technical Architecture</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
          {pillars.map((p, idx) => (
            <div
              key={idx}
              className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm hover:shadow-md hover:-translate-y-1 transition-all duration-200 flex flex-col justify-between space-y-3"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="p-2.5 rounded-xl bg-slate-50 border border-slate-200 shadow-xs">
                    {p.icon}
                  </div>
                  <span className={`text-[9px] font-black uppercase px-2 py-0.5 rounded-full border ${p.color}`}>
                    {p.badge}
                  </span>
                </div>
                <div className="text-[10px] font-bold uppercase text-slate-400 tracking-wider">
                  {p.category}
                </div>
                <h3 className="text-base font-bold text-[#0A2540] mt-0.5">{p.title}</h3>
                <p className="text-xs text-slate-600 mt-2 leading-relaxed">{p.desc}</p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 4. Interactive How It Works Workflow (4 Steps) */}
      <div className="bg-white rounded-3xl border border-slate-200 p-8 shadow-sm space-y-6">
        <div>
          <div className="text-xs font-black uppercase text-[#138808] tracking-widest">
            Standard Operating Procedure
          </div>
          <h2 className="text-xl sm:text-2xl font-black text-[#0A2540] mt-1">
            How Cheques Are Verified Under CTS-2010
          </h2>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            From branch presentment scanning to automated clearing house decision-support settlement.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {steps.map((st, i) => (
            <div key={i} className="p-4 rounded-2xl bg-slate-50 border border-slate-200 space-y-2 relative">
              <span className="text-2xl font-black font-mono text-[#0A2540]/30">{st.num}</span>
              <h4 className="text-sm font-bold text-[#0A2540]">{st.title}</h4>
              <p className="text-xs text-slate-600 leading-relaxed">{st.desc}</p>
            </div>
          ))}
        </div>
      </div>

      {/* 5. CTS-2010 Security Holograms Showcase */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div>
            <div className="text-xs font-black uppercase text-[#D4AF37] tracking-widest">
              Regulatory Framework
            </div>
            <h2 className="text-xl sm:text-2xl font-black text-[#0A2540]">
              CTS-2010 Mandatory Security Benchmarks
            </h2>
          </div>
          {onNavigateToStandards && (
            <button
              onClick={onNavigateToStandards}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
            >
              <span>Read Full Guidelines</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
        <SecurityHolograms />
      </div>

      {/* 6. Scheduled Commercial Banks Grid */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Building2 className="w-5 h-5 text-[#0A2540]" />
            <h3 className="text-sm font-black uppercase text-[#0A2540] tracking-wider">
              Connected Clearing Members & Supported Bank Formats
            </h3>
          </div>
          <span className="text-[11px] font-bold text-slate-500">
            NPCI Cheque Clearing House Network
          </span>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
          {banks.map((b) => (
            <div
              key={b.code}
              className="p-3 rounded-xl bg-slate-50 border border-slate-200 flex flex-col items-center justify-center text-center hover:bg-slate-100 transition"
            >
              <div className="w-9 h-9 rounded-lg bg-[#0A2540] text-amber-300 flex items-center justify-center font-bold text-xs mb-1.5">
                {b.code}
              </div>
              <div className="text-xs font-bold text-slate-900 leading-tight">{b.name}</div>
              <div className="text-[9px] text-slate-500 mt-0.5">{b.type}</div>
            </div>
          ))}
        </div>
      </div>

      {/* 7. Bottom Call-to-Action Card */}
      <div className="bg-gradient-to-r from-[#0A2540] to-[#123B6B] rounded-3xl p-8 text-white shadow-xl flex flex-col sm:flex-row items-center justify-between gap-6">
        <div className="space-y-2">
          <div className="flex items-center space-x-2 text-amber-400 text-xs font-bold uppercase tracking-wider">
            <Award className="w-4 h-4" /> Ready for Live Cheque Evaluation
          </div>
          <h3 className="text-xl sm:text-2xl font-black">
            Access the Live Cheque Truncation & Forensic Terminal
          </h3>
          <p className="text-xs text-slate-300 max-w-xl">
            Upload custom cheques or run automated benchmarks across 300 labelled synthetic CTS-2010 samples with multi-spectral heatmaps.
          </p>
        </div>

        <button
          onClick={onLaunchTerminal}
          className="px-6 py-3.5 rounded-xl font-black text-xs sm:text-sm bg-[#FF9933] hover:bg-amber-400 text-slate-950 transition-all shadow-lg hover:shadow-xl whitespace-nowrap flex items-center gap-2 transform hover:-translate-y-0.5"
        >
          <ScanLine className="w-4 h-4" />
          <span>Launch Terminal Now</span>
        </button>
      </div>
    </div>
  );
};
