import React from 'react';
import { Home, ScanLine, Database, BookOpen, Layers, Megaphone, Download } from 'lucide-react';
import type { TabKey } from '../types';

interface HeaderProps {
  activeTab: TabKey;
  onSelectTab: (tab: TabKey) => void;
  canInstall?: boolean;
  onInstallClick?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab,
  onSelectTab,
  canInstall = false,
  onInstallClick,
}) => {
  const navItems: Array<{ key: TabKey; label: string; icon: React.ReactNode; liveBadge?: boolean }> = [
    { key: 'landing', label: 'Home', icon: <Home className="w-4 h-4" /> },
    { key: 'terminal', label: 'Audit Terminal', icon: <ScanLine className="w-4 h-4" />, liveBadge: true },
    { key: 'ledger', label: 'Clearing Ledger', icon: <Database className="w-4 h-4" /> },
    { key: 'standards', label: 'CTS Standards', icon: <BookOpen className="w-4 h-4" /> },
    { key: 'architecture', label: 'Architecture', icon: <Layers className="w-4 h-4" /> },
  ];

  return (
    <header className="sticky top-0 z-50 shadow-sm safe-top bg-white">
      {/* 1. Sovereign White Institutional Identity Bar */}
      <div className="bg-white border-b border-slate-200/90">
        {/* Compact Mobile App Top Bar (< md) */}
        <div className="md:hidden px-3.5 py-2 flex items-center justify-between gap-2">
          <button
            type="button"
            onClick={() => onSelectTab('landing')}
            className="flex items-center gap-2.5 min-w-0 text-left"
          >
            <svg viewBox="0 0 64 64" className="w-8 h-8 flex-shrink-0" aria-label="RBI Seal">
              <circle cx="32" cy="32" r="30" fill="#0B1F3A" stroke="#D97706" strokeWidth="2.5" />
              <circle cx="32" cy="32" r="24" fill="#FEF3C7" stroke="#B45309" strokeWidth="1.5" />
              <circle cx="32" cy="32" r="17" fill="#0B1F3A" />
              <path d="M32 20 L32 42 M26 24 Q32 19 38 24 M25 28 Q32 24 39 28" stroke="#F59E0B" strokeWidth="2" fill="none" strokeLinecap="round" />
              <ellipse cx="32" cy="39" rx="7" ry="3.5" fill="#F59E0B" />
            </svg>
            <div className="min-w-0">
              <div className="text-sm font-extrabold text-[#0B1F3A] leading-tight truncate">
                CTS-2010 Audit Portal
              </div>
              <div className="text-[10px] font-bold text-slate-500 tracking-wide truncate">
                Govt. of India &bull; Reserve Bank of India
              </div>
            </div>
          </button>

          <div className="flex items-center gap-1.5 flex-shrink-0">
            {canInstall && onInstallClick && (
              <button
                type="button"
                onClick={onInstallClick}
                className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-full bg-[#0B1F3A] text-white text-[11px] font-bold shadow-xs active:scale-95 transition"
              >
                <Download className="w-3 h-3 text-[#FF9933]" />
                <span>Install</span>
              </button>
            )}
            <div className="flex items-center gap-1.5 px-2.5 py-1 rounded-full bg-emerald-50 border border-emerald-200">
              <span className="relative flex h-2 w-2">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#16A34A] opacity-75" />
                <span className="relative inline-flex rounded-full h-2 w-2 bg-[#16A34A]" />
              </span>
              <span className="text-[11px] font-bold text-[#0B1F3A]">Live</span>
            </div>
          </div>
        </div>

        {/* Mobile Thin Tricolor Hairline */}
        <div
          className="md:hidden h-[3px] w-full"
          style={{
            background:
              'linear-gradient(90deg, #FF9933 0%, #FF9933 33%, #FFFFFF 33%, #FFFFFF 66%, #138808 66%, #138808 100%)',
          }}
        />

        {/* Desktop Institutional Header (>= md) */}
        <div className="hidden md:flex max-w-[1440px] mx-auto px-6 lg:px-8 py-2 flex-wrap items-center justify-between gap-3">
          {/* Left: Gov of India Emblem + RBI Seal + Tricolor Accent */}
          <div
            onClick={() => onSelectTab('landing')}
            className="flex items-center gap-3.5 cursor-pointer select-none"
          >
            {/* Ashoka Emblem + Government of India */}
            <div className="flex items-center gap-2">
              <svg viewBox="0 0 64 80" className="w-8 h-9 flex-shrink-0" aria-label="State Emblem of India">
                <g fill="#4B5563" stroke="#1F2937" strokeWidth="1.2">
                  <ellipse cx="32" cy="18" rx="9" ry="10" fill="#6B7280" />
                  <ellipse cx="21" cy="22" rx="6.5" ry="8.5" fill="#4B5563" />
                  <ellipse cx="43" cy="22" rx="6.5" ry="8.5" fill="#4B5563" />
                  <path d="M16 32 Q32 28 48 32 L46 44 Q32 41 18 44 Z" fill="#6B7280" />
                  <rect x="14" y="45" width="36" height="11" rx="2" fill="#E5E7EB" stroke="#374151" />
                  <circle cx="32" cy="50.5" r="4" fill="none" stroke="#0B1F3A" strokeWidth="1.4" />
                  <circle cx="32" cy="50.5" r="1" fill="#0B1F3A" />
                  <path d="M16 57 Q32 68 48 57 L44 65 Q32 71 20 65 Z" fill="#9CA3AF" />
                </g>
                <text x="32" y="77" fontSize="6.5" fontWeight="700" fill="#1F2937" textAnchor="middle">
                  सत्यमेव जयते
                </text>
              </svg>
              <div className="leading-tight">
                <div className="font-devanagari text-[13px] font-bold text-[#0B1F3A]">भारत सरकार</div>
                <div className="text-[11px] font-semibold text-slate-700">Government of India</div>
              </div>
            </div>

            <div className="h-8 w-px bg-slate-200" />

            {/* RBI Circular Seal + Reserve Bank of India */}
            <div className="flex items-center gap-2">
              <svg viewBox="0 0 64 64" className="w-9 h-9 flex-shrink-0" aria-label="Reserve Bank of India Seal">
                <circle cx="32" cy="32" r="30" fill="#0B1F3A" stroke="#D97706" strokeWidth="2.5" />
                <circle cx="32" cy="32" r="24" fill="#FEF3C7" stroke="#B45309" strokeWidth="1.5" />
                <circle cx="32" cy="32" r="17" fill="#0B1F3A" />
                <path d="M32 20 L32 42 M26 24 Q32 19 38 24 M25 28 Q32 24 39 28" stroke="#F59E0B" strokeWidth="2" fill="none" strokeLinecap="round" />
                <ellipse cx="32" cy="39" rx="7" ry="3.5" fill="#F59E0B" />
              </svg>
              <div className="leading-tight">
                <div className="font-devanagari text-[13px] font-bold text-[#0B1F3A]">भारतीय रिज़र्व बैंक</div>
                <div className="text-[11px] font-semibold text-slate-700">Reserve Bank of India</div>
              </div>
            </div>

            <div className="h-8 w-px bg-slate-200" />

            {/* Diagonal Tricolor Ribbon Accent */}
            <div className="flex items-center gap-[3px] -skew-x-[22deg] px-1">
              <span className="w-1.5 h-8 rounded-[2px] bg-[#FF9933]" />
              <span className="w-1 h-8 bg-white" />
              <span className="w-1.5 h-8 rounded-[2px] bg-[#138808]" />
            </div>
          </div>

          {/* Center: Portal Title */}
          <div
            onClick={() => onSelectTab('landing')}
            className="text-center cursor-pointer flex-1 min-w-[240px]"
          >
            <h1 className="text-lg lg:text-[21px] font-extrabold text-[#0B1F3A] tracking-tight leading-tight">
              National Cheque Truncation &amp; Forensic Audit Portal
            </h1>
            <div className="text-xs font-bold tracking-wider text-slate-600 uppercase mt-0.5">
              RBI CTS-2010
            </div>
          </div>

          {/* Right: Install App (if eligible) + Crisp Live System Pill */}
          <div className="flex items-center gap-2">
            {canInstall && onInstallClick && (
              <button
                type="button"
                onClick={onInstallClick}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[#0B1F3A] hover:bg-[#132F56] text-white text-xs font-bold shadow-xs transition"
              >
                <Download className="w-3.5 h-3.5 text-[#FF9933]" />
                <span>Install App</span>
              </button>
            )}
            <div className="flex items-center gap-2 px-3.5 py-1.5 rounded-full bg-emerald-50 border border-emerald-200/90 shadow-xs">
              <span className="relative flex h-2.5 w-2.5">
                <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#16A34A] opacity-75" />
                <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-[#16A34A]" />
              </span>
              <span className="text-xs font-bold text-[#0B1F3A]">Live System</span>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Deep Sovereign Navy Navigation Bar (Desktop >= md; Mobile uses fixed bottom nav) */}
      <nav className="hidden md:block bg-[#0B1F3A] border-b border-[#1A355B]">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-8">
          <div className="flex items-center justify-center overflow-x-auto py-1.5 gap-0 no-scrollbar">
            {navItems.map((item, idx) => {
              const isActive = activeTab === item.key;
              return (
                <React.Fragment key={item.key}>
                  {idx > 0 && (
                    <span className="inline-block h-5 w-px bg-white/20 mx-3 lg:mx-5 flex-shrink-0" />
                  )}
                  <button
                    onClick={() => onSelectTab(item.key)}
                    className={`flex items-center gap-2 px-5 py-1.5 rounded-lg text-sm font-semibold whitespace-nowrap transition-all duration-150 ${
                      isActive
                        ? 'bg-[#DCEAFB] text-[#0B1F3A] font-bold shadow-sm'
                        : 'text-slate-100 hover:text-white hover:bg-white/10'
                    }`}
                  >
                    <span className={isActive ? 'text-[#0B1F3A]' : 'text-sky-200'}>{item.icon}</span>
                    <span>{item.label}</span>
                    {item.liveBadge && (
                      <span className="ml-0.5 px-2 py-0.5 rounded-full text-[10px] font-extrabold tracking-wider uppercase bg-[#16A34A] text-white shadow-xs">
                        LIVE
                      </span>
                    )}
                  </button>
                </React.Fragment>
              );
            })}
          </div>
        </div>
      </nav>

      {/* 3. Official Gazette Notice Strip (Desktop >= md) */}
      <div className="hidden md:block bg-white border-b border-[#DCE5F0]">
        <div className="max-w-[1440px] mx-auto px-6 lg:px-8 py-1.5 flex items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-3 min-w-0">
            <span className="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md bg-[#F97316] text-white font-bold text-[11px] flex-shrink-0 shadow-xs">
              <Megaphone className="w-3.5 h-3.5" />
              <span>Gazette Notice</span>
            </span>
            <span className="inline-block h-4 w-px bg-slate-300 flex-shrink-0" />
            <p className="text-slate-700 truncate">
              <strong className="font-bold text-[#0B1F3A]">RBI CTS-2010:</strong> All member banks shall process cheque images as per prescribed CTS standards.
            </p>
          </div>
          <div className="flex items-center gap-3 flex-shrink-0">
            <span className="h-4 w-px bg-slate-300" />
            <span className="font-mono text-[11px] font-semibold text-slate-600">
              RBI/DPSS/CTS/2010/34
            </span>
          </div>
        </div>
      </div>
    </header>
  );
};
