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
      icon: <Clock className="w-7 h-7 text-[#1E4E8C]" />,
      accentBorder: 'border-l-[#2563EB]',
      tintBg: 'from-blue-50/90 via-white to-white',
    },
    {
      value: '0.977',
      title: 'Siamese Signature Val AUC',
      icon: <Fingerprint className="w-7 h-7 text-[#4338CA]" />,
      accentBorder: 'border-l-[#6366F1]',
      tintBg: 'from-indigo-50/90 via-white to-white',
    },
    {
      value: '93 / 93',
      title: 'Automated Tests Passed',
      icon: <CheckCircle2 className="w-7 h-7 text-[#16A34A]" />,
      accentBorder: 'border-l-[#22C55E]',
      tintBg: 'from-emerald-50/90 via-white to-white',
    },
    {
      value: '100%',
      title: 'Zero-PII Synthetic Compliance',
      icon: <Database className="w-7 h-7 text-[#D97706]" />,
      accentBorder: 'border-l-[#F59E0B]',
      tintBg: 'from-amber-50/90 via-white to-white',
    },
  ];

  const visualModules = [
    {
      title: 'Layout Detection',
      image: '/images/card-layout.jpg',
      icon: <ScanLine className="w-4 h-4 text-sky-300" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Currency & Payee Check',
      image: '/images/card-currency.jpg',
      icon: <IndianRupee className="w-4 h-4 text-emerald-300" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Signature Similarity',
      image: '/images/card-signature.jpg',
      icon: <Fingerprint className="w-4 h-4 text-indigo-300" />,
      action: onLaunchTerminal,
    },
    {
      title: 'Spectral Analysis',
      image: '/images/card-spectral.jpg',
      icon: <Search className="w-4 h-4 text-amber-300" />,
      action: onNavigateToArchitecture || onLaunchTerminal,
    },
  ];

  return (
    <div className="space-y-6 pb-4">
      {/* 1. Full-Bleed Photorealistic Hero Banner with Interactive Forensic Split-Slider */}
      <section className="relative overflow-hidden border-b border-[#D5E1EE] bg-[#E8F0F8]">
        {/* Architectural RBI Background Image */}
        <img
          src="/images/hero-rbi-bg.jpg"
          alt="Reserve Bank of India Headquarters"
          className="absolute inset-0 w-full h-full object-cover object-left select-none pointer-events-none"
        />
        {/* Clean Daylight Luminance Veil for Razor-Sharp Foreground Contrast */}
        <div
          className="absolute inset-0 pointer-events-none"
          style={{
            background:
              'linear-gradient(90deg, rgba(255,255,255,0.06) 0%, rgba(244,248,253,0.78) 26%, rgba(240,246,252,0.88) 54%, rgba(226,236,248,0.68) 100%)',
          }}
        />

        <div className="relative z-10 max-w-[1360px] mx-auto px-4 sm:px-6 lg:px-8 py-9 lg:py-12">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
            {/* Left-Center: Bold Headline + Tricolor Accent + Primary/Secondary CTAs */}
            <div className="lg:col-span-5 lg:col-start-2 xl:col-start-3 xl:col-span-4 space-y-5">
              <div className="space-y-3">
                <h2 className="text-4xl sm:text-5xl font-bold text-[#0B1F3A] leading-[1.08] tracking-tight drop-shadow-[0_1px_1px_rgba(255,255,255,0.8)]">
                  Cheque
                  <br />
                  Forensic Audit
                </h2>
                {/* Tricolor Horizontal Accent Bar */}
                <div className="flex items-center gap-1 pt-0.5">
                  <span className="h-1.5 w-10 rounded-full bg-[#FF9933]" />
                  <span className="h-1.5 w-4 rounded-full bg-white border border-slate-200" />
                  <span className="h-1.5 w-10 rounded-full bg-[#138808]" />
                </div>
              </div>

              <div className="flex flex-col gap-3 max-w-[260px]">
                <button
                  onClick={onLaunchTerminal}
                  className="w-full px-5 py-3.5 rounded-xl bg-[#0B1F3A] hover:bg-[#132F56] text-white font-bold text-sm shadow-lg shadow-[#0B1F3A]/20 transition-all duration-150 flex items-center justify-between group"
                >
                  <span className="flex items-center gap-2.5">
                    <ScanLine className="w-4 h-4 text-sky-300" />
                    <span>Open Audit Terminal</span>
                  </span>
                  <ArrowRight className="w-4 h-4 text-sky-200 group-hover:translate-x-0.5 transition-transform" />
                </button>

                <button
                  onClick={onNavigateToLedger}
                  className="w-full px-5 py-3 rounded-xl bg-white/95 hover:bg-white text-[#0B1F3A] font-bold text-sm border border-[#CBD8E6] shadow-sm transition-all duration-150 flex items-center justify-between group"
                >
                  <span className="flex items-center gap-2.5">
                    <Database className="w-4 h-4 text-[#0B1F3A]" />
                    <span>Clearing Ledger</span>
                  </span>
                  <ArrowRight className="w-4 h-4 text-slate-500 group-hover:translate-x-0.5 transition-transform" />
                </button>
              </div>
            </div>

            {/* Right: Sleek Dark-Bezel Interactive Original <-> Forensic Heatmap Monitor */}
            <div className="lg:col-span-6 xl:col-span-6 flex justify-center lg:justify-end">
              <div className="w-full max-w-[540px] rounded-2xl bg-[#111E32] p-3.5 shadow-2xl border border-slate-600/60 ring-1 ring-white/10">
                {/* Screen Top Mode Pills */}
                <div className="flex items-center justify-between mb-2.5 px-1">
                  <span className="px-3 py-1 rounded-full text-[11px] font-bold bg-white/10 text-slate-100 border border-white/15">
                    Original
                  </span>
                  <span className="text-[10px] font-mono text-sky-300/90 uppercase tracking-wider">
                    Drag to Inspect ELA Spectrum
                  </span>
                  <span className="px-3 py-1 rounded-full text-[11px] font-bold bg-sky-500/20 text-sky-200 border border-sky-400/30">
                    Forensic Heatmap
                  </span>
                </div>

                {/* Interactive Split Cheque Canvas */}
                <div className="relative rounded-xl overflow-hidden bg-gradient-to-br from-[#F7FAFF] to-[#E9F1FC] border border-slate-300 shadow-inner select-none aspect-[16/8.2]">
                  {/* Subtle Guilloche Cheque Grid Lines */}
                  <div
                    className="absolute inset-0 opacity-25 pointer-events-none"
                    style={{
                      backgroundImage:
                        'repeating-linear-gradient(0deg, transparent, transparent 15px, #93C5FD 16px), repeating-linear-gradient(90deg, transparent, transparent 31px, #BFDBFE 32px)',
                    }}
                  />

                  {/* Base Layer: Crisp Original CTS-2010 Cheque */}
                  <div className="relative z-10 h-full p-4 sm:p-5 flex flex-col justify-between text-[#0B1F3A]">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <div className="w-7 h-7 rounded-md bg-[#0B1F3A] text-white flex items-center justify-center">
                          <Landmark className="w-4 h-4" />
                        </div>
                        <span className="font-bold text-sm tracking-wide text-[#0B1F3A]">BANK</span>
                      </div>
                      <span className="text-[10px] font-mono font-semibold text-slate-500 border border-slate-300 bg-white/80 px-2 py-0.5 rounded">
                        CTS-2010
                      </span>
                    </div>

                    <div className="space-y-2.5 my-auto">
                      <div className="flex items-baseline gap-2 border-b border-slate-300/90 pb-1">
                        <span className="text-[10px] font-bold text-slate-500 uppercase">Pay</span>
                        <span className="text-xs sm:text-sm font-semibold italic text-slate-800">
                          ABC Traders Pvt. Ltd.
                        </span>
                      </div>

                      <div className="flex items-center justify-between gap-3">
                        <div className="flex-1 flex items-baseline gap-2 border-b border-slate-300/90 pb-1">
                          <span className="text-[10px] font-bold text-slate-500 uppercase">Rupees</span>
                          <span className="text-xs sm:text-sm font-semibold italic text-slate-800">
                            Twenty Five Thousand Only
                          </span>
                        </div>
                        <div className="px-2.5 py-1 rounded bg-white border-2 border-[#0B1F3A]/30 font-mono font-bold text-xs sm:text-sm text-[#0B1F3A] shadow-xs whitespace-nowrap">
                          ₹ 25,000.00
                        </div>
                      </div>
                    </div>

                    <div className="flex items-end justify-between pt-1">
                      <div className="font-mono text-[10px] sm:text-xs tracking-[0.18em] text-slate-700 font-semibold">
                        &ldquo;123456&rdquo; &nbsp; 282002018: &nbsp; 000123&rdquo; &nbsp; 10
                      </div>
                      {/* Handwritten Cursive Signature SVG */}
                      <svg viewBox="0 0 110 34" className="w-24 h-8 flex-shrink-0" aria-label="Handwritten Signature">
                        <path
                          d="M8,26 C18,6 28,28 36,16 C42,8 48,26 56,18 C64,10 70,24 80,14 C86,10 92,22 102,16 M12,29 Q54,24 98,27"
                          fill="none"
                          stroke="#1D4ED8"
                          strokeWidth="2.1"
                          strokeLinecap="round"
                          strokeLinejoin="round"
                        />
                      </svg>
                    </div>
                  </div>

                  {/* Right Clipped Layer: Vibrant Jet Forensic Spectral Heatmap Overlay */}
                  <div
                    className="absolute inset-0 z-20 pointer-events-none"
                    style={{ clipPath: `inset(0 0 0 ${splitPos}%)` }}
                  >
                    {/* Base Royal-Blue Spectral Tint */}
                    <div
                      className="w-full h-full mix-blend-multiply opacity-80"
                      style={{
                        background:
                          'radial-gradient(circle at 82% 48%, rgba(239,68,68,0.95) 0%, rgba(250,204,21,0.9) 14%, rgba(34,211,238,0.72) 28%, rgba(37,99,235,0.68) 52%, rgba(30,58,138,0.75) 100%)',
                      }}
                    />
                    {/* Secondary ELA Hotspot Glow around Amount & Signature */}
                    <div
                      className="absolute inset-0 opacity-65"
                      style={{
                        background:
                          'radial-gradient(ellipse 26% 24% at 83% 50%, rgba(254,240,138,0.95) 0%, rgba(249,115,22,0.85) 38%, rgba(56,189,248,0.35) 75%, transparent 100%)',
                      }}
                    />
                    {/* Crisp Green Detection Frame around Amount Box */}
                    <div className="absolute right-4 sm:right-5 top-[41%] w-[26%] h-[21%] border-2 border-emerald-400 rounded shadow-[0_0_12px_rgba(52,211,153,0.8)]" />
                  </div>

                  {/* Vertical Split Divider + Draggable Handle */}
                  <div
                    className="absolute top-0 bottom-0 z-30 w-0.5 bg-white shadow-[0_0_10px_rgba(11,31,58,0.6)] pointer-events-none"
                    style={{ left: `${splitPos}%` }}
                  >
                    <div className="absolute top-1/2 -translate-y-1/2 -translate-x-1/2 w-8 h-8 rounded-full bg-white text-[#0B1F3A] shadow-lg border border-slate-300 flex items-center justify-center">
                      <ChevronsLeftRight className="w-4 h-4" />
                    </div>
                  </div>

                  {/* Accessible Full-Area Invisible Range Input for Smooth Dragging */}
                  <input
                    type="range"
                    min={12}
                    max={88}
                    value={splitPos}
                    onChange={(e) => setSplitPos(Number(e.target.value))}
                    aria-label="Compare Original Cheque and Forensic Heatmap"
                    className="absolute inset-0 z-40 w-full h-full opacity-0 cursor-ew-resize"
                  />
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Main Centered Institutional Grid */}
      <div className="max-w-[1360px] mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {/* 2. Four Accent-Bordered KPI Metric Cards */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          {kpis.map((kpi, idx) => (
            <div
              key={idx}
              title={kpi.title}
              className={`bg-gradient-to-r ${kpi.tintBg} rounded-2xl border border-[#DCE5F0] border-l-4 ${kpi.accentBorder} px-5 py-4 shadow-sm hover:shadow-md hover:-translate-y-0.5 transition-all duration-150 flex items-center justify-center gap-4`}
            >
              <span className="flex-shrink-0">{kpi.icon}</span>
              <span className="text-2xl sm:text-3xl font-bold font-mono text-[#0B1F3A] tracking-tight">
                {kpi.value}
              </span>
            </div>
          ))}
        </section>

        {/* 3. Four Photorealistic Visual Feature Cards (Direct 1-Click Access) */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {visualModules.map((mod, idx) => (
            <button
              key={idx}
              type="button"
              onClick={mod.action}
              className="group relative rounded-2xl overflow-hidden border border-[#CFDCEB] bg-[#0B1F3A] shadow-md hover:shadow-xl hover:-translate-y-1 transition-all duration-200 text-left aspect-[16/10] focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
            >
              <img
                src={mod.image}
                alt={mod.title}
                className="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300"
              />
              {/* Sleek Frosted Dark Navy Caption Bar */}
              <div className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-[#0B1F3A]/95 via-[#0B1F3A]/85 to-[#0B1F3A]/70 backdrop-blur-[2px] px-4 py-3 flex items-center justify-between border-t border-white/10">
                <span className="flex items-center gap-2.5 text-white font-bold text-sm tracking-tight">
                  {mod.icon}
                  <span>{mod.title}</span>
                </span>
                <ArrowRight className="w-4 h-4 text-sky-300 opacity-75 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" />
              </div>
            </button>
          ))}
        </section>

        {/* 4. Official Trust Badges Horizontal Bar */}
        <section>
          <TrustBadges />
        </section>
      </div>
    </div>
  );
};
