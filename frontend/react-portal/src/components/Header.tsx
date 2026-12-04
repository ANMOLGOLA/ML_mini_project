import React from 'react';
import { Home, ScanLine, Database, BookOpen, Network } from 'lucide-react';
import type { TabKey } from '../types';

interface HeaderProps {
  activeTab: TabKey;
  onSelectTab: (tab: TabKey) => void;
}

export const Header: React.FC<HeaderProps> = ({ activeTab, onSelectTab }) => {
  const navItems: Array<{ key: TabKey; label: string; icon: React.ReactNode }> = [
    { key: 'landing', label: 'Home', icon: <Home className="w-4 h-4" /> },
    { key: 'terminal', label: 'Audit Terminal', icon: <ScanLine className="w-4 h-4" /> },
    { key: 'ledger', label: 'Clearing Ledger', icon: <Database className="w-4 h-4" /> },
    { key: 'standards', label: 'CTS Standards', icon: <BookOpen className="w-4 h-4" /> },
    { key: 'architecture', label: 'Architecture', icon: <Network className="w-4 h-4" /> },
  ];

  return (
    <header className="sticky top-0 z-50 shadow-sm">
      {/* 1. Sovereign White Institutional Identity Bar */}
      <div className="bg-white border-b border-slate-200/90">
        <div className="max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-8 py-2.5 flex flex-wrap items-center justify-between gap-4">
          {/* Left: Gov of India Emblem + RBI Seal + Tricolor Accent */}
          <div
            onClick={() => onSelectTab('landing')}
            className="flex items-center gap-3 sm:gap-4 cursor-pointer select-none"
          >
            {/* Ashoka Emblem + Government of India */}
            <div className="flex items-center gap-2.5">
              <svg viewBox="0 0 64 80" className="w-8 h-10 flex-shrink-0" aria-label="State Emblem of India">
                <g fill="#4B5563" stroke="#1F2937" strokeWidth="1.2">
                  {/* Crown / Lions silhouette */}
                  <ellipse cx="32" cy="18" rx="9" ry="10" fill="#6B7280" />
                  <ellipse cx="21" cy="22" rx="6.5" ry="8.5" fill="#4B5563" />
                  <ellipse cx="43" cy="22" rx="6.5" ry="8.5" fill="#4B5563" />
                  <path d="M16 32 Q32 28 48 32 L46 44 Q32 41 18 44 Z" fill="#6B7280" />
                  {/* Abacus with Ashoka Chakra */}
                  <rect x="14" y="45" width="36" height="11" rx="2" fill="#E5E7EB" stroke="#374151" />
                  <circle cx="32" cy="50.5" r="4" fill="none" stroke="#0B1F3A" strokeWidth="1.4" />
                  <circle cx="32" cy="50.5" r="1" fill="#0B1F3A" />
                  {/* Lotus Pedestal */}
                  <path d="M16 57 Q32 68 48 57 L44 65 Q32 71 20 65 Z" fill="#9CA3AF" />
                </g>
                <text x="32" y="77" fontSize="6.5" fontWeight="700" fill="#1F2937" textAnchor="middle">
                  सत्यमेव जयते
                </text>
              </svg>
              <div className="leading-tight">
                <div className="font-devanagari text-xs font-bold text-[#0B1F3A]">भारत सरकार</div>
                <div className="text-[11px] font-semibold text-slate-700">Government of India</div>
              </div>
            </div>

            <div className="hidden sm:block h-8 w-px bg-slate-200" />

            {/* RBI Circular Seal + Reserve Bank of India */}
            <div className="hidden sm:flex items-center gap-2.5">
              <svg viewBox="0 0 64 64" className="w-9 h-9 flex-shrink-0" aria-label="Reserve Bank of India Seal">
                <circle cx="32" cy="32" r="30" fill="#0B1F3A" stroke="#D97706" strokeWidth="2.5" />
                <circle cx="32" cy="32" r="24" fill="#FEF3C7" stroke="#B45309" strokeWidth="1.5" />
                <circle cx="32" cy="32" r="17" fill="#0B1F3A" />
                {/* Stylized Palm & Emblem motif */}
                <path d="M32 20 L32 42 M26 24 Q32 19 38 24 M25 28 Q32 24 39 28" stroke="#F59E0B" strokeWidth="2" fill="none" strokeLinecap="round" />
                <ellipse cx="32" cy="39" rx="7" ry="3.5" fill="#F59E0B" />
              </svg>
              <div className="leading-tight">
                <div className="font-devanagari text-xs font-bold text-[#0B1F3A]">भारतीय रिज़र्व बैंक</div>
                <div className="text-[11px] font-semibold text-slate-700">Reserve Bank of India</div>
              </div>
            </div>

            <div className="hidden md:block h-8 w-px bg-slate-200" />

            {/* Diagonal Tricolor Ribbon Accent */}
            <div className="hidden md:flex items-center gap-1 -skew-x-12 px-1">
              <span className="w-1.5 h-8 rounded-sm bg-[#FF9933]" />
              <span className="w-1 h-8 rounded-sm bg-white border border-slate-200" />
              <span className="w-1.5 h-8 rounded-sm bg-[#138808]" />
            </div>
          </div>

          {/* Center: Portal Title */}
          <div
            onClick={() => onSelectTab('landing')}
            className="text-center cursor-pointer flex-1 min-w-[240px]"
          >
            <h1 className="text-base sm:text-lg lg:text-xl font-bold text-[#0B1F3A] tracking-tight leading-snug">
              National Cheque Truncation &amp; Forensic Audit Portal
            </h1>
            <div className="text-[11px] font-bold tracking-wider text-slate-500 uppercase">
              RBI CTS-2010
            </div>
          </div>

          {/* Right: Crisp Live Indicator */}
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-emerald-50/80 border border-emerald-200/80">
            <span className="relative flex h-2.5 w-2.5">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#16A34A] opacity-75" />
              <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-[#16A34A]" />
            </span>
            <span className="text-xs font-bold text-[#0B1F3A]">Live</span>
          </div>
        </div>
      </div>

      {/* 2. Deep Sovereign Navy Navigation Bar */}
      <nav className="bg-[#0B1F3A] border-b border-[#1A355B]">
        <div className="max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center justify-start sm:justify-center overflow-x-auto py-2 gap-1 sm:gap-0">
            {navItems.map((item, idx) => {
              const isActive = activeTab === item.key;
              return (
                <React.Fragment key={item.key}>
                  {idx > 0 && (
                    <span className="hidden sm:inline-block h-5 w-px bg-white/15 mx-3 lg:mx-5 flex-shrink-0" />
                  )}
                  <button
                    onClick={() => onSelectTab(item.key)}
                    className={`flex items-center gap-2 px-4 sm:px-5 py-2 rounded-lg text-xs sm:text-sm font-semibold whitespace-nowrap transition-all duration-150 ${
                      isActive
                        ? 'bg-[#E3EEFA] text-[#0B1F3A] font-bold shadow-sm'
                        : 'text-slate-100 hover:text-white hover:bg-white/10'
                    }`}
                  >
                    <span className={isActive ? 'text-[#0B1F3A]' : 'text-sky-200'}>{item.icon}</span>
                    <span>{item.label}</span>
                  </button>
                </React.Fragment>
              );
            })}
          </div>
        </div>
      </nav>
    </header>
  );
};
