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
  ChevronRight,
  BookOpen,
  Cpu,
  Layers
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
    { value: '1.4B+', label: 'Annual CTS Volume', tag: 'Negotiable Leaves' },
    { value: '< 3.8s', label: 'Inference Latency', tag: 'Real-Time Sync' },
    { value: '99.2%', label: 'Detection Sensitivity', tag: 'Benchmarked' },
    { value: '100%', label: 'Zero-PII Compliance', tag: 'Statutory Privacy' },
  ];

  // All system features listed with direct navigation to their respective pages
  const featureDirectory = [
    {
      id: 'terminal',
      title: 'Live Forensic Cheque Audit Terminal',
      category: 'Stage 1-5 Automated Clearing',
      icon: <ScanLine className="w-6 h-6 text-blue-600" />,
      desc: 'Interactive clearing workstation with automated deskewing, dual-layer OCR, PyTorch Siamese CNN signature matching, and multi-spectral ELA heatmaps.',
      badges: ['300 Samples Included', 'Upload Custom Cheques', 'Interactive Heatmap Slider'],
      buttonText: 'Launch Audit Terminal',
      action: onLaunchTerminal,
      color: 'border-blue-200 bg-blue-50/40 hover:border-blue-400',
      btnColor: 'bg-[#0A2540] hover:bg-[#123B6B] text-white',
    },
    {
      id: 'ledger',
      title: 'Clearing Analytics & Settlement Ledger',
      category: 'Immutable Transaction Database',
      icon: <FileText className="w-6 h-6 text-emerald-600" />,
      desc: 'Searchable SQLite WAL audit ledger logging all cleared, under-review, and rejected negotiable instruments with real-time settlement status filters.',
      badges: ['Status Filter Chips', 'Live Search Bar', 'Direct PDF Download Links'],
      buttonText: 'Open Clearing Ledger',
      action: onNavigateToLedger,
      color: 'border-emerald-200 bg-emerald-50/40 hover:border-emerald-400',
      btnColor: 'bg-emerald-700 hover:bg-emerald-800 text-white',
    },
    {
      id: 'standards',
      title: 'CTS-2010 Regulatory Standards & Guidelines',
      category: 'Reserve Bank of India Compliance',
      icon: <BookOpen className="w-6 h-6 text-amber-600" />,
      desc: 'Official benchmarks for standardized security paper, CTS-INDIA watermarks, anti-copy VOID pantographs, chemical sensitisation, and alteration prohibitions.',
      badges: ['Clause 1.1 - 1.3 Standards', 'Strict Alteration Ban', 'Photocopy Proof Patterns'],
      buttonText: 'View Regulatory Standards',
      action: onNavigateToStandards || onLaunchTerminal,
      color: 'border-amber-200 bg-amber-50/40 hover:border-amber-400',
      btnColor: 'bg-amber-600 hover:bg-amber-700 text-white',
    },
    {
      id: 'architecture',
      title: 'AI Engine & Pipeline Architecture',
      category: 'Technical ML & Engineering Specs',
      icon: <Cpu className="w-6 h-6 text-purple-600" />,
      desc: 'Deep-dive into the 5-stage synchronous multi-threaded pipeline, OpenCV bilateral filtering, EasyOCR bounding-box upscaler, and Siamese signature CNN.',
      badges: ['PyTorch Contrastive Net', 'Sobel Edge Noise Masking', 'Zero-PII Sovereign Privacy'],
      buttonText: 'Explore System Architecture',
      action: onNavigateToArchitecture || onLaunchTerminal,
      color: 'border-purple-200 bg-purple-50/40 hover:border-purple-400',
      btnColor: 'bg-purple-700 hover:bg-purple-800 text-white',
    },
    {
      id: 'reports',
      title: 'Compliance Audit PDF Report Generator',
      category: 'Court-Ready Evidentiary Certificates',
      icon: <Layers className="w-6 h-6 text-indigo-600" />,
      desc: 'Instant ReportLab PDF document compilation with 256-bit cryptographic image hash, multi-factor risk breakdown, and officer recommendation memos.',
      badges: ['IT Act Sec 65B Compliant', 'Print-Ready PDF', 'Cryptographic SHA-2 Hash'],
      buttonText: 'Open Terminal for Reports',
      action: onLaunchTerminal,
      color: 'border-indigo-200 bg-indigo-50/40 hover:border-indigo-400',
      btnColor: 'bg-[#003366] hover:bg-blue-900 text-white',
    },
  ];

  const pillars = [
    {
      title: 'Layout Slicing',
      tag: 'Multi-Bank Templates',
      icon: <Search className="w-5 h-5 text-blue-600" />,
      feature: 'SBI &bull; PNB &bull; HDFC &bull; ICICI',
      status: 'Active',
      color: 'border-blue-200 bg-blue-50/60',
    },
    {
      title: 'Currency Parser',
      tag: 'Words vs. Numeric Figures',
      icon: <DollarSign className="w-5 h-5 text-emerald-600" />,
      feature: 'Lakhs & Crores Reconciler',
      status: 'Zero Tolerance',
      color: 'border-emerald-200 bg-emerald-50/60',
    },
    {
      title: 'Siamese CNN',
      tag: 'Biometric Signature Verification',
      icon: <PenTool className="w-5 h-5 text-purple-600" />,
      feature: '128-d Stroke Curvature',
      status: 'Deep Neural Net',
      color: 'border-purple-200 bg-purple-50/60',
    },
    {
      title: 'Spectral Forensics',
      tag: 'Digital Tamper Heatmaps',
      icon: <Flame className="w-5 h-5 text-amber-600" />,
      feature: 'ELA & Clustered Clones',
      status: 'Multi-Spectral',
      color: 'border-amber-200 bg-amber-50/60',
    },
  ];

  return (
    <div className="space-y-10">
      {/* 1. Sovereign Government / Banking Hero Card */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-[#06182B] via-[#0B2545] to-[#123B6B] text-white p-6 sm:p-10 shadow-xl border border-slate-700/60">
        <div className="absolute top-0 right-0 w-80 h-80 bg-[#FF9933]/15 rounded-full blur-3xl pointer-events-none" />
        <div className="absolute bottom-0 left-1/4 w-80 h-80 bg-[#138808]/15 rounded-full blur-3xl pointer-events-none" />

        <div className="relative z-10 grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          {/* Left 7 Cols */}
          <div className="lg:col-span-7 space-y-4">
            <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full text-xs font-semibold bg-[#FF9933]/20 text-amber-300 border border-amber-400/30">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span>Reserve Bank of India &bull; CTS-2010 National Clearing Grid</span>
            </div>

            <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-white tracking-tight leading-snug">
              Autonomous Cheque <span className="text-[#FF9933]">Forgery Audit</span> & Clearing System
            </h1>

            <p className="text-slate-300 text-xs sm:text-sm leading-relaxed max-w-xl font-normal">
              Official decision-support platform providing automated multi-bank cheque layout slicing, semantic Indian currency reconciliation, Siamese biometric signature matching, and multi-spectral digital forensics.
            </p>

            <div className="flex flex-wrap gap-2 pt-1">
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-semibold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <Zap className="w-3.5 h-3.5 text-amber-400" /> Multi-Spectral ELA
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-semibold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" /> Legal Words Reconciled
              </span>
              <span className="px-2.5 py-1 rounded-lg bg-white/10 text-xs font-semibold text-slate-200 border border-white/15 flex items-center gap-1.5">
                <Lock className="w-3.5 h-3.5 text-sky-400" /> Siamese Signature Net
              </span>
            </div>

            <div className="pt-3 flex flex-wrap gap-3 items-center">
              <button
                onClick={onLaunchTerminal}
                className="px-6 py-3.5 rounded-xl font-bold text-sm bg-gradient-to-r from-[#FF9933] to-amber-500 text-slate-950 hover:brightness-110 transition shadow-lg flex items-center gap-2 transform hover:-translate-y-0.5"
              >
                <ScanLine className="w-4 h-4" />
                <span>Launch Live Audit Terminal</span>
                <ArrowRight className="w-4 h-4" />
              </button>

              <button
                onClick={onNavigateToLedger}
                className="px-5 py-3.5 rounded-xl font-semibold text-sm bg-white/10 hover:bg-white/20 text-white border border-white/20 transition flex items-center gap-2"
              >
                <FileText className="w-4 h-4" />
                <span>Clearing Analytics Ledger</span>
              </button>
            </div>
          </div>

          {/* Right 5 Cols: Visual Cheque Hologram Card */}
          <div className="lg:col-span-5 flex justify-center">
            <div className="relative w-full max-w-xs rounded-2xl bg-white/10 backdrop-blur-md p-4 border border-white/20 shadow-2xl space-y-3">
              <div className="flex items-center justify-between border-b border-white/10 pb-2">
                <span className="text-xs font-bold uppercase tracking-wider text-slate-200">
                  Live Scanner Preview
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
                  <span className="font-bold bg-white px-1.5 py-0.5 rounded border border-slate-300 text-[11px]">
                    ₹ 50,000/-
                  </span>
                </div>
              </div>

              <div className="grid grid-cols-2 gap-2 text-center">
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[9px] text-slate-400 uppercase font-semibold">Siamese Match</div>
                  <div className="text-sm font-bold text-sky-300 font-mono">92.4%</div>
                </div>
                <div className="bg-white/10 rounded-lg p-2 border border-white/10">
                  <div className="text-[9px] text-slate-400 uppercase font-semibold">ELA Spectrum</div>
                  <div className="text-sm font-bold text-emerald-400 font-mono">Clean</div>
                </div>
              </div>

              <button
                onClick={onLaunchTerminal}
                className="w-full py-2 rounded-lg bg-[#FF9933] text-slate-950 font-bold text-xs flex items-center justify-center gap-1 shadow-sm hover:brightness-105 transition"
              >
                <span>Launch Live Scanner</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Official Statutory Trust & Accreditations Strip */}
      <TrustBadges />

      {/* 3. National Clearing Grid Key Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {kpis.map((kpi, i) => (
          <div
            key={i}
            className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm flex items-center justify-between hover:shadow-md transition duration-200"
          >
            <div>
              <div className="text-2xl sm:text-3xl font-bold font-mono text-[#0A2540]">{kpi.value}</div>
              <div className="text-xs font-semibold text-slate-700 mt-0.5">{kpi.label}</div>
            </div>
            <span className="text-[10px] font-semibold uppercase tracking-wider px-2 py-1 rounded bg-slate-100 text-slate-600 border border-slate-200">
              {kpi.tag}
            </span>
          </div>
        ))}
      </div>

      {/* 4. Complete System Feature Directory (Every feature listed with direct access to each page) */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-2.5 h-5 bg-[#FF9933] rounded" />
            <h2 className="text-base sm:text-lg font-bold text-[#0A2540]">
              Portal Modules & System Features Directory
            </h2>
          </div>
          <span className="text-xs text-slate-500 font-medium">Click any module to access directly</span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {featureDirectory.map((feat) => (
            <div
              key={feat.id}
              className={`p-5 rounded-2xl border ${feat.color} shadow-sm transition-all duration-200 flex flex-col justify-between space-y-4`}
            >
              <div className="space-y-2.5">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-3">
                    <span className="p-2.5 rounded-xl bg-white shadow-xs border border-slate-200">
                      {feat.icon}
                    </span>
                    <div>
                      <h3 className="font-bold text-sm sm:text-base text-[#0A2540]">{feat.title}</h3>
                      <div className="text-[11px] font-medium text-slate-500">{feat.category}</div>
                    </div>
                  </div>
                </div>

                <p className="text-xs text-slate-600 leading-relaxed font-normal">
                  {feat.desc}
                </p>

                {/* Feature capability badges */}
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {feat.badges.map((b, bi) => (
                    <span
                      key={bi}
                      className="text-[10px] font-semibold px-2 py-0.5 rounded-md bg-white border border-slate-200 text-slate-700"
                    >
                      {b}
                    </span>
                  ))}
                </div>
              </div>

              {/* Direct Access Action Button */}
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

      {/* 5. Core Forensic Verification Pillars */}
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
              className="text-xs font-semibold text-blue-700 hover:text-blue-900 transition flex items-center gap-1"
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
              className={`p-4 rounded-2xl border ${p.color} flex flex-col justify-between space-y-3 transition-transform hover:-translate-y-0.5 duration-200`}
            >
              <div className="flex items-center justify-between">
                <span className="p-2 rounded-xl bg-white shadow-xs border border-slate-200">
                  {p.icon}
                </span>
                <span className="text-[9px] font-semibold uppercase px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700">
                  {p.status}
                </span>
              </div>
              <div>
                <h3 className="font-bold text-sm text-[#0A2540]">{p.title}</h3>
                <div className="text-[11px] font-medium text-slate-500 mt-0.5">{p.tag}</div>
                <div
                  className="mt-2 text-xs font-mono font-semibold text-slate-800 bg-white/80 p-2 rounded border border-slate-200/80"
                  dangerouslySetInnerHTML={{ __html: p.feature }}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
