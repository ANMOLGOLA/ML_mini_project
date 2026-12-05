import React from 'react';
import { Info } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="relative bg-[#0B1F3A] text-slate-200 overflow-hidden mt-4 border-t border-[#1A355B] pb-[calc(4.5rem+env(safe-area-inset-bottom))] md:pb-0">
      {/* Bottom-right flowing Indian Tricolor Wave Ribbon */}
      <svg
        viewBox="0 0 420 72"
        preserveAspectRatio="none"
        className="pointer-events-none absolute right-0 bottom-0 h-full w-40 sm:w-96 opacity-90"
        aria-hidden="true"
      >
        <path d="M55,72 C175,66 280,38 420,4 L420,25 C285,52 190,72 110,72 Z" fill="#FF9933" />
        <path d="M110,72 C195,72 290,50 420,23 L420,46 C300,66 218,72 152,72 Z" fill="#FFFFFF" />
        <path d="M152,72 C224,72 305,63 420,44 L420,72 Z" fill="#138808" />
      </svg>

      <div className="relative z-10 max-w-[1440px] mx-auto px-4 sm:px-6 lg:px-8 py-3 flex items-center justify-center text-center">
        <div className="flex flex-wrap items-center justify-center gap-x-2 gap-y-1 text-[11px] sm:text-sm font-medium text-slate-100">
          <Info className="w-3.5 h-3.5 sm:w-4 sm:h-4 text-sky-300 flex-shrink-0" />
          <span className="font-semibold text-white">Decision-Support System Only</span>
          <span className="hidden sm:inline text-slate-400">|</span>
          <span className="text-slate-200">Final decision by a human clearing officer.</span>
        </div>
      </div>
    </footer>
  );
};
