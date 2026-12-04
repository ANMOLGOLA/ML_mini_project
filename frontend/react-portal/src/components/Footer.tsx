import React from 'react';
import { Info } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="relative bg-[#0B1F3A] text-slate-200 overflow-hidden mt-10 border-t border-[#1A355B]">
      {/* Bottom-right flowing Indian Tricolor Wave Ribbon */}
      <svg
        viewBox="0 0 420 72"
        preserveAspectRatio="none"
        className="pointer-events-none absolute right-0 bottom-0 h-full w-56 sm:w-80 opacity-95"
        aria-hidden="true"
      >
        <path d="M60,72 C170,66 270,40 420,8 L420,28 C280,54 185,72 110,72 Z" fill="#FF9933" />
        <path d="M110,72 C190,72 285,52 420,26 L420,48 C295,66 215,72 150,72 Z" fill="#FFFFFF" />
        <path d="M150,72 C220,72 300,64 420,46 L420,72 Z" fill="#138808" />
      </svg>

      <div className="relative z-10 max-w-[1400px] mx-auto px-4 sm:px-6 lg:px-8 py-4 flex items-center justify-center">
        <div className="flex flex-wrap items-center justify-center gap-2 text-xs sm:text-sm font-medium text-slate-100">
          <Info className="w-4 h-4 text-sky-300 flex-shrink-0" />
          <span className="font-semibold text-white">Decision-Support Only</span>
          <span className="text-slate-400">|</span>
          <span className="text-slate-200">Final decision by a human clearing officer.</span>
        </div>
      </div>
    </footer>
  );
};
