import React, { useState } from 'react';
import {
  ScanLine,
  Database,
  ArrowRight,
  Clock,
  Fingerprint,
  CheckCircle2,
  IndianRupee,
  Search,
  Landmark,
  ChevronsLeftRight,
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
  onNavigateToArchitecture,
}) => {
  // Interactive Original <-> Forensic Heatmap split slider position (%)
  const [splitPos, setSplitPos] = useState<number>(56);

  const kpis = [
    {
      value: '3.08 s',
      title: 'Median Audit Latency',
      icon: <Clock className="w-7 h-7 text-[#1E4E8C] stroke-[1.9]" />,
      accentBorder: 'border-l-[#3B82F6]',
      tintBg: 'from-[#EFF6FF] via-white to-white',
    },
    {
      value: '0.977',
      title: 'Siamese Signature Val AUC',
      icon: <Fingerprint className="w-7 h-7 text-[#4F46E5] stroke-[1.9]" />,
      accentBorder: 'border-l-[#6366F1]',
      tintBg: 'from-[#EEF2FF] via-white to-white',
    },
    {
      value: '93 / 93',
      title: 'Automated Tests Passed',
      icon: <CheckCircle2 className="w-7 h-7 text-[#16A34A] stroke-[1.9]" />,
      accentBorder: 'border-l-[#22C55E]',
      tintBg: 'from-[#F0FDF4] via-white to-white',
    },
    {
      value: '100%',
      title: 'Zero-PII Synthetic Compliance',
      icon: <Database className="w-7 h-7 text-[#D97706] stroke-[1.9]" />,
      accentBorder: 'border-l-[#F59E0B]',
      tintBg: 'from-[#FFFBEB] via-white to-white',
    },
  ];

  const visualModules = [
    {
      title: 'Layout Detection',
      image: '/images/card-layout.jpg',
      icon: <ScanLine className="w-4 h-4 text-white/95" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Currency & Payee Check',
      image: '/images/card-currency.jpg',
      icon: <IndianRupee className="w-4 h-4 text-white/95" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Signature Similarity',
      image: '/images/card-signature.jpg',
      icon: <Fingerprint className="w-4 h-4 text-white/95" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Spectral Analysis',
      image: '/images/card-spectral.jpg',
      icon: <Search className="w-4 h-4 text-white/95" />,
      action: onNavigateToArchitecture || onLaunchTerminal,
    },
  ];

  return (
    <div className="space-y-4 pb-2">
      {/* 1. Full-Bleed Institutional Hero Banner (Exact Reference Proportions) */}
      <section className="relative overflow-hidden border-b border-[#CFDCEB] bg-[#EAF1F9]">
        {/* Crisp RBI Headquarters + CTS Scanner Desk Background */}
        <img
          src="/images/hero-rbi-bg.jpg"
          alt="Reserve Bank of India Headquarters and CTS Cheque Scanner"
          className="absolute inset-0 w-full h-full object-cover object-center select-none pointer-events-none"
        />
        {/* Gentle contrast veil ONLY on mobile / narrow screens so desktop keeps building & scanner 100% crisp */}
        <div
          className="absolute inset-0 pointer-events-none lg:hidden"
          style={{
            background:
              'linear-gradient(180deg, rgba(246,250,255,0.78) 0%, rgba(240,246,252,0.88) 100%)',
          }}
        />

        <div className="relative z-10 max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-6 lg:py-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 items-center">
            {/* Left-Center (25%-45% luminous white zone, clear of RBI Building & Scanner) */}
            <div className="lg:col-span-3 lg:col-start-4 space-y-4">
              <div className="space-y-2.5">
                <h2 className="text-4xl sm:text-[42px] xl:text-[46px] font-extrabold text-[#0B1F3A] leading-[1.06] tracking-tight">
                  Cheque
                  <br />
                  Forensic Audit
                </h2>
                {/* Smooth Blended Indian Tricolor Accent Bar */}
                <div
                  className="h-1.5 w-24 rounded-full"
                  style={{
                    background:
                      'linear-gradient(90deg, #FF9933 0%, #FF9933 38%, #FFFFFF 46%, #FFFFFF 54%, #138808 62%, #138808 100%)',
                  }}
                />
              </div>

              <div className="flex flex-col gap-2.5 max-w-[248px]">
                <button
                  onClick={onLaunchTerminal}
                  className="w-full px-4 py-3 rounded-xl bg-gradient-to-r from-[#0B1F3A] to-[#132E52] hover:from-[#122C50] hover:to-[#1B3E6B] text-white font-bold text-sm shadow-lg shadow-[#0B1F3A]/25 transition-all duration-150 flex items-center justify-between group"
                >
                  <span className="flex items-center gap-2.5">
                    <ScanLine className="w-4 h-4 text-sky-200" />
                    <span>Open Audit Terminal</span>
                  </span>
                  <ArrowRight className="w-4 h-4 text-sky-200 group-hover:translate-x-0.5 transition-transform" />
                </button>

                <button
                  onClick={onNavigateToLedger}
                  className="w-full px-4 py-2.5 rounded-xl bg-white/95 hover:bg-white text-[#0B1F3A] font-bold text-sm border border-[#BFCFE0] shadow-sm transition-all duration-150 flex items-center justify-between group"
                >
                  <span className="flex items-center gap-2.5">
                    <Database className="w-4 h-4 text-[#0B1F3A]" />
                    <span>Clearing Ledger</span>
                  </span>
                  <ArrowRight className="w-4 h-4 text-[#0B1F3A] group-hover:translate-x-0.5 transition-transform" />
                </button>
              </div>
            </div>

            {/* Right: Sleek Dark-Bezel Laptop Display with Interactive Original <-> Forensic Heatmap Split */}
            <div className="lg:col-span-5 lg:col-start-8 flex flex-col items-center lg:items-end">
              <div className="w-full max-w-[530px]">
                {/* Dark Glass Laptop Display Bezel */}
                <div className="rounded-t-2xl rounded-b-md bg-gradient-to-b from-[#1A283D] via-[#111C2E] to-[#0D1626] p-3 pb-3.5 shadow-[0_18px_42px_rgba(11,31,58,0.38)] border border-slate-500/50 ring-1 ring-white/10">
                  {/* Top Split Mode Pills */}
                  <div className="relative grid grid-cols-2 items-center mb-2 px-2">
                    <div className="flex justify-center">
                      <span className="px-3.5 py-0.5 rounded-full text-[11px] font-semibold bg-white/15 text-white border border-white/15 shadow-xs">
                        Original
                      </span>
                    </div>
                    <div className="flex justify-center">
                      <span className="px-3.5 py-0.5 rounded-full text-[11px] font-semibold bg-[#2E4A73]/80 text-sky-100 border border-sky-300/30 shadow-xs">
                        Forensic Heatmap
                      </span>
                    </div>
                  </div>

                  {/* Interactive Split Cheque Canvas */}
                  <div className="relative rounded-xl overflow-hidden bg-gradient-to-br from-[#FAFCFF] via-[#F2F7FE] to-[#E5EFFB] border border-white/70 shadow-inner select-none aspect-[16/8.1]">
                    {/* Subtle CTS Cheque Guilloche Pattern */}
                    <div
                      className="absolute inset-0 opacity-25 pointer-events-none"
                      style={{
                        backgroundImage:
                          'repeating-linear-gradient(0deg, transparent, transparent 14px, #93C5FD 15px), repeating-linear-gradient(90deg, transparent, transparent 28px, #BFDBFE 29px)',
                      }}
                    />

                    {/* Base Layer: Crisp Original CTS-2010 Cheque */}
                    <div className="relative z-10 h-full px-4 py-3 sm:px-5 sm:py-3.5 flex flex-col justify-between text-[#0B1F3A]">
                      {/* Bank Header */}
                      <div className="flex items-center justify-between">
                        <div className="flex items-center gap-2">
                          <div className="w-6 h-6 rounded bg-[#0B1F3A] text-white flex items-center justify-center">
                            <Landmark className="w-3.5 h-3.5" />
                          </div>
                          <span className="font-extrabold text-sm tracking-wide text-[#0B1F3A]">BANK</span>
                        </div>
                        <span className="text-[9px] font-mono font-bold text-slate-400 tracking-wider">
                          CTS-2010
                        </span>
                      </div>

                      {/* Payee & Rupees Rows */}
                      <div className="space-y-2 my-auto">
                        <div className="flex items-baseline gap-2.5 border-b border-slate-300/90 pb-0.5">
                          <span className="text-[10px] font-bold text-slate-500">Pay</span>
                          <span className="text-xs sm:text-[13px] font-semibold italic text-slate-800">
                            ABC Traders Pvt. Ltd.
                          </span>
                        </div>

                        <div className="flex items-center justify-between gap-2.5">
                          <div className="flex-1 flex items-baseline gap-2 border-b border-slate-300/90 pb-0.5">
                            <span className="text-[10px] font-bold text-slate-500">Rupees</span>
                            <span className="text-xs sm:text-[13px] font-semibold italic text-slate-800">
                              Twenty Five Thousand Only
                            </span>
                          </div>
                          <div className="px-2.5 py-1 rounded bg-[#FFFDF0] border-[1.5px] border-[#1E3A5F]/40 font-mono font-extrabold text-xs sm:text-[13px] text-[#0B1F3A] shadow-xs whitespace-nowrap">
                            ₹ 25,000.00
                          </div>
                        </div>
                      </div>

                      {/* MICR Band + Signature */}
                      <div className="flex items-end justify-between pt-0.5">
                        <div className="font-mono text-[10px] sm:text-[11px] tracking-[0.14em] text-slate-800 font-bold">
                          &ldquo;123456&rdquo; &nbsp; 282002018: &nbsp; 000123&rdquo; &nbsp; 10
                        </div>
                        <svg viewBox="0 0 110 34" className="w-20 h-7 flex-shrink-0" aria-label="Handwritten Signature">
                          <path
                            d="M10,25 C20,4 28,27 36,15 C42,8 48,25 56,17 C64,10 70,23 80,14 C86,10 92,21 100,15 M12,28 Q54,23 96,26"
                            fill="none"
                            stroke="#1D4ED8"
                            strokeWidth="2.1"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                          />
                        </svg>
                      </div>
                    </div>

                    {/* Right Clipped Layer: Vivid OpenCV Jet Forensic Spectral Heatmap */}
                    <div
                      className="absolute inset-0 z-20 pointer-events-none"
                      style={{ clipPath: `inset(0 0 0 ${splitPos}%)` }}
                    >
                      <div
                        className="w-full h-full mix-blend-multiply opacity-80"
                        style={{
                          background:
                            'radial-gradient(ellipse 30% 26% at 83% 43%, rgba(239,68,68,0.96) 0%, rgba(250,204,21,0.95) 22%, rgba(74,222,128,0.82) 40%, rgba(56,189,248,0.75) 60%, rgba(59,130,246,0.72) 82%, rgba(30,64,175,0.78) 100%)',
                        }}
                      />
                      <div
                        className="absolute inset-0 opacity-65"
                        style={{
                          background:
                            'radial-gradient(ellipse 22% 20% at 84% 48%, rgba(254,240,138,0.92) 0%, rgba(249,115,22,0.8) 38%, rgba(34,211,238,0.35) 75%, transparent 100%)',
                        }}
                      />
                    </div>

                    {/* Vertical Split Seam + Draggable Circular <> Handle */}
                    <div
                      className="absolute top-0 bottom-0 z-30 w-[2px] bg-white shadow-[0_0_10px_rgba(11,31,58,0.7)] pointer-events-none"
                      style={{ left: `${splitPos}%` }}
                    >
                      <div className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-7 h-7 rounded-full bg-white text-[#0B1F3A] shadow-md border border-slate-300 flex items-center justify-center">
                        <ChevronsLeftRight className="w-3.5 h-3.5" />
                      </div>
                    </div>

                    {/* Accessible Full-Area Invisible Range Input for Smooth Dragging */}
                    <input
                      type="range"
                      min={15}
                      max={85}
                      value={splitPos}
                      onChange={(e) => setSplitPos(Number(e.target.value))}
                      aria-label="Compare Original Cheque and Forensic Heatmap"
                      className="absolute inset-0 z-40 w-full h-full opacity-0 cursor-ew-resize"
                    />
                  </div>
                </div>
                {/* Metallic Laptop Base Lip */}
                <div className="mx-2 h-2 rounded-b-xl bg-gradient-to-r from-slate-300 via-slate-100 to-slate-300 border-x border-b border-slate-400/50 shadow-md" />
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Centered Institutional Grid */}
      <div className="max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 space-y-4">
        {/* 2. Four Soft-Tinted Accent-Bordered KPI Pill Cards */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {kpis.map((kpi, idx) => (
            <div
              key={idx}
              title={kpi.title}
              className={`bg-gradient-to-r ${kpi.tintBg} rounded-2xl border border-[#DCE5F0] border-l-[4px] ${kpi.accentBorder} px-5 py-3.5 shadow-[0_4px_16px_rgba(11,31,58,0.05)] hover:shadow-md hover:-translate-y-0.5 transition-all duration-150 flex items-center justify-center gap-4`}
            >
              <span className="flex-shrink-0">{kpi.icon}</span>
              <span className="text-2xl sm:text-[28px] font-extrabold text-[#0B1F3A] tracking-tight tabular-nums">
                {kpi.value}
              </span>
            </div>
          ))}
        </section>

        {/* 3. Four Photorealistic Visual Feature Cards (Exact Reference Frosted Caption Bar) */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {visualModules.map((mod, idx) => (
            <button
              key={idx}
              type="button"
              onClick={mod.action}
              className="group relative rounded-2xl overflow-hidden border border-[#CFDCEB] bg-[#0B1F3A] shadow-[0_6px_20px_rgba(11,31,58,0.09)] hover:shadow-xl hover:-translate-y-1 transition-all duration-200 text-left aspect-[16/9.4] focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
            >
              <img
                src={mod.image}
                alt={mod.title}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
              />
              {/* Sleek Frosted Dark Navy Caption Bar */}
              <div className="absolute inset-x-0 bottom-0 bg-[#172840]/85 backdrop-blur-sm px-4 py-2.5 flex items-center justify-center sm:justify-start gap-2.5 border-t border-white/10">
                <span className="flex-shrink-0 opacity-90">{mod.icon}</span>
                <span className="text-white font-semibold text-sm tracking-tight">
                  {mod.title}
                </span>
              </div>
            </button>
          ))}
        </section>

        {/* 4. Official Trust Badges Horizontal Strip */}
        <section>
          <TrustBadges />
        </section>
      </div>
    </div>
  );
};
