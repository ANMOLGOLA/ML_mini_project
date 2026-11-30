import React from 'react';
import { ShieldCheck, Lock, ExternalLink, Phone, Mail, MapPin } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-[#071829] text-slate-300 mt-16 border-t border-slate-800">
      {/* 1. National Tricolor Strip */}
      <div className="h-1 bg-gradient-to-r from-[#FF9933] via-white to-[#138808]" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Col 1: Government of India Identity */}
          <div className="space-y-3">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center border border-white/20 text-xl">
                🏛️
              </div>
              <div>
                <div className="text-xs font-bold text-amber-400 uppercase tracking-widest">
                  भारत सरकार &bull; Gov.in
                </div>
                <div className="text-sm font-black text-white">
                  National CTS Forensic Division
                </div>
              </div>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Official Cheque Truncation & Interbank Settlement Clearing Engine operating under Reserve Bank of India (RBI)
              regulatory directives and NPCI clearing standards.
            </p>
            <div className="flex items-center space-x-2 pt-1 text-xs text-slate-400">
              <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
              <span className="text-emerald-400 font-bold">National Grid Operational</span>
            </div>
          </div>

          {/* Col 2: Apex National Portals */}
          <div className="space-y-2">
            <div className="text-xs font-black uppercase tracking-wider text-slate-200 border-b border-slate-800 pb-1">
              Apex National Portals
            </div>
            <ul className="text-xs space-y-1.5 text-slate-400">
              <li>
                <a href="https://www.india.gov.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition flex items-center gap-1">
                  <span>National Portal of India</span> <ExternalLink className="w-3 h-3 text-slate-600" />
                </a>
              </li>
              <li>
                <a href="https://www.rbi.org.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition flex items-center gap-1">
                  <span>Reserve Bank of India (RBI)</span> <ExternalLink className="w-3 h-3 text-slate-600" />
                </a>
              </li>
              <li>
                <a href="https://www.npci.org.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition flex items-center gap-1">
                  <span>NPCI Cheque Clearing House</span> <ExternalLink className="w-3 h-3 text-slate-600" />
                </a>
              </li>
              <li>
                <a href="https://cybercrime.gov.in" target="_blank" rel="noreferrer" className="hover:text-amber-400 transition flex items-center gap-1">
                  <span>National Cyber Crime Portal</span> <ExternalLink className="w-3 h-3 text-slate-600" />
                </a>
              </li>
            </ul>
          </div>

          {/* Col 3: Statutory Mandates */}
          <div className="space-y-2">
            <div className="text-xs font-black uppercase tracking-wider text-slate-200 border-b border-slate-800 pb-1">
              Statutory Frameworks
            </div>
            <ul className="text-xs space-y-1.5 text-slate-400">
              <li>Negotiable Instruments Act, 1881 (Sec 138)</li>
              <li>Payment & Settlement Systems Act, 2007</li>
              <li>Information Technology Act, 2000 (Sec 65B)</li>
              <li>RBI CTS-2010 Standard Specifications</li>
              <li>Positive Pay System (PPS) Guidelines</li>
            </ul>
          </div>

          {/* Col 4: National Clearing Helpdesk */}
          <div className="space-y-2">
            <div className="text-xs font-black uppercase tracking-wider text-slate-200 border-b border-slate-800 pb-1">
              Clearing Grid Helpdesk
            </div>
            <div className="space-y-2 text-xs text-slate-400">
              <div className="flex items-center space-x-2 text-white font-bold">
                <Phone className="w-3.5 h-3.5 text-amber-400" />
                <span>1800-11-2211 (Toll Free)</span>
              </div>
              <div className="flex items-center space-x-2">
                <Mail className="w-3.5 h-3.5 text-blue-400" />
                <span>cts-clearing@rbi.org.in</span>
              </div>
              <div className="flex items-start space-x-2 text-[11px]">
                <MapPin className="w-3.5 h-3.5 text-slate-500 mt-0.5 flex-shrink-0" />
                <span>National Clearing House, Reserve Bank of India, Shahid Bhagat Singh Road, Mumbai - 400001</span>
              </div>
            </div>
          </div>
        </div>

        {/* Bottom Sovereign Accreditation Bar */}
        <div className="mt-8 pt-6 border-t border-slate-800/80 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-slate-400">
          <div className="text-center md:text-left text-[11px]">
            <div>Website Content Managed by <strong>Department of Financial Services & Reserve Bank of India</strong></div>
            <div className="text-slate-500 mt-0.5">
              Designed, Developed and Hosted by <strong>National Informatics Centre (NIC)</strong> &bull; Ministry of Electronics & IT
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-[11px]">
            <span className="flex items-center gap-1 text-emerald-400 font-bold">
              <ShieldCheck className="w-3.5 h-3.5" /> STQC Audited
            </span>
            <span>&bull;</span>
            <span className="flex items-center gap-1 text-slate-300">
              <Lock className="w-3.5 h-3.5 text-amber-400" /> 256-Bit SHA-2 Trail
            </span>
            <span>&bull;</span>
            <span className="text-slate-400">Last Reviewed: 01 Dec 2026</span>
          </div>
        </div>
      </div>
    </footer>
  );
};
