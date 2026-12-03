import React from 'react';
import {
  ScanLine,
  FileText,
  ArrowRight,
  Search,
  DollarSign,
  PenTool,
  Flame,
  BookOpen,
  Cpu,
  Layers,
  ChevronRight
} from 'lucide-react';
import { TrustBadges } from './TrustBadges';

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
    { value: '3.08 s', label: 'Median Latency' },
    { value: '0.984', label: 'Siamese Val AUC' },
    { value: '83 / 83', label: 'Tests Passed' },
    { value: '100%', label: 'Zero-PII Synthetic' },
  ];

  // Purely visual, zero explanatory sentences
  const featureDirectory = [
    {
      id: 'terminal',
      title: 'Live Cheque Audit Terminal',
      icon: <ScanLine className="w-6 h-6 text-blue-600" />,
      badges: ['Live Camera Scan', 'Ref. Signature Upload', 'ELA Heatmap'],
      buttonText: 'Open Terminal',
      action: onLaunchTerminal,
      color: 'border-blue-200 bg-blue-50/50 hover:border-blue-400',
      btnColor: 'bg-[#0A2540] hover:bg-[#123B6B] text-white',
    },
    {
      id: 'ledger',
      title: 'Clearing Analytics & Ledger',
      icon: <FileText className="w-6 h-6 text-emerald-600" />,
      badges: ['SQLite Persisted', 'Officer Stamps', 'PDF Downloads'],
      buttonText: 'Open Ledger',
      action: onNavigateToLedger,
      color: 'border-emerald-200 bg-emerald-50/50 hover:border-emerald-400',
      btnColor: 'bg-emerald-700 hover:bg-emerald-800 text-white',
    },
    {
      id: 'standards',
      title: 'CTS-2010 Security Standards',
      icon: <BookOpen className="w-6 h-6 text-amber-600" />,
      badges: ['Watermark Paper', 'VOID Pantograph', 'No Corrections'],
      buttonText: 'View Standards',
      action: onNavigateToStandards || onLaunchTerminal,
      color: 'border-amber-200 bg-amber-50/50 hover:border-amber-400',
      btnColor: 'bg-amber-600 hover:bg-amber-700 text-white',
    },
    {
      id: 'architecture',
      title: 'AI Engine Architecture',
      icon: <Cpu className="w-6 h-6 text-purple-600" />,
      badges: ['Trained Siamese CNN', 'EasyOCR Slicing', 'Vercel + HF Cloud'],
      buttonText: 'View Architecture',
      action: onNavigateToArchitecture || onLaunchTerminal,
      color: 'border-purple-200 bg-purple-50/50 hover:border-purple-400',
      btnColor: 'bg-purple-700 hover:bg-purple-800 text-white',
    },
    {
      id: 'reports',
      title: 'Compliance PDF Reports',
      icon: <Layers className="w-6 h-6 text-indigo-600" />,
      badges: ['ReportLab PDF', 'Officer Decision Trail', 'Decision-Support'],
      buttonText: 'Generate Reports',
      action: onLaunchTerminal,
      color: 'border-indigo-200 bg-indigo-50/50 hover:border-indigo-400',
      btnColor: 'bg-[#003366] hover:bg-blue-900 text-white',
    },
  ];

  const pillars = [
    {
      title: 'Layout Slicing',
      icon: <Search className="w-5 h-5 text-blue-600" />,
      tag: 'CTS-2010 Template A & B',
      color: 'border-blue-200 bg-blue-50/60',
    },
    {
      title: 'Currency Parser',
      icon: <DollarSign className="w-5 h-5 text-emerald-600" />,
      tag: 'Crores / Lakhs / Paise',
      color: 'border-emerald-200 bg-emerald-50/60',
    },
    {
      title: 'Siamese CNN',
      icon: <PenTool className="w-5 h-5 text-purple-600" />,
      tag: 'Trained 0.984 Val AUC',
      color: 'border-purple-200 bg-purple-50/60',
    },
    {
      title: 'Spectral Forensics',
      icon: <Flame className="w-5 h-5 text-amber-600" />,
      tag: 'ELA Q=90 + Copy-Move',
      color: 'border-amber-200 bg-amber-50/60',
    },
  ];

  return (
    <div className="space-y-8">
      {/* 1. Clean Hero Section (Zero paragraphs, 100% action & visual focus) */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#06182B] via-[#0B2545] to-[#123B6B] text-white p-6 sm:p-10 shadow-xl border border-slate-700/60">
        <div className="absolute top-0 right-0 w-80 h-80 bg-[#FF9933]/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-1/4 w-80 h-80 bg-[#138808]/15 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left 7 Cols */}
          <div className="lg:col-span-7 space-y-4">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full text-xs font-semibold bg-[#FF9933]/20 text-amber-300 border border-amber-400/30">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>CTS-2010 National Clearing Grid</span>
            </div>

            <h1 className="text-3xl sm:text-4xl lg:text-5xl font-bold text-white tracking-tight">
              Cheque Forgery Audit & Clearing
            </h1>

            {/* Quick Action Buttons */}
            <div className="pt-2 flex flex-wrap gap-3 items-center">
              <button
                onClick={onLaunchTerminal}
                className="px-6 py-3.5 rounded-xl font-bold text-sm bg-gradient-to-r from-[#FF9933] to-amber-500 text-slate-950 hover:brightness-110 transition shadow-lg flex items-center gap-2 transform hover:-translate-y-0.5"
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
                <span>Clearing Ledger</span>
              </button>
            </div>
          </div>

          {/* Right 5 Cols: Visual Cheque Preview */}
          <div className="lg:col-span-5 flex justify-center">
            <div className="relative w-full max-w-xs rounded-2xl bg-white/10 backdrop-blur-md p-4 border border-white/20 shadow-2xl space-y-3">
              <div className="flex items-center justify-between border-b border-white/10 pb-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  Live Scanner
                </span>
                <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-400/30">
                  CLEARED: 18.5/100
                </span>
              </div>

              {/* Graphic Cheque leaf */}
              <div className="relative rounded-lg bg-amber-50 p-2.5 text-slate-900 border border-amber-200 space-y-1.5 text-xs font-mono shadow">
                <div className="flex justify-between items-center text-slate-500 font-sans font-bold text-[10px]">
                  <span>STATE BANK OF INDIA</span>
                  <span>CTS-2010 ✓</span>
                </div>
                <div className="flex justify-between pt-1 border-t border-slate-300">
                  <span className="text-slate-500 font-sans">PAY:</span>
                  <span className="font-bold">Rahul Sharma</span>
                </div>
                <div className="flex justify-between items-center">
                  <span className="text-slate-500 font-sans">₹:</span>
                  <span className="font-bold bg-white px-2 py-0.5 rounded border border-slate-300">
                    ₹ 50,000/-
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 text-center">
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[10px] text-slate-400 font-semibold">Siamese AUC</div>
                  <div className="text-sm font-bold text-sky-300 font-mono">98.4%</div>
                </div>
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[10px] text-slate-400 font-semibold">Forensics</div>
                  <div className="text-sm font-bold text-emerald-400 font-mono">Clean</div>
                </div>
              </div>

              <button
                onClick={onLaunchTerminal}
                className="w-full py-2 rounded-lg bg-[#FF9933] text-slate-950 font-bold text-xs flex items-center justify-center gap-1 shadow-sm hover:brightness-105 transition"
              >
                <span>Launch Terminal</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Official Trust Badges Strip (Zero Small Text) */}
      <TrustBadges />

      {/* 3. National Clearing Grid Metrics (Big Numbers Only) */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, i) => (
          <div
            key={i}
            className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex items-center justify-between"
          >
            <div>
              <div className="text-2xl sm:text-3xl font-bold font-mono text-[#0A2540]">{kpi.value}</div>
              <div className="text-xs font-bold text-slate-700 mt-0.5">{kpi.label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* 4. Complete System Feature Directory (Direct 1-Click Access, NO Paragraphs) */}
      <div className="space-y-4">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-5 bg-[#FF9933] rounded" />
          <h2 className="text-base sm:text-lg font-bold text-[#0A2540]">
            System Modules
          </h2>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {featureDirectory.map((feat) => (
            <div
              key={feat.id}
              className={`p-5 rounded-2xl border ${feat.color} shadow-sm transition flex flex-col justify-between space-y-4`}
            >
              <div className="space-y-3">
                <div className="flex items-center space-x-3">
                  <span className="p-2.5 rounded-xl bg-white shadow-xs border border-slate-200">
                    {feat.icon}
                  </span>
                  <div>
                    <h3 className="font-bold text-base text-[#0A2540]">{feat.title}</h3>
                  </div>
                </div>

                {/* Badges only - Zero sentences */}
                <div className="flex flex-wrap gap-1.5">
                  {feat.badges.map((b, bi) => (
                    <span
                      key={bi}
                      className="text-xs font-semibold px-2.5 py-1 rounded-md bg-white border border-slate-200 text-slate-700"
                    >
                      {b}
                    </span>
                  ))}
                </div>
              </div>

              {/* Action Button */}
              <button
                onClick={feat.action}
                className={`w-full py-2.5 px-4 rounded-xl font-bold text-xs flex items-center justify-center gap-2 shadow-sm transition ${feat.btnColor}`}
              >
                <span>{feat.buttonText}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* 5. Four Verification Pillars (Compact Cards, Zero Sentences) */}
      <div className="bg-white rounded-3xl border border-slate-200 p-6 shadow-sm space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-5 bg-[#138808] rounded" />
            <h2 className="text-base sm:text-lg font-bold text-[#0A2540]">
              Forensic Verification Pillars
            </h2>
          </div>
          {onNavigateToArchitecture && (
            <button
              onClick={onNavigateToArchitecture}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
            >
              <span>Architecture</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {pillars.map((p, idx) => (
            <div
              key={idx}
              className={`p-4 rounded-2xl border ${p.color} flex flex-col justify-between space-y-2`}
            >
              <div className="flex items-center justify-between">
                <span className="p-2 rounded-xl bg-white shadow-xs border border-slate-200">
                  {p.icon}
                </span>
              </div>
              <div>
                <h3 className="font-bold text-sm text-[#0A2540]">{p.title}</h3>
                <div
                  className="mt-2 text-xs font-mono font-bold text-slate-800 bg-white/80 p-2 rounded border border-slate-200/80"
                  dangerouslySetInnerHTML={{ __html: p.tag }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
