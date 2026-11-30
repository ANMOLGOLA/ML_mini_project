import React, { useState, useEffect } from 'react';
import {
  Upload,
  FileText,
  Download,
  RefreshCw,
  AlertCircle
} from 'lucide-react';
import { ChequeVisualizer } from './ChequeVisualizer';
import { RiskGauge } from './RiskGauge';
import { TriadMatrix } from './TriadMatrix';
import { CropsCarousel } from './CropsCarousel';
import type { SyntheticSample, AuditResponse } from '../types';

interface AuditTerminalProps {
  apiBaseUrl?: string;
  onNavigateToLedger?: () => void;
}

export const AuditTerminal: React.FC<AuditTerminalProps> = ({ apiBaseUrl = '', onNavigateToLedger = () => {} }) => {
  const [layoutKey, setLayoutKey] = useState<string>('layout_cts2010_a');
  const [selectedBank, setSelectedBank] = useState<string>('State Bank of India');
  const [samples, setSamples] = useState<SyntheticSample[]>([]);
  const [selectedSampleStr, setSelectedSampleStr] = useState<string>('');
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [auditResult, setAuditResult] = useState<AuditResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchSamples();
    // Auto-run baseline clean sample so output is visible immediately
    executeScenario('CHK_0001', 'clean', 'layout_cts2010_a');
  }, []);

  const fetchSamples = async () => {
    try {
      const res = await fetch(`${apiBaseUrl}/api/samples`);
      if (res.ok) {
        const data = await res.json();
        setSamples(data.samples || []);
      }
    } catch (err) {
      console.error('Failed to fetch samples:', err);
    }
  };

  const executeScenario = async (sampleId: string, variant: string, layout: string) => {
    setIsProcessing(true);
    setErrorMsg(null);

    try {
      const formData = new FormData();
      formData.append('sample_id', sampleId);
      formData.append('sample_variant', variant);
      formData.append('cheque_id', sampleId);
      formData.append('layout_key', layout);

      const res = await fetch(`${apiBaseUrl}/api/audit`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Audit execution failed');
      }

      const data: AuditResponse = await res.json();
      setAuditResult(data);
    } catch (err: any) {
      setErrorMsg(err.message || 'Audit execution error');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setUploadedFile(file);
      setSelectedSampleStr('');
      processUploadedFile(file);
    }
  };

  const processUploadedFile = async (file: File) => {
    setIsProcessing(true);
    setErrorMsg(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('layout_key', layoutKey);
      formData.append('cheque_id', file.name.replace(/\.[^/.]+$/, ''));

      const res = await fetch(`${apiBaseUrl}/api/audit`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || 'Upload audit failed');
      }

      const data: AuditResponse = await res.json();
      setAuditResult(data);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to process uploaded cheque');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* 1. Terminal Top Control Strip */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-[#FF9933]/15 text-[#FF9933] border border-[#FF9933]/30 uppercase">
                Interactive Forensic Console
              </span>
              <span className="text-xs text-slate-500 font-mono">CTS-2010 v1.0.0</span>
            </div>
            <h1 className="text-2xl font-black text-[#0A2540] mt-1">Live Cheque Audit Terminal</h1>
            <p className="text-xs text-slate-600 mt-0.5">
              Select any pre-labelled synthetic benchmark or drop a custom cheque to run automated 5-stage verification.
            </p>
          </div>

          {/* Bank Template Switcher */}
          <div className="flex items-center space-x-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200">
            {[
              { name: 'State Bank of India', key: 'layout_cts2010_a' },
              { name: 'Punjab National Bank', key: 'layout_cts2010_b' },
              { name: 'HDFC / ICICI Bank', key: 'layout_cts2010_c' },
            ].map((b) => (
              <button
                key={b.name}
                onClick={() => {
                  setSelectedBank(b.name);
                  setLayoutKey(b.key);
                  if (auditResult) {
                    executeScenario(auditResult.cheque_id, 'clean', b.key);
                  }
                }}
                className={`px-3 py-1.5 text-xs font-bold rounded-lg transition ${
                  selectedBank === b.name
                    ? 'bg-white text-[#0A2540] shadow-sm border border-slate-200'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {b.name}
              </button>
            ))}
          </div>
        </div>

        {/* Quick Scenario Pills + Dropdown */}
        <div className="pt-2 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-bold text-slate-500 uppercase mr-1">Quick Scenarios:</span>
            <button
              onClick={() => executeScenario('CHK_0001', 'clean', layoutKey)}
              className="px-3 py-1 rounded-lg text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-300 hover:bg-emerald-100 transition flex items-center gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-emerald-500" />
              Clean Cheque
            </button>
            <button
              onClick={() => executeScenario('CHK_0001', 'tamper_copy_move_patch', layoutKey)}
              className="px-3 py-1 rounded-lg text-xs font-bold bg-red-50 text-red-800 border border-red-300 hover:bg-red-100 transition flex items-center gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-red-500" />
              Copy-Move Patch
            </button>
            <button
              onClick={() => executeScenario('CHK_0001', 'tamper_blur_erasure', layoutKey)}
              className="px-3 py-1 rounded-lg text-xs font-bold bg-amber-50 text-amber-800 border border-amber-300 hover:bg-amber-100 transition flex items-center gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-amber-500" />
              Blur Erasure
            </button>
            <button
              onClick={() => executeScenario('CHK_0002', 'tamper_payee_alteration', layoutKey)}
              className="px-3 py-1 rounded-lg text-xs font-bold bg-red-50 text-red-800 border border-red-300 hover:bg-red-100 transition flex items-center gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-red-500" />
              Amount Mismatch
            </button>
          </div>

          <div className="flex items-center gap-3">
            {/* 300 Synthetic Samples Dropdown */}
            <select
              value={selectedSampleStr}
              onChange={(e) => {
                const val = e.target.value;
                setSelectedSampleStr(val);
                if (val) {
                  const [sId, ...rest] = val.split('_');
                  executeScenario(sId, rest.join('_'), layoutKey);
                }
              }}
              className="bg-slate-50 text-xs font-semibold text-slate-800 px-3 py-1.5 rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-[#0A2540]"
            >
              <option value="">Or Select from 300 Samples...</option>
              {samples.slice(0, 50).map((s) => (
                <option key={`${s.cheque_id}_${s.variant}`} value={`${s.cheque_id}_${s.variant}`}>
                  {s.cheque_id} &bull; {s.variant} {s.is_tampered ? '⚠️' : '✓'}
                </option>
              ))}
            </select>

            {/* Custom Upload Button */}
            <label className="cursor-pointer px-3 py-1.5 rounded-lg text-xs font-bold bg-[#0A2540] hover:bg-[#123B6B] text-white transition flex items-center gap-1.5 shadow-sm">
              <Upload className="w-3.5 h-3.5" />
              <span>{uploadedFile ? uploadedFile.name : 'Upload Custom Cheque'}</span>
              <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
            </label>
          </div>
        </div>
      </div>

      {/* Error Message */}
      {errorMsg && (
        <div className="bg-red-50 border border-red-300 rounded-xl p-4 text-xs font-bold text-red-800 flex items-center gap-2">
          <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {/* Processing Spinner */}
      {isProcessing ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-16 text-center shadow-sm">
          <RefreshCw className="w-10 h-10 text-[#FF9933] animate-spin mx-auto mb-3" />
          <h4 className="text-base font-extrabold text-[#0A2540]">
            Executing 5-Stage Multi-Threaded Forensic Verification...
          </h4>
          <p className="text-xs text-slate-500 mt-1">
            Applying Bilateral Filter &bull; Running EasyOCR &bull; Evaluating Siamese CNN &bull; Computing ELA Heatmap
          </p>
        </div>
      ) : auditResult ? (
        <div className="space-y-6">
          {/* Main Visualizer + Risk Cockpit Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            {/* Left 8 Cols: High-Res Cheque Inspector */}
            <div className="lg:col-span-8">
              <ChequeVisualizer
                originalImage={auditResult.visual_assets.original_cheque}
                heatmapImage={auditResult.visual_assets.heatmap_overlay}
                anomalyScore={auditResult.triad_checks.forensics_check.anomaly_score}
                layoutName={selectedBank}
              />
            </div>

            {/* Right 4 Cols: Banking Risk Cockpit */}
            <div className="lg:col-span-4 space-y-4">
              <RiskGauge
                score={auditResult.risk_assessment.risk_score}
                riskLevel={auditResult.risk_assessment.risk_level}
              />

              {/* Statutory Recommendation Card */}
              <div className="bg-white rounded-xl border border-slate-200 p-4 shadow-sm space-y-3">
                <div className="text-[10px] font-black uppercase text-slate-400 tracking-wider">
                  Statutory Clearing Advisory
                </div>

                <div
                  className={`p-3 rounded-lg border text-xs font-bold leading-relaxed ${
                    auditResult.risk_assessment.risk_score < 30
                      ? 'bg-emerald-50 text-emerald-900 border-emerald-200'
                      : auditResult.risk_assessment.risk_score < 65
                      ? 'bg-amber-50 text-amber-900 border-amber-200'
                      : 'bg-red-50 text-red-900 border-red-200'
                  }`}
                >
                  {auditResult.risk_assessment.recommendation}
                </div>

                {/* Audit Reasons */}
                <div className="space-y-1">
                  <div className="text-[10px] font-black uppercase text-slate-400">Synthesized Findings:</div>
                  <ul className="text-xs text-slate-600 space-y-1 list-disc pl-4">
                    {auditResult.risk_assessment.reasons.map((r, i) => (
                      <li key={i}>{r}</li>
                    ))}
                  </ul>
                </div>

                {/* Action Buttons */}
                <div className="pt-2 border-t border-slate-100 flex flex-col gap-2">
                  <a
                    href={auditResult.pdf_download_url}
                    target="_blank"
                    rel="noreferrer"
                    className="w-full py-2.5 px-4 rounded-lg bg-[#138808] hover:bg-emerald-700 text-white font-bold text-xs flex items-center justify-center gap-2 shadow-sm transition"
                  >
                    <Download className="w-4 h-4" />
                    <span>Download Official Compliance PDF</span>
                  </a>

                  <button
                    onClick={onNavigateToLedger}
                    className="w-full py-2 px-4 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-800 font-bold text-xs flex items-center justify-center gap-2 transition"
                  >
                    <FileText className="w-4 h-4" />
                    <span>View in Clearing Ledger</span>
                  </button>
                </div>
              </div>
            </div>
          </div>

          {/* Triad Cross-Verification Matrix */}
          <TriadMatrix auditResult={auditResult} />

          {/* Extracted Normalized Crops */}
          <CropsCarousel auditResult={auditResult} />
        </div>
      ) : null}
    </div>
  );
};
