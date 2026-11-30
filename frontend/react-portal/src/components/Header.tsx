import React, { useState, useEffect } from 'react';
import { Clock } from 'lucide-react';

interface HeaderProps {
  fontSizeLevel?: number;
  onFontSizeChange?: (level: number) => void;
}

export const Header: React.FC<HeaderProps> = ({ fontSizeLevel = 14, onFontSizeChange = () => {} }) => {
  const [sessionSeconds, setSessionSeconds] = useState<number>(892); // ~14 mins
  const [selectedBank, setSelectedBank] = useState<string>('State Bank of India');

  // Realistic bank session timer countdown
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
      {/* 1. Top National Tricolor Stripe */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      {/* 2. Official Gov & Accessibility Bar */}
      <div className="bg-[#0A2540] text-slate-300 text-xs px-4 md:px-8 py-1.5 flex justify-between items-center border-b border-slate-800">
        <div className="flex items-center space-x-3">
          <span className="font-bold text-white flex items-center gap-1.5">
            <span className="text-amber-400">🏛️</span> भारत सरकार &bull; Government of India
          </span>
          <span className="text-slate-600">|</span>
          <span className="hidden sm:inline text-slate-300 font-medium">
            भारतीय रिज़र्व बैंक &bull; Reserve Bank of India (CTS Clearing Grid)
          </span>
        </div>

        <div className="flex items-center space-x-4">
          <div className="flex items-center space-x-1.5 text-[11px] text-amber-300 font-mono font-bold">
            <Clock className="w-3.5 h-3.5" />
            <span>SESSION: {formatTimer(sessionSeconds)}</span>
          </div>

          <div className="hidden sm:flex items-center space-x-2 text-slate-400">
            <span>Font:</span>
            <div className="inline-flex space-x-1">
              <button
                onClick={() => onFontSizeChange(Math.max(12, fontSizeLevel - 1))}
                className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 text-[10px] font-bold border border-slate-700"
              >
                A-
              </button>
              <button
                onClick={() => onFontSizeChange(14)}
                className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 text-[10px] font-bold border border-slate-700"
              >
                A
              </button>
              <button
                onClick={() => onFontSizeChange(Math.min(18, fontSizeLevel + 1))}
                className="px-1.5 py-0.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 text-[10px] font-bold border border-slate-700"
              >
                A+
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* 3. Official Identity Banner (Authentic Bank & National Clearing House Style) */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-3 flex flex-wrap justify-between items-center gap-4">
        <div className="flex items-center space-x-3.5">
          {/* Ashoka Lion Emblem */}
          <div className="w-12 h-12 flex-shrink-0">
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
              <span>NPCI Interbank Clearing Portal</span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-emerald-700 font-extrabold text-[10px]">GRID LIVE</span>
            </div>
            <h1 className="text-base sm:text-lg font-black text-[#0A2540] tracking-tight leading-snug">
              National Cheque Truncation System (CTS-2010)
            </h1>
            <p className="text-[10px] font-bold text-slate-500 uppercase">
              Automated Forensic Forgery & Payee Discrepancy Verification Engine
            </p>
          </div>
        </div>

        {/* Bank Officer Credentials & Bank Switcher */}
        <div className="flex items-center space-x-3">
          {/* Active Bank Selector Pill */}
          <div className="flex items-center space-x-2 bg-slate-50 border border-slate-300 rounded-xl px-3 py-1.5 text-xs">
            <span className="w-2.5 h-2.5 rounded-full bg-[#0082C8]" />
            <select
              value={selectedBank}
              onChange={(e) => setSelectedBank(e.target.value)}
              className="bg-transparent font-bold text-slate-800 text-xs focus:outline-none cursor-pointer"
            >
              <option value="State Bank of India">State Bank of India (SBIN0000691)</option>
              <option value="Punjab National Bank">Punjab National Bank (PUNB0012300)</option>
              <option value="HDFC Bank Ltd">HDFC Bank Ltd (HDFC0000240)</option>
              <option value="ICICI Bank Ltd">ICICI Bank Ltd (ICIC0000001)</option>
            </select>
          </div>

          {/* Officer Profile Badge */}
          <div className="hidden md:flex items-center space-x-2 bg-slate-100 px-3 py-1.5 rounded-xl border border-slate-200 text-xs">
            <div className="w-6 h-6 rounded-full bg-[#0A2540] text-amber-300 font-black text-[10px] flex items-center justify-center">
              AO
            </div>
            <div>
              <div className="font-extrabold text-slate-900 leading-tight">Off. R. Sen (L3)</div>
              <div className="text-[9px] font-mono text-slate-500">ID: CTS-8492</div>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
};
