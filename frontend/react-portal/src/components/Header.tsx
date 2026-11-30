import React, { useState, useEffect } from 'react';
import { Clock, ShieldCheck, Globe, Lock } from 'lucide-react';

export const Header: React.FC = () => {
  const [sessionSeconds, setSessionSeconds] = useState<number>(892);
  const [lang, setLang] = useState<'EN' | 'HI'>('EN');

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
      {/* 1. National Tricolor Top Stripe */}
      <div className="h-1.5 w-full bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      {/* 2. Official Gov.in Apex Utility Bar */}
      <div className="bg-[#071829] text-slate-300 text-xs px-4 md:px-8 py-1.5 flex justify-between items-center border-b border-slate-800">
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-1.5 font-bold text-white">
            <span className="text-sm">🇮🇳</span>
            <span>भारत सरकार &bull; Government of India</span>
          </div>
          <span className="text-slate-600 hidden sm:inline">|</span>
          <span className="hidden sm:inline text-slate-300 font-medium text-[11px]">
            वित्त मंत्रालय &bull; Ministry of Finance &bull; Reserve Bank of India
          </span>
        </div>

        <div className="flex items-center space-x-4 text-[11px]">
          {/* Quick Gov Links */}
          <div className="hidden lg:flex items-center space-x-3 text-slate-400">
            <a href="https://www.india.gov.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition">
              India.gov.in
            </a>
            <span>&bull;</span>
            <a href="https://www.digitalindia.gov.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition">
              Digital India
            </a>
            <span>&bull;</span>
            <a href="https://www.rbi.org.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition">
              RBI Portal
            </a>
          </div>

          <span className="text-slate-600 hidden lg:inline">|</span>

          {/* Live Session Timer */}
          <div className="flex items-center space-x-1 text-amber-300 font-mono font-bold">
            <Clock className="w-3.5 h-3.5" />
            <span>SESSION: {formatTimer(sessionSeconds)}</span>
          </div>

          <span className="text-slate-600">|</span>

          {/* Bilingual Language Selector */}
          <div className="flex items-center space-x-1 font-bold">
            <Globe className="w-3.5 h-3.5 text-slate-400" />
            <button
              onClick={() => setLang('EN')}
              className={`px-1.5 py-0.5 rounded text-[10px] ${
                lang === 'EN' ? 'bg-[#FF9933] text-slate-950' : 'text-slate-300 hover:text-white'
              }`}
            >
              English
            </button>
            <button
              onClick={() => setLang('HI')}
              className={`px-1.5 py-0.5 rounded text-[10px] ${
                lang === 'HI' ? 'bg-[#FF9933] text-slate-950' : 'text-slate-300 hover:text-white'
              }`}
            >
              हिन्दी
            </button>
          </div>
        </div>
      </div>

      {/* 3. Official Identity Header with Ashoka Lion Capital Emblem & Digital India Badge */}
      <div className="max-w-7xl mx-auto px-4 md:px-8 py-3.5 flex flex-wrap justify-between items-center gap-4">
        <div className="flex items-center space-x-4">
          {/* Official High-Resolution Ashoka Lion Capital Vector Emblem */}
          <div className="w-14 h-14 flex-shrink-0">
            <svg viewBox="0 0 100 100" className="w-full h-full drop-shadow">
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
            <div className="text-[11px] font-semibold text-slate-500 uppercase tracking-wider flex items-center gap-2">
              <span className="font-devanagari text-slate-800 font-bold">भारत सरकार &bull; राष्ट्रीय समाशोधन प्रणाली</span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-emerald-700 font-bold text-[10px]">NPCI GRID LIVE</span>
            </div>
            <h1 className="text-lg sm:text-xl font-bold font-serif text-[#0A2540]">
              National Cheque Truncation & Forensic Audit Portal
            </h1>
            <p className="text-[11px] font-semibold text-slate-600 uppercase tracking-wide">
              Reserve Bank of India &bull; CTS-2010 Clearing & Settlement Operations
            </p>
          </div>
        </div>

        {/* Official Trust Badges & Accreditations */}
        <div className="flex items-center space-x-2.5">
          <div className="hidden sm:flex flex-col items-end text-right">
            <span className="text-[10px] font-mono text-slate-500">GRID: DEL-NORTH-01</span>
            <span className="text-[10px] font-bold text-emerald-700 flex items-center gap-1">
              <Lock className="w-3 h-3 text-emerald-600" /> CERT-In Cleared
            </span>
          </div>

          <span className="inline-flex items-center px-3 py-1.5 rounded-xl text-xs font-bold bg-blue-50 text-blue-800 border border-blue-200">
            <ShieldCheck className="w-4 h-4 mr-1.5 text-blue-600" />
            GOV.IN VERIFIED
          </span>

          <span className="inline-flex items-center px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
            <ShieldCheck className="w-4 h-4 mr-1.5 text-emerald-600" />
            CTS-2010 SECURE
          </span>
        </div>
      </div>
    </header>
  );
};
