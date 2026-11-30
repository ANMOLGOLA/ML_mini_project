import React from 'react';
import { Shield } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-slate-900 text-slate-300 mt-16 border-t border-slate-800">
      {/* Top Tricolor Accent */}
      <div className="h-1 bg-gradient-to-r from-gov-saffron via-white to-gov-green" />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
          {/* Col 1: Government Identity */}
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-full bg-white/10 flex items-center justify-center p-1 border border-white/20">
                <span className="text-xl">🏛️</span>
              </div>
              <div>
                <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider">Government of India</div>
                <div className="text-sm font-bold text-white">National CTS Forensic Division</div>
              </div>
            </div>
            <p className="text-xs text-slate-400 leading-relaxed">
              Automated Cheque Truncation & Forensic Payee Discrepancy Audit Engine for Indian banking operations under
              Reserve Bank of India guidelines.
            </p>
          </div>

          {/* Col 2: Regulatory Links */}
          <div className="space-y-2">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-200">Regulatory Frameworks</div>
            <ul className="text-xs space-y-1.5 text-slate-400">
              <li>
                <span className="hover:text-white transition cursor-default">RBI CTS-2010 Standard Specifications</span>
              </li>
              <li>
                <span className="hover:text-white transition cursor-default">Negotiable Instruments Act, 1881 (Sec 138)</span>
              </li>
              <li>
                <span className="hover:text-white transition cursor-default">NPCI Cheque Clearing Operations Manual</span>
              </li>
              <li>
                <span className="hover:text-white transition cursor-default">Information Technology Act, 2000 (Sec 65B)</span>
              </li>
            </ul>
          </div>

          {/* Col 3: Engine Architecture */}
          <div className="space-y-2">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-200">Engine Modules</div>
            <ul className="text-xs space-y-1.5 text-slate-400">
              <li>OpenCV CLAHE & Bilateral Preprocessing</li>
              <li>Dual OCR + Indian Word/Figure Parser</li>
              <li>PyTorch Siamese Signature Convolutional Net</li>
              <li>Forensics: ELA + Copy-Move + Noise Masking</li>
              <li>Calibrated 0-100 Risk Engine & PDF Audits</li>
            </ul>
          </div>

          {/* Col 4: Important Disclaimers */}
          <div className="space-y-2">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-200 flex items-center gap-1.5">
              <Shield className="w-3.5 h-3.5 text-gov-saffron" /> Statutory Advisory
            </div>
            <p className="text-[11px] text-slate-400 leading-relaxed bg-slate-800/60 p-3 rounded border border-slate-700/60">
              This system is designed strictly as a <strong>decision-support prototype</strong> for banking clearing officers.
              All audit samples used are synthetic CTS-2010 documents containing zero real customer PII.
            </p>
          </div>
        </div>

        {/* Bottom Bar */}
        <div className="mt-8 pt-6 border-t border-slate-800 flex flex-col sm:flex-row items-center justify-between gap-4 text-xs text-slate-400">
          <div>
            &copy; {new Date().getFullYear()} National Cheque Clearing House &bull; Designed for Ministry of Finance & RBI CTS Compliance
          </div>
          <div className="flex items-center gap-4 text-[11px]">
            <span>Secured with CTS-2010 Cryptographic Hash</span>
            <span>&bull;</span>
            <span>NIC Certified Architecture</span>
            <span>&bull;</span>
            <span className="text-gov-green font-semibold">System Status: All Services Operational</span>
          </div>
        </div>
      </div>
    </footer>
  );
};
