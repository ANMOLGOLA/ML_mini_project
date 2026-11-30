import React, { useState, useEffect } from 'react';
import { Clock, ShieldCheck } from 'lucide-react';

interface HeaderProps {
  fontSizeLevel?: number;
  onFontSizeChange?: (level: number) => void;
}

export const Header: React.FC<HeaderProps> = () => {
  const [sessionSeconds, setSessionSeconds] = useState<number>(892);

  useEffect(() => {
    const timer = setInterval(() => {
      setSessionSeconds((prev) => (prev > 0 ? prev - 1 : 900));
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  const formatTimer = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  return (
    <header className="bg-white border-b border-slate-200 shadow-sm sticky top-0 z-50">
      {/* Top Tricolor Accent */}
      <div className="h-1 w-full bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      {/* Main Official Header Bar */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-3 flex flex-wrap justify-between items-center gap-4">
        {/* Emblem & Portal Title */}
        <div className="flex items-center space-x-3.5">
          <div className="w-11 h-11 flex-shrink-0">
            <svg viewBox="0 0 100 100" className="w-full h-full drop-shadow-sm">
              <circle cx="50" cy="50" r="48" fill="#FFFFFF" stroke="#0A2540" strokeWidth="2.5" />
              <circle cx="50" cy="50" r="44" fill="#F8FAFC" stroke="#FF9933" strokeWidth="1.2" />
              <circle cx="50" cy="50" r="28" fill="none" stroke="#003366" strokeWidth="1.8" />
              <circle cx="50" cy="50" r="4" fill="#003366" />
              <g stroke="#003366" strokeWidth="1.2">
                <line x1="50" y1="22" x2="50" y2="78" />
                <line x1="22" y1="50" x2="78" y2="50" />
                <line x1="30" y1="30" x2="70" y2="70" />
                <line x1="30" y1="70" x2="70" y2="30" />
                <line x1="40" y1="24" x2="60" y2="76" />
                <line x1="60" y1="24" x2="40" y2="76" />
                <line x1="24" y1="40" x2="76" y2="60" />
                <line x1="24" y1="60" x2="76" y2="40" />
              </g>
              <path d="M 28 80 Q 50 72 72 80 L 68 85 Q 50 82 32 85 Z" fill="#138808" />
              <text x="50" y="93" fontSize="7" fontWeight="bold" fill="#0A2540" textAnchor="middle" fontFamily="sans-serif">
                सत्यमेव जयते
              </text>
            </svg>
          </div>

          <div>
            <div className="text-[11px] font-bold text-slate-500 uppercase tracking-widest flex items-center gap-1.5">
              <span>Government of India &bull; Reserve Bank of India</span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-emerald-700 font-bold text-[10px]">NPCI GRID LIVE</span>
            </div>
            <h1 className="text-base sm:text-lg font-black text-[#0A2540] tracking-tight">
              National Cheque Truncation & Forensic Audit Portal
            </h1>
          </div>
        </div>

        {/* Live Session & Security Badges */}
        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1.5 text-slate-700 bg-slate-50 px-3 py-1.5 rounded-xl border border-slate-200 font-mono font-bold">
            <Clock className="w-3.5 h-3.5 text-blue-600" />
            <span>SESSION: {formatTimer(sessionSeconds)}</span>
          </div>

          <span className="hidden sm:inline-flex items-center gap-1 px-3 py-1.5 rounded-xl font-bold text-xs bg-emerald-50 text-emerald-800 border border-emerald-200">
            <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
            <span>CTS-2010 SECURE</span>
          </span>
        </div>
      </div>
    </header>
  );
};
