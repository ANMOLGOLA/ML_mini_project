import React, { useState } from 'react';
import {
  ScanLine,
  Database,
  ArrowRight,
  Clock,
  Fingerprint,
  ShieldCheck,
  IndianRupee,
  Layers,
  Check,
  AlertTriangle,
  ChevronsLeftRight,
} from 'lucide-react';
import { TrustBadges } from './TrustBadges';
import { InstallPromptBanner } from './InstallPromptBanner';

interface LandingPageProps {
  onLaunchTerminal: () => void;
  onNavigateToLedger: () => void;
  onNavigateToStandards?: () => void;
  onNavigateToArchitecture?: () => void;
  pwaInstall?: {
    hasNativePrompt: boolean;
    isIos: boolean;
    isInstalled: boolean;
    dismissed: boolean;
    onInstall: () => void;
    onDismiss: () => void;
  };
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onLaunchTerminal,
  onNavigateToLedger,
  onNavigateToArchitecture,
  pwaInstall,
}) => {
  // Interactive Original <-> Forensic Heatmap split slider position (%)
  const [splitPos, setSplitPos] = useState<number>(52);

  const kpis = [
    {
      value: '3.08 s',
      label: 'Audit Latency',
      icon: <Clock className="w-8 h-8 text-[#F97316] stroke-[1.9]" />,
    },
    {
      value: '0.977',
      label: 'Signature AUC',
      icon: <Fingerprint className="w-8 h-8 text-[#16A34A] stroke-[1.9]" />,
    },
    {
      value: '93 / 93',
      label: 'Tests Passed',
      icon: <ShieldCheck className="w-8 h-8 text-[#1D4ED8] stroke-[1.9]" />,
    },
    {
      value: '100%',
      label: 'Zero-PII Compliance',
      icon: <Database className="w-8 h-8 text-[#7C3AED] stroke-[1.9]" />,
    },
  ];

  const pipelineModules = [
    {
      title: 'Layout Slicing',
      image: '/images/card-layout.jpg',
      icon: <ScanLine className="w-4 h-4 text-[#0B1F3A]" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Currency & Payee Parser',
      image: '/images/card-currency.jpg',
      icon: <IndianRupee className="w-4 h-4 text-[#0B1F3A]" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Trained Siamese CNN',
      image: '/images/card-signature.jpg',
      icon: <Fingerprint className="w-4 h-4 text-[#0B1F3A]" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Spectral Forensics',
      image: '/images/card-spectral.jpg',
      icon: <Layers className="w-4 h-4 text-[#0B1F3A]" />,
      action: onNavigateToArchitecture || onLaunchTerminal,
    },
  ];

  return (
    <div className="pb-2">
      {/* 1. Full-Bleed Dark-to-Light Cinematic Hero Banner */}
      <section className="relative overflow-hidden bg-[#0B1F3A] pt-5 pb-8 sm:pt-7 sm:pb-14 lg:pt-9 lg:pb-16">
        {/* Background: RBI Headquarters + Tricolor Flag + Overhead Blue-LED CTS Scanner */}
        <img
          src="/images/hero-rbi-v3.jpg"
          alt="Reserve Bank of India Headquarters and Overhead CTS Cheque Scanner"
          className="absolute inset-0 w-full h-full object-cover object-center select-none pointer-events-none"
        />
        {/* Mobile Contrast Scrim */}
        <div
          className="absolute inset-0 pointer-events-none lg:hidden"
          style={{
            background:
              'linear-gradient(180deg, rgba(7,22,44,0.88) 0%, rgba(11,31,58,0.84) 55%, rgba(11,31,58,0.94) 100%)',
          }}
        />
        {/* Desktop Left Sovereign Navy Gradient */}
        <div
          className="hidden lg:block absolute inset-0 pointer-events-none"
          style={{
            background:
              'linear-gradient(90deg, rgba(7,22,44,0.86) 0%, rgba(11,31,58,0.68) 28%, rgba(11,31,58,0.06) 38%, rgba(11,31,58,0) 65%, rgba(11,31,58,0.12) 100%)',
          }}
        />

        <div className="relative z-10 max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 lg:gap-4 items-center">
            {/* Left: Crisp White Headline + Tricolor Bar + CTAs */}
            <div className="lg:col-span-4 space-y-4">
              <div className="space-y-2.5 sm:space-y-3">
                <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-white/10 border border-white/15 text-[11px] font-bold text-amber-300 tracking-wide lg:hidden">
                  RBI CTS-2010 &bull; AI Forensics
                </span>
                <h2 className="text-[26px] sm:text-4xl xl:text-[42px] font-extrabold text-white leading-[1.12] sm:leading-[1.09] tracking-tight drop-shadow-sm">
                  Cheque Audit &amp;
                  <br />
                  Forensic Verification
                </h2>
                <div
                  className="h-1.5 w-24 rounded-full"
                  style={{
                    background:
                      'linear-gradient(90deg, #FF9933 0%, #FF9933 38%, #FFFFFF 46%, #FFFFFF 54%, #138808 62%, #138808 100%)',
                  }}
                />
              </div>

              <div className="grid grid-cols-1 sm:flex sm:flex-wrap items-center gap-2.5 pt-1">
                <button
                  onClick={onLaunchTerminal}
                  className="w-full sm:w-auto justify-center px-4 py-3 sm:py-2.5 rounded-xl bg-gradient-to-r from-[#F97316] to-[#EA580C] hover:from-[#FB923C] hover:to-[#EA580C] text-white font-bold text-[13px] shadow-lg shadow-orange-600/30 transition-all duration-150 inline-flex items-center gap-2 group whitespace-nowrap active:scale-[0.99]"
                >
                  <ScanLine className="w-4 h-4 text-white" />
                  <span>Open Audit Terminal</span>
                  <ArrowRight className="w-4 h-4 text-white group-hover:translate-x-0.5 transition-transform" />
                </button>

                <button
                  onClick={onNavigateToLedger}
                  className="w-full sm:w-auto justify-center px-4 py-3 sm:py-2.5 rounded-xl bg-white hover:bg-slate-50 text-[#0B1F3A] font-bold text-[13px] border border-white/80 shadow-lg shadow-black/15 transition-all duration-150 inline-flex items-center gap-2 group whitespace-nowrap active:scale-[0.99]"
                >
                  <Database className="w-4 h-4 text-[#0B1F3A]" />
                  <span>Clearing Ledger</span>
                  <ArrowRight className="w-4 h-4 text-[#0B1F3A] group-hover:translate-x-0.5 transition-transform" />
                </button>
              </div>
            </div>

            {/* Right: Sleek Dark-Bezel Widescreen Monitor */}
            <div className="lg:col-span-5 lg:col-start-8 flex flex-col items-center lg:items-end">
              <div className="w-full max-w-[590px]">
                <div className="rounded-2xl bg-gradient-to-b from-[#162235] via-[#0B1422] to-[#08101C] p-2 sm:p-2.5 shadow-[0_24px_60px_rgba(0,0,0,0.52)] border border-slate-500/55 ring-1 ring-white/10">
                  <div className="rounded-xl bg-gradient-to-br from-[#0F2442] via-[#132B4E] to-[#0B1B33] p-2 sm:p-2.5 border border-sky-400/20">
                    <div className="flex items-center justify-between gap-2 px-1 pb-2 text-[9px] sm:text-[10px] font-mono text-sky-200/80">
                      <span className="flex items-center gap-1.5 font-bold text-white min-w-0">
                        <span className="w-2 h-2 rounded-full bg-sky-400 flex-shrink-0" />
                        <span className="truncate">SBI &bull; CTS-2010 LIVE INSPECTOR</span>
                      </span>
                      <span className="text-sky-300/90 whitespace-nowrap flex-shrink-0">Drag &harr; ELA</span>
                    </div>

                    {/* Responsive Monitor Content: stacked cleanly on mobile, 8+4 split on sm+ */}
                    <div className="grid grid-cols-1 sm:grid-cols-12 gap-2 items-stretch">
                      <div className="sm:col-span-8 relative rounded-lg overflow-hidden bg-gradient-to-br from-[#F9FCFF] via-[#EEF5FE] to-[#E2EEFC] border border-sky-200/80 shadow-inner select-none min-h-[158px] sm:min-h-[186px]">
                        {/* Subtle Guilloche Security Lines */}
                        <div
                          className="absolute inset-0 opacity-25 pointer-events-none"
                          style={{
                            backgroundImage:
                              'repeating-linear-gradient(0deg, transparent, transparent 13px, #93C5FD 14px), repeating-linear-gradient(90deg, transparent, transparent 26px, #BFDBFE 27px)',
                          }}
                        />

                        {/* Base Layer: Original SBI CTS-2010 Cheque */}
                        <div className="relative z-10 h-full px-3 py-2.5 sm:px-3.5 sm:py-3 flex flex-col justify-between text-[#0B1F3A]">
                          {/* SBI Header */}
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-1.5">
                              {/* Crisp SBI Keyhole Circle Logo */}
                              <svg viewBox="0 0 24 24" className="w-5 h-5 flex-shrink-0" aria-label="SBI Logo">
                                <circle cx="12" cy="12" r="10.5" fill="#1D4ED8" />
                                <circle cx="12" cy="10.5" r="2.6" fill="#FFFFFF" />
                                <rect x="10.8" y="12" width="2.4" height="9" fill="#FFFFFF" />
                              </svg>
                              <span className="font-extrabold text-sm tracking-wide text-[#0B1F3A]">SBI</span>
                            </div>
                            <span className="text-[8px] font-mono font-bold text-slate-500 uppercase">
                              CTS-2010
                            </span>
                          </div>

                          {/* Payee & Amount Row */}
                          <div className="space-y-2 my-auto">
                            <div className="flex items-baseline gap-1.5 border-b border-slate-300 pb-0.5">
                              <span className="text-[9px] font-bold text-slate-500">Pay</span>
                              <span className="text-[11px] sm:text-xs font-semibold text-slate-900 truncate">
                                ABC Traders Pvt. Ltd.
                              </span>
                            </div>

                            <div className="flex items-center justify-end gap-2">
                              <div className="px-2 py-0.5 rounded bg-[#FFFDF2] border border-[#1E3A5F]/40 font-mono font-extrabold text-xs text-[#0B1F3A] shadow-xs whitespace-nowrap">
                                ₹ 25,000.00
                              </div>
                            </div>
                          </div>

                          {/* Bottom: MICR + Signature */}
                          <div className="flex items-end justify-between gap-1 pt-1">
                            <div className="font-mono text-[8.5px] sm:text-[9.5px] tracking-wider text-slate-800 font-bold truncate">
                              &ldquo;123456&rdquo; 282002018: 000123&rdquo; 10
                            </div>
                            <svg viewBox="0 0 100 30" className="w-16 h-6 flex-shrink-0" aria-label="Signature">
                              <path
                                d="M8,22 C18,4 26,24 34,13 C40,7 46,22 54,15 C62,9 68,20 78,12 C84,9 88,18 94,13 M10,25 Q50,20 90,23"
                                fill="none"
                                stroke="#1D4ED8"
                                strokeWidth="2.1"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                              />
                            </svg>
                          </div>
                        </div>

                        {/* Right Clipped Layer: Vivid Jet Forensic Spectral Heatmap */}
                        <div
                          className="absolute inset-0 z-20 pointer-events-none"
                          style={{ clipPath: `inset(0 0 0 ${splitPos}%)` }}
                        >
                          <div
                            className="w-full h-full mix-blend-multiply opacity-82"
                            style={{
                              background:
                                'radial-gradient(ellipse 34% 30% at 80% 42%, rgba(239,68,68,0.96) 0%, rgba(250,204,21,0.95) 22%, rgba(74,222,128,0.82) 40%, rgba(56,189,248,0.75) 60%, rgba(37,99,235,0.76) 82%, rgba(30,58,138,0.82) 100%)',
                            }}
                          />
                          <div
                            className="absolute inset-0 opacity-65"
                            style={{
                              background:
                                'radial-gradient(ellipse 24% 22% at 82% 46%, rgba(254,240,138,0.92) 0%, rgba(249,115,22,0.82) 38%, rgba(34,211,238,0.35) 75%, transparent 100%)',
                            }}
                          />
                        </div>

                        {/* Vertical Split Seam + Draggable Knob */}
                        <div
                          className="absolute top-0 bottom-0 z-30 w-[1.5px] bg-white shadow-[0_0_8px_rgba(255,255,255,0.9)] pointer-events-none"
                          style={{ left: `${splitPos}%` }}
                        >
                          <div className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-6 h-6 rounded-full bg-white text-[#0B1F3A] shadow-md border border-slate-300 flex items-center justify-center">
                            <ChevronsLeftRight className="w-3 h-3" />
                          </div>
                        </div>

                        <input
                          type="range"
                          min={18}
                          max={84}
                          value={splitPos}
                          onChange={(e) => setSplitPos(Number(e.target.value))}
                          aria-label="Compare Original Cheque and Forensic Heatmap"
                          className="hidden sm:block absolute inset-0 z-40 w-full h-full opacity-0 cursor-ew-resize"
                        />
                      </div>

                      {/* Mobile-friendly dedicated split slider (never blocks 1-finger vertical scroll) */}
                      <div className="sm:hidden flex items-center gap-2 px-1 py-0.5">
                        <span className="text-[10px] font-mono text-sky-200/80 whitespace-nowrap">Original</span>
                        <input
                          type="range"
                          min={18}
                          max={84}
                          value={splitPos}
                          onChange={(e) => setSplitPos(Number(e.target.value))}
                          aria-label="Compare Original Cheque and Forensic Heatmap"
                          className="w-full accent-[#FF9933] h-1.5 cursor-pointer"
                        />
                        <span className="text-[10px] font-mono text-amber-300 whitespace-nowrap">ELA</span>
                      </div>

                      {/* Right 4 cols: 3 Forensic ROI Verification Tiles */}
                      <div className="sm:col-span-4 grid grid-cols-3 sm:flex sm:flex-col justify-between gap-1.5">
                        {/* Tile 1: Verified Signature Crop + Green Check */}
                        <div className="relative flex-1 rounded-md bg-gradient-to-br from-[#F8FBFF] to-[#E6EFFC] border border-sky-200/70 p-1.5 flex items-center justify-center overflow-hidden min-h-[48px]">
                          <svg viewBox="0 0 110 36" className="w-full h-8 sm:h-9" aria-label="Verified Signature ROI">
                            <path
                              d="M12,27 C22,5 32,29 40,16 C46,9 52,27 60,18 C68,11 74,25 84,15 C90,11 96,23 102,17 M14,31 Q56,25 98,28"
                              fill="none"
                              stroke="#1D4ED8"
                              strokeWidth="2.2"
                              strokeLinecap="round"
                            />
                          </svg>
                          <span className="absolute bottom-1 right-1 w-4 h-4 rounded-full bg-[#16A34A] text-white flex items-center justify-center shadow-sm">
                            <Check className="w-2.5 h-2.5 stroke-[3]" />
                          </span>
                        </div>

                        {/* Tile 2: Currency Amount Crop + Orange Alert Badge */}
                        <div className="relative flex-1 rounded-md bg-white border border-sky-200/70 px-1.5 sm:px-2 py-1.5 flex items-center justify-center min-h-[48px]">
                          <span className="font-mono font-extrabold text-[10px] sm:text-xs text-[#0B1F3A] tracking-tight whitespace-nowrap">
                            ₹ 25,000.00
                          </span>
                          <span className="absolute bottom-1 right-1 w-4 h-4 rounded-full bg-[#EA580C] text-white flex items-center justify-center shadow-sm">
                            <AlertTriangle className="w-2.5 h-2.5 stroke-[2.5]" />
                          </span>
                        </div>

                        {/* Tile 3: Spectral ELA Patch + Orange Alert Badge */}
                        <div className="relative flex-1 rounded-md overflow-hidden border border-sky-300/40 bg-[#0B1F3A] min-h-[48px]">
                          <img
                            src="/images/card-spectral.jpg"
                            alt="Spectral ELA Patch"
                            className="w-full h-full object-cover"
                          />
                          <span className="absolute bottom-1 right-1 w-4 h-4 rounded-full bg-[#EA580C] text-white flex items-center justify-center shadow-sm">
                            <AlertTriangle className="w-2.5 h-2.5 stroke-[2.5]" />
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
                {/* Sleek Dark Desktop Monitor Neck & Flat Stand */}
                <div className="hidden sm:flex flex-col items-center">
                  <div className="w-12 h-3 bg-gradient-to-b from-[#0E1826] to-[#1E293B]" />
                  <div className="w-36 h-1.5 rounded-full bg-gradient-to-r from-[#0F172A] via-[#334155] to-[#0F172A] shadow-md" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Institutional Content Container */}
      <div className="max-w-[1440px] mx-auto px-3 sm:px-6 lg:px-8 space-y-4">
        {/* 2. Floating Unified White KPI Bar (No negative overlap on phone; overlaps hero edge on sm+) */}
        <section className="mt-3 sm:-mt-8 relative z-20 bg-white rounded-2xl border border-[#DCE5F0] shadow-[0_10px_30px_rgba(11,31,58,0.09)] p-2 sm:px-3 sm:py-3.5">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-px bg-slate-200 rounded-xl overflow-hidden lg:bg-transparent lg:gap-0 lg:divide-x lg:divide-slate-200">
            {kpis.map((kpi, idx) => (
              <div
                key={idx}
                className="bg-white flex items-center justify-start sm:justify-center gap-2.5 sm:gap-3.5 py-2.5 px-3 sm:px-4 lg:py-1"
              >
                <span className="flex-shrink-0 scale-90 sm:scale-100">{kpi.icon}</span>
                <div className="leading-tight min-w-0">
                  <div className="text-lg sm:text-2xl lg:text-[26px] font-extrabold text-[#0B1F3A] tracking-tight tabular-nums">
                    {kpi.value}
                  </div>
                  <div className="text-[11px] sm:text-xs font-medium text-slate-600 mt-0.5 leading-snug">
                    {kpi.label}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* 3. Connected 4-Stage Visual Pipeline Strip (2x2 Grid on Mobile, Row + Arrows on Desktop) */}
        <section className="bg-[#F7FAFE] rounded-2xl border border-[#DCE5F0] p-3 sm:p-3.5 shadow-[0_4px_16px_rgba(11,31,58,0.04)]">
          <div className="grid grid-cols-2 lg:flex lg:flex-row items-stretch lg:items-center gap-2.5 sm:gap-3">
            {pipelineModules.map((mod, idx) => (
              <React.Fragment key={idx}>
                <button
                  type="button"
                  onClick={mod.action}
                  className="group flex-1 rounded-xl overflow-hidden bg-white border border-[#D4DFEE] shadow-sm hover:shadow-md hover:-translate-y-0.5 transition-all duration-200 text-left focus:outline-none focus:ring-2 focus:ring-[#0B1F3A] active:scale-[0.98]"
                >
                  <div className="aspect-[16/9] sm:aspect-[16/6.4] overflow-hidden bg-[#E8F0FA]">
                    <img
                      src={mod.image}
                      alt={mod.title}
                      className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
                    />
                  </div>
                  <div className="bg-white px-2.5 sm:px-3.5 py-2 sm:py-2.5 flex items-center justify-center gap-1.5 sm:gap-2 border-t border-slate-100">
                    <span className="flex-shrink-0">{mod.icon}</span>
                    <span className="text-[11px] sm:text-[13px] font-bold text-[#0B1F3A] tracking-tight text-center leading-tight">
                      {mod.title}
                    </span>
                  </div>
                </button>

                {idx < pipelineModules.length - 1 && (
                  <div className="hidden lg:flex items-center justify-center text-[#0B1F3A]/60 flex-shrink-0">
                    <ArrowRight className="w-4 h-4 stroke-[2.2]" />
                  </div>
                )}
              </React.Fragment>
            ))}
          </div>
        </section>

        {/* 4. Official Compliance & Trust Strip */}
        <section>
          <TrustBadges />
        </section>

        {/* 5. Home-Only PWA Install Card (Bottom of Home Page) */}
        {pwaInstall && (
          <section className="pt-1">
            <InstallPromptBanner
              hasNativePrompt={pwaInstall.hasNativePrompt}
              isIos={pwaInstall.isIos}
              isInstalled={pwaInstall.isInstalled}
              dismissed={pwaInstall.dismissed}
              onInstall={pwaInstall.onInstall}
              onDismiss={pwaInstall.onDismiss}
            />
          </section>
        )}
      </div>
    </div>
  );
};
