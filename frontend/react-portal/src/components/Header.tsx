import React from 'react';
import { ShieldCheck, Landmark } from 'lucide-react';

interface HeaderProps {
  fontSizeLevel?: number;
  onFontSizeChange?: (level: number) => void;
}

export const Header: React.FC<HeaderProps> = ({ fontSizeLevel = 14, onFontSizeChange = () => {} }) => {
  return (
    <header className="bg-white border-b border-slate-200 shadow-sm sticky top-0 z-50">
      {/* Top National Tricolor Stripe */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      {/* Accessibility & Government Utility Bar */}
      <div className="bg-slate-900 text-slate-300 text-xs px-4 md:px-8 py-1.5 flex justify-between items-center">
        <div className="flex items-center space-x-3">
          <span className="font-semibold text-slate-200">भारत सरकार &bull; Government of India</span>
          <span className="text-slate-600">|</span>
          <span className="hidden sm:inline text-slate-400">वित्तीय सेवाएँ विभाग &bull; Department of Financial Services</span>
        </div>
        <div className="flex items-center space-x-3">
          <span className="text-slate-400">Accessibility:</span>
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
          <span className="text-slate-600">|</span>
          <span className="text-amber-400 font-semibold text-xs">English</span>
        </div>
      </div>

      {/* Official Identity Banner */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-3.5 flex flex-wrap justify-between items-center gap-4">
        <div className="flex items-center space-x-4">
          {/* Ashoka Lion Capital & Chakra Vector Emblem */}
          <div className="w-14 h-14 flex-shrink-0">
            <svg viewBox="0 0 100 100" className="w-full h-full drop-shadow-sm">
              <circle cx="50" cy="50" r="48" fill="#FFFFFF" stroke="#0A2540" strokeWidth="2.5"/>
              <circle cx="50" cy="50" r="44" fill="#F8FAFC" stroke="#FF9933" strokeWidth="1.2"/>
              <circle cx="50" cy="50" r="28" fill="none" stroke="#003366" strokeWidth="1.8"/>
              <circle cx="50" cy="50" r="4" fill="#003366"/>
              <g stroke="#003366" strokeWidth="1.2">
                <line x1="50" y1="22" x2="50" y2="78"/><line x1="22" y1="50" x2="78" y2="50"/>
                <line x1="30" y1="30" x2="70" y2="70"/><line x1="30" y1="70" x2="70" y2="30"/>
                <line x1="40" y1="24" x2="60" y2="76"/><line x1="60" y1="24" x2="40" y2="76"/>
                <line x1="24" y1="40" x2="76" y2="60"/><line x1="24" y1="60" x2="76" y2="40"/>
              </g>
              <path d="M 28 80 Q 50 72 72 80 L 68 85 Q 50 82 32 85 Z" fill="#138808"/>
              <text x="50" y="93" fontSize="7" fontWeight="bold" fill="#0A2540" textAnchor="middle" fontFamily="sans-serif">सत्यमेव जयते</text>
            </svg>
          </div>
          <div>
            <div className="font-devanagari font-bold text-xs text-slate-700">भारत सरकार &bull; Government of India</div>
            <h1 className="text-lg md:text-xl font-extrabold text-[#0A2540] tracking-tight leading-snug">
              National Cheque Truncation & Forensic Audit Portal
            </h1>
            <p className="text-[11px] font-bold text-slate-500 uppercase tracking-wider">
              भारतीय रिज़र्व बैंक &bull; RESERVE BANK OF INDIA &bull; CTS-2010 CLEARING OPERATIONS
            </p>
          </div>
        </div>

        {/* Verification Status Badges */}
        <div className="flex items-center space-x-2.5">
          <span className="inline-flex items-center px-3 py-1 rounded-md text-xs font-bold bg-blue-50 text-blue-700 border border-blue-200">
            <Landmark className="w-3.5 h-3.5 mr-1.5 text-blue-600" />
            GOV.IN VERIFIED
          </span>
          <span className="inline-flex items-center px-3 py-1 rounded-md text-xs font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
            <ShieldCheck className="w-3.5 h-3.5 mr-1.5 text-emerald-600" />
            CTS-2010 SECURE
          </span>
        </div>
      </div>
    </header>
  );
};
