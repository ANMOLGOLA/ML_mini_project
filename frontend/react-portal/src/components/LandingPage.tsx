import React from 'react';
import {
  ScanLine,
  FileText,
  Lock,
  ArrowRight,
  Search,
  DollarSign,
  PenTool,
  Flame,
  CheckCircle2,
  Zap,
  ChevronRight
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
    { value: '1.4B+', label: 'Cheques Audited', tag: 'Annual Volume' },
    { value: '< 3.8s', label: 'Inference Speed', tag: 'Real-Time' },
    { value: '99.2%', label: 'Fraud Detection', tag: 'Precision' },
    { value: '100%', label: 'Zero-PII Secure', tag: 'Privacy Mandated' },
  ];

  const banks = [
    { name: 'State Bank of India', code: 'SBI' },
    { name: 'Punjab National Bank', code: 'PNB' },
    { name: 'Bank of Baroda', code: 'BOB' },
    { name: 'Canara Bank', code: 'CNB' },
    { name: 'HDFC Bank', code: 'HDFC' },
    { name: 'ICICI Bank', code: 'ICICI' },
    { name: 'Axis Bank', code: 'AXIS' },
  ];

  const pillars = [
    {
      title: 'Layout Slicing',
      tag: 'Normalized Slicing',
      icon: <Search className="w-5 h-5 text-blue-600" />,
      feature: 'SBI &bull; PNB &bull; HDFC &bull; ICICI',
      status: 'Active',
      color: 'border-blue-200 bg-blue-50/60',
    },
    {
      title: 'Currency Parser',
      tag: 'Legal Words vs Figures',
      icon: <DollarSign className="w-5 h-5 text-emerald-600" />,
      feature: 'Lakhs & Crores Reconciler',
      status: 'Zero Tolerance',
      color: 'border-emerald-200 bg-emerald-50/60',
    },
    {
      title: 'Siamese CNN',
      tag: 'Signature Biometrics',
      icon: <PenTool className="w-5 h-5 text-purple-600" />,
      feature: '128-d Stroke Curvature',
      status: 'Deep Neural Net',
      color: 'border-purple-200 bg-purple-50/60',
    },
    {
      title: 'Image Forensics',
      tag: 'Spectral Anomaly Map',
      icon: <Flame className="w-5 h-5 text-amber-600" />,
      feature: 'ELA & Clustered Clones',
      status: 'Multi-Spectral',
      color: 'border-amber-200 bg-amber-50/60',
    },
  ];

  const workflow = [
    { step: '01', title: 'Cheque Scan', tag: 'Bilateral & CLAHE' },
    { step: '02', title: 'Crop Slices', tag: 'Payee, Amount, Sign' },
    { step: '03', title: 'AI Triad Check', tag: 'Words &bull; CNN &bull; ELA' },
    { step: '04', title: 'PDF Clearance', tag: 'Audit Trail Hash' },
  ];

  return (
    <div className="space-y-8">
      {/* 1. Ultra-Clean Hero Card (Visual & Action Focus) */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#06182B] via-[#0B2545] to-[#123B6B] text-white p-6 sm:p-10 shadow-2xl border border-slate-700/60">
        <div className="absolute top-0 right-0 w-80 h-80 bg-[#FF9933]/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-1/4 w-80 h-80 bg-[#138808]/15 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left 7 Cols */}
          <div className="lg:col-span-7 space-y-4">
            {/* Live Indicator Chip */}
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full text-xs font-bold bg-[#FF9933]/20 text-amber-300 border border-amber-400/30">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>RBI CTS-2010 National Clearing Grid</span>
            </div>

            {/* Bold Short Title */}
            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight leading-tight">
              Autonomous Cheque <span className="text-[#FF9933]">Forgery Audit</span> & Clearing
            </h1>

            {/* Quick Feature Pills (Replaces long text) */}
            <div className="flex flex-wrap gap-2 pt-1">
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-bold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5 text-amber-400" /> Multi-Spectral ELA
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-bold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Legal Words Reconciled
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-bold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <Lock className="w-3.5 h-3.5 text-sky-400" /> Siamese Signature Net
              </span>
            </div>

            {/* Big Action Buttons */}
            <div className="pt-3 flex flex-wrap gap-3 items-center">
              <button
                onClick={onLaunchTerminal}
                className="px-6 py-3.5 rounded-xl font-black text-sm bg-gradient-to-r from-[#FF9933] to-amber-500 text-slate-950 hover:brightness-110 transition-all shadow-lg flex items-center gap-2 transform hover:-translate-y-0.5"
              >
                <ScanLine className="w-4 h-4" />
                <span>Open Audit Terminal</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <button
                onClick={onNavigateToLedger}
                className="px-5 py-3.5 rounded-xl font-bold text-sm bg-white/10 hover:bg-white/20 text-white border border-white/20 transition flex items-center gap-2"
              >
                <FileText className="w-4 h-4" />
                <span>Audit Ledger</span>
              </button>
            </div>
          </div>

          {/* Right 5 Cols: Visual Cheque Hologram Card */}
          <div className="lg:col-span-5 flex justify-center">
            <div className="relative w-full max-w-xs rounded-2xl bg-white/10 backdrop-blur-md p-4 border border-white/20 shadow-2xl space-y-3">
              <div className="flex items-center justify-between border-b border-white/10 pb-2">
                <span className="text-[11px] font-black uppercase tracking-wider text-slate-200">
                  Live Scanner
                </span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-400/30">
                  CLEARED: 18.5/100
                </span>
              </div>

              {/* Graphic Cheque leaf */}
              <div className="relative rounded-lg bg-amber-50 p-2.5 text-slate-900 border border-amber-200 space-y-1.5 text-[10px] font-mono shadow">
                <div className="flex justify-between items-center text-slate-500 font-sans font-bold text-[9px]">
                  <span>STATE BANK OF INDIA</span>
                  <span>CTS-2010 ✓</span>
                </div>
                <div className="flex justify-between pt-1 border-t border-slate-300">
                  <span className="text-slate-500 font-sans">PAY:</span>
                  <span className="font-bold">Rahul Sharma</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-slate-500 font-sans">₹:</span>
                  <span className="font-black bg-white px-1.5 py-0.5 rounded border border-slate-300 text-[11px]">
                    ₹ 50,000/-
                  </span>
                </div>
              </div>

              {/* Quick Gauges */}
              <div className="grid grid-cols-2 gap-2 text-center">
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[9px] text-slate-400 uppercase font-bold">Siamese Match</div>
                  <div className="text-sm font-black text-sky-300 font-mono">92.4%</div>
                </div>
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[9px] text-slate-400 uppercase font-bold">ELA Spectrum</div>
                  <div className="text-sm font-black text-emerald-400 font-mono">Clean</div>
                </div>
              </div>

              <button
                onClick={onLaunchTerminal}
                className="w-full py-2 rounded-lg bg-[#FF9933] text-slate-950 font-bold text-xs flex items-center justify-center gap-1 shadow-sm"
              >
                <span>Launch Live Scanner</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Key Metrics Bar (Big Numbers, Minimal Text) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, i) => (
          <div
            key={i}
            className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex items-center justify-between"
          >
            <div>
              <div className="text-2xl sm:text-3xl font-black font-mono text-[#0A2540]">{kpi.value}</div>
              <div className="text-xs font-bold text-slate-700 mt-0.5">{kpi.label}</div>
            </div>
            <span className="text-[10px] font-bold uppercase tracking-wider px-2 py-1 rounded bg-slate-100 text-slate-600 border border-slate-200">
              {kpi.tag}
            </span>
          </div>
        ))}
      </div>

      {/* 3. Four Core Capabilities (Visual Chips, Zero Paragraphs) */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-5 bg-[#FF9933] rounded" />
            <h2 className="text-base font-black text-[#0A2540] uppercase tracking-wide">
              Core Forensic Verification Pillars
            </h2>
          </div>
          {onNavigateToArchitecture && (
            <button
              onClick={onNavigateToArchitecture}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
            >
              <span>Architecture Specs</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {pillars.map((p, idx) => (
            <div
              key={idx}
              className={`p-4 rounded-2xl border ${p.color} flex flex-col justify-between space-y-3 transition-transform hover:-translate-y-0.5`}
            >
              <div className="flex items-center justify-between">
                <span className="p-2 rounded-xl bg-white shadow-xs border border-slate-200">
                  {p.icon}
                </span>
                <span className="text-[9px] font-black uppercase px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700">
                  {p.status}
                </span>
              </div>
              <div>
                <h3 className="font-extrabold text-sm text-[#0A2540]">{p.title}</h3>
                <div className="text-[11px] font-bold text-slate-500 mt-0.5">{p.tag}</div>
                <div className="mt-2 text-xs font-mono font-bold text-slate-800 bg-white/80 p-2 rounded border border-slate-200/80">
                  {p.feature}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 4. Visual 4-Step Process Flow (Graphical, No Heavy Prose) */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-5 bg-[#138808] rounded" />
          <h2 className="text-base font-black text-[#0A2540] uppercase tracking-wide">
            Automated Audit Workflow
          </h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {workflow.map((w, i) => (
            <div
              key={i}
              className="p-4 rounded-2xl bg-slate-50 border border-slate-200 flex items-center space-x-3"
            >
              <span className="text-2xl font-black font-mono text-[#0A2540]/30">{w.step}</span>
              <div>
                <div className="text-xs font-extrabold text-[#0A2540]">{w.title}</div>
                <div className="text-[11px] font-semibold text-slate-500">{w.tag}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* 5. Security Holograms (Watermark & Pantograph Badges) */}
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-5 bg-[#D4AF37] rounded" />
            <h2 className="text-base font-black text-[#0A2540] uppercase tracking-wide">
              CTS-2010 Benchmark Security Specs
            </h2>
          </div>
          {onNavigateToStandards && (
            <button
              onClick={onNavigateToStandards}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
            >
              <span>Regulatory Guidelines</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
        <SecurityHolograms />
      </div>

      {/* 6. Partner Banks Grid (Logos & Badges) */}
      <div className="bg-white rounded-3xl border border-slate-200 p-5 shadow-sm flex flex-wrap items-center justify-between gap-3">
        <div className="text-xs font-black uppercase text-[#0A2540] tracking-wider">
          Clearing Grid Members:
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {banks.map((b) => (
            <span
              key={b.code}
              className="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 border border-slate-200 text-xs font-bold text-slate-800 transition cursor-default flex items-center gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-[#0A2540]" />
              {b.name}
            </span>
          ))}
        </div>
      </div>
    </div>
  );
};
