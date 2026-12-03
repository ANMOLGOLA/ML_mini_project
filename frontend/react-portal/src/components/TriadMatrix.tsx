import React from 'react';
import { DollarSign, PenTool, Flame, CheckCircle2, AlertOctagon, HelpCircle } from 'lucide-react';
import type { AuditResponse } from '../types';

interface TriadMatrixProps {
  auditResult: AuditResponse;
}

export const TriadMatrix: React.FC<TriadMatrixProps> = ({ auditResult }) => {
  const { amount_check, signature_check, forensics_check } = auditResult.triad_checks;

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
      {/* 1. Legal Amount Reconciler */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-col justify-between">
        <div>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <div className="p-2 rounded-lg bg-emerald-50 text-emerald-700">
                <DollarSign className="w-5 h-5" />
              </div>
              <div>
                <h4 className="text-xs font-black uppercase text-[#0A2540]">1. Amount Reconciler</h4>
                <div className="text-[10px] text-slate-500 font-semibold">Indian Word-Figure Parser</div>
              </div>
            </div>
            {amount_check.status === 'MATCH' ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-emerald-100 text-emerald-800 border border-emerald-300">
                <CheckCircle2 className="w-3.5 h-3.5" /> EXACT MATCH
              </span>
            ) : amount_check.status === 'MISMATCH' ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-red-100 text-red-800 border border-red-300">
                <AlertOctagon className="w-3.5 h-3.5" /> MISMATCH
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-amber-100 text-amber-800 border border-amber-300">
                <HelpCircle className="w-3.5 h-3.5" /> INCONCLUSIVE
              </span>
            )}
          </div>

          <div className="space-y-2 py-1">
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">Numeric Value:</span>
              <span className="font-bold text-slate-900">
                {amount_check.numeric_normalized != null
                  ? `₹${amount_check.numeric_normalized.toLocaleString('en-IN')}`
                  : 'N/A'}
              </span>
            </div>
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">Parsed Words:</span>
              <span className="font-bold text-slate-900">
                {amount_check.words_normalized != null
                  ? `₹${amount_check.words_normalized.toLocaleString('en-IN')}`
                  : 'N/A'}
              </span>
            </div>
          </div>
        </div>

        <div className="mt-3 pt-2.5 border-t border-slate-100 text-[11px] font-medium text-slate-600 truncate">
          {amount_check.reason}
        </div>
      </div>

      {/* 2. Biometric Signature Verifier */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-col justify-between">
        <div>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <div className="p-2 rounded-lg bg-purple-50 text-purple-700">
                <PenTool className="w-5 h-5" />
              </div>
              <div>
                <h4 className="text-xs font-black uppercase text-[#0A2540]">2. Signature Biometrics</h4>
                <div className="text-[10px] text-slate-500 font-semibold">Siamese Neural Network</div>
              </div>
            </div>
            {signature_check.status === 'PASS' ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-emerald-100 text-emerald-800 border border-emerald-300">
                <CheckCircle2 className="w-3.5 h-3.5" /> VERIFIED
              </span>
            ) : signature_check.status === 'SUSPICIOUS_DIVERGENCE' ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-red-100 text-red-800 border border-red-300">
                <AlertOctagon className="w-3.5 h-3.5" /> DIVERGENT
              </span>
            ) : signature_check.status === 'UNABLE_TO_DETERMINE' ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-amber-100 text-amber-800 border border-amber-300">
                <HelpCircle className="w-3.5 h-3.5" /> INCONCLUSIVE
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-amber-100 text-amber-800 border border-amber-300">
                <HelpCircle className="w-3.5 h-3.5" /> NO REF SPECIMEN
              </span>
            )}
          </div>

          <div className="space-y-2 py-1">
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">SSIM + ORB Baseline:</span>
              <span className="font-bold text-slate-900">
                {signature_check.status === 'NO_REFERENCE_PROVIDED'
                  ? 'N/A'
                  : `${(signature_check.baseline_score * 100).toFixed(1)}%`}
              </span>
            </div>
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">Trained Siamese CNN:</span>
              <span className="font-bold text-purple-700">
                {signature_check.siamese_score != null
                  ? `${(signature_check.siamese_score * 100).toFixed(1)}%`
                  : 'N/A'}
              </span>
            </div>
          </div>
        </div>

        <div className="mt-3 pt-2.5 border-t border-slate-100 text-[11px] font-medium text-slate-600 truncate">
          {signature_check.reason}
        </div>
      </div>

      {/* 3. Multi-Spectral Image Forensics */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-col justify-between">
        <div>
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-2">
              <div className="p-2 rounded-lg bg-amber-50 text-amber-700">
                <Flame className="w-5 h-5" />
              </div>
              <div>
                <h4 className="text-xs font-black uppercase text-[#0A2540]">3. Image Forensics</h4>
                <div className="text-[10px] text-slate-500 font-semibold">ELA & Copy-Move Clones</div>
              </div>
            </div>
            {forensics_check.anomaly_score < 0.35 ? (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-emerald-100 text-emerald-800 border border-emerald-300">
                <CheckCircle2 className="w-3.5 h-3.5" /> CLEAN
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[11px] font-black bg-red-100 text-red-800 border border-red-300">
                <AlertOctagon className="w-3.5 h-3.5" /> ANOMALY
              </span>
            )}
          </div>

          <div className="space-y-2 py-1">
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">ELA Variance:</span>
              <span className="font-bold text-slate-900">
                {forensics_check.metrics.ela_max_variance.toFixed(1)}
              </span>
            </div>
            <div className="flex justify-between items-center bg-slate-50 p-2 rounded border border-slate-200 text-xs font-mono">
              <span className="text-slate-500 font-sans font-bold text-[11px]">Copy-Move Clones:</span>
              <span className="font-bold text-slate-900">
                {forensics_check.metrics.copy_move_matches} matches
              </span>
            </div>
          </div>
        </div>

        <div className="mt-3 pt-2.5 border-t border-slate-100 text-[11px] font-medium text-slate-600 truncate">
          {forensics_check.summary}
        </div>
      </div>
    </div>
  );
};
