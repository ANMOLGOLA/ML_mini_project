import React, { useState, useEffect } from 'react';
import {
  Shield,
  Upload,
  Download,
  Building2,
  Clock,
  Sparkles,
  RefreshCw
} from 'lucide-react';
import { RiskGauge } from './RiskGauge';
import { ChequeVisualizer } from './ChequeVisualizer';
import { TriadMatrix } from './TriadMatrix';
import { CropsCarousel } from './CropsCarousel';
import { VisualPipeline } from './VisualPipeline';
import { LiveLedgerFeed } from './LiveLedgerFeed';
import { SecurityHolograms } from './SecurityHolograms';
import type { AuditResponse, SyntheticSample } from '../types';

interface LandingPageProps {
  onLaunchTerminal?: () => void;
  onNavigateToLedger?: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({ onLaunchTerminal, onNavigateToLedger }) => {
  const [selectedBank, setSelectedBank] = useState<string>('State Bank of India');
  const [layoutKey, setLayoutKey] = useState<string>('layout_cts2010_a');
  const [samples, setSamples] = useState<SyntheticSample[]>([]);
  const [activeSampleId, setActiveSampleId] = useState<string>('CHK_0001');
  const [activeVariant, setActiveVariant] = useState<string>('clean');
  const [isAuditing, setIsAuditing] = useState<boolean>(false);
  const [auditResult, setAuditResult] = useState<AuditResponse | null>(null);
  const [timeStr, setTimeStr] = useState<string>('');

  // Update live clock
  useEffect(() => {
    const updateTime = () => {
      const now = new Date();
      setTimeStr(
        now.toLocaleTimeString('en-IN', { hour12: false }) + ' IST'
      );
    };
    updateTime();
    const timer = setInterval(updateTime, 1000);
    return () => clearInterval(timer);
  }, []);

  // Fetch samples list on mount
  useEffect(() => {
    const fetchSamples = async () => {
      try {
        const res = await fetch('/api/samples');
        if (res.ok) {
          const data = await res.json();
          setSamples(data.samples || []);
        }
      } catch (e) {
        console.error('Failed to load samples:', e);
      }
    };
    fetchSamples();
  }, []);

  // Auto-run baseline sample CHK_0001 on mount so output is immediately visible!
  useEffect(() => {
    runAuditScenario('CHK_0001', 'clean', 'layout_cts2010_a');
  }, []);

  const runAuditScenario = async (sampleId: string, variant: string, layout: string) => {
    setActiveSampleId(sampleId);
    setActiveVariant(variant);
    setLayoutKey(layout);
    setIsAuditing(true);

    try {
      const formData = new FormData();
      formData.append('sample_id', sampleId);
      formData.append('sample_variant', variant);
      formData.append('layout_key', layout);

      const res = await fetch('/api/audit', {
        method: 'POST',
        body: formData,
      });

      if (res.ok) {
        const data: AuditResponse = await res.json();
        setAuditResult(data);
      }
    } catch (err) {
      console.error('Audit execution failed:', err);
    } finally {
      setIsAuditing(false);
    }
  };

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (!e.target.files || e.target.files.length === 0) return;
    const file = e.target.files[0];
    setIsAuditing(true);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('layout_key', layoutKey);

      const res = await fetch('/api/audit', {
        method: 'POST',
        body: formData,
      });

      if (res.ok) {
        const data: AuditResponse = await res.json();
        setAuditResult(data);
        setActiveSampleId('CUSTOM_UPLOAD');
        setActiveVariant('custom');
      }
    } catch (err) {
      console.error('Upload audit failed:', err);
    } finally {
      setIsAuditing(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* 1. Bank Officer Command & Status Bar */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 shadow-sm flex flex-wrap items-center justify-between gap-4">
        {/* Left: Active Clearing Officer & Bank */}
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-[#0A2540] text-white flex items-center justify-center font-bold shadow-sm">
            <Building2 className="w-5 h-5 text-amber-400" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-xs font-black uppercase text-[#0A2540]">
                National Cheque Truncation Grid
              </span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              <span className="text-[10px] font-bold text-emerald-700 uppercase">Live Session</span>
            </div>
            <div className="text-xs text-slate-500 font-semibold">
              Officer: <span className="text-slate-900 font-mono font-bold">RBI-CTS-8492</span> &bull; Grid: <span className="text-slate-900 font-bold">New Delhi Hub (North)</span>
            </div>
          </div>
        </div>

        {/* Center: Bank Template Switcher */}
        <div className="flex items-center space-x-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200">
          {[
            { name: 'State Bank of India', key: 'layout_cts2010_a' },
            { name: 'Punjab National Bank', key: 'layout_cts2010_b' },
            { name: 'HDFC / ICICI Bank', key: 'layout_cts2010_c' },
          ].map((bank) => (
            <button
              key={bank.name}
              onClick={() => {
                setSelectedBank(bank.name);
                setLayoutKey(bank.key);
                runAuditScenario(activeSampleId, activeVariant, bank.key);
              }}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all ${
                selectedBank === bank.name
                  ? 'bg-white text-[#0A2540] shadow-sm border border-slate-200/80'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {bank.name}
            </button>
          ))}
        </div>

        {/* Right: Live IST Clock & Cryptographic Status */}
        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1.5 font-mono font-bold text-slate-700 bg-slate-50 px-3 py-1.5 rounded-lg border border-slate-200">
            <Clock className="w-3.5 h-3.5 text-blue-600" />
            <span>{timeStr || '12:00:00 IST'}</span>
          </div>
          <span className="px-2.5 py-1 rounded-lg text-[10px] font-black uppercase tracking-wider bg-emerald-50 text-emerald-800 border border-emerald-200 flex items-center gap-1">
            <Shield className="w-3 h-3 text-emerald-600" /> 256-Bit SHA-2
          </span>
        </div>
      </div>

      {/* 2. Interactive Instant Test Presets Bar */}
      <div className="bg-gradient-to-r from-[#0A2540] via-[#103A60] to-[#0A2540] rounded-2xl p-4 text-white shadow-md border border-slate-700/60 flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center space-x-2">
          <Sparkles className="w-5 h-5 text-amber-400" />
          <div>
            <div className="text-xs font-extrabold uppercase tracking-wide text-amber-300">
              Instant Forensic Scenarios
            </div>
            <div className="text-[11px] text-slate-300">
              Click any scenario to audit and inspect live visual outputs:
            </div>
          </div>
        </div>

        {/* Quick Scenario Pills */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => runAuditScenario('CHK_0001', 'clean', layoutKey)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeSampleId === 'CHK_0001' && activeVariant === 'clean'
                ? 'bg-emerald-500 text-slate-950 shadow-md font-extrabold'
                : 'bg-white/10 hover:bg-white/20 text-white border border-white/20'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-400" />
            Clean Verified Cheque
          </button>

          <button
            onClick={() => runAuditScenario('CHK_0001', 'tamper_copy_move_patch', layoutKey)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeVariant === 'tamper_copy_move_patch'
                ? 'bg-red-500 text-white shadow-md font-extrabold'
                : 'bg-white/10 hover:bg-white/20 text-white border border-white/20'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-red-400" />
            Copy-Move Patch Forgery
          </button>

          <button
            onClick={() => runAuditScenario('CHK_0001', 'tamper_blur_erasure', layoutKey)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeVariant === 'tamper_blur_erasure'
                ? 'bg-amber-400 text-slate-950 shadow-md font-extrabold'
                : 'bg-white/10 hover:bg-white/20 text-white border border-white/20'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-amber-400" />
            Chemical Erasure Blur
          </button>

          <button
            onClick={() => runAuditScenario('CHK_0002', 'tamper_payee_alteration', layoutKey)}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              activeVariant === 'tamper_payee_alteration'
                ? 'bg-red-500 text-white shadow-md font-extrabold'
                : 'bg-white/10 hover:bg-white/20 text-white border border-white/20'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-red-400" />
            Payee / Amount Mismatch
          </button>

          {/* 300 Synthetic Samples Dropdown */}
          <select
            value={`${activeSampleId}_${activeVariant}`}
            onChange={(e) => {
              const val = e.target.value;
              const [sId, ...rest] = val.split('_');
              const sVariant = rest.join('_');
              runAuditScenario(sId, sVariant, layoutKey);
            }}
            className="bg-slate-800 text-xs font-semibold text-white px-2.5 py-1.5 rounded-lg border border-slate-600 focus:outline-none focus:ring-1 focus:ring-[#FF9933]"
          >
            <option value="" disabled>Or Pick Sample ({samples.length})...</option>
            {samples.slice(0, 30).map((s) => (
              <option key={`${s.cheque_id}_${s.variant}`} value={`${s.cheque_id}_${s.variant}`}>
                {s.cheque_id} &bull; {s.variant} {s.is_tampered ? '⚠️' : '✓'}
              </option>
            ))}
          </select>

          {/* Custom File Upload Button */}
          <label className="cursor-pointer px-3 py-1.5 rounded-lg text-xs font-bold bg-[#FF9933] hover:bg-amber-400 text-slate-950 transition flex items-center gap-1.5 shadow-sm">
            <Upload className="w-3.5 h-3.5" />
            Upload Custom
            <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
          </label>

          {onLaunchTerminal && (
            <button
              onClick={onLaunchTerminal}
              className="px-3 py-1.5 rounded-lg text-xs font-bold bg-white/10 hover:bg-white/20 text-slate-200 border border-white/20 transition"
              title="Switch to detailed terminal"
            >
              Advanced Mode &rarr;
            </button>
          )}
        </div>
      </div>

      {/* 3. Master Visual Output Studio (Cheque + Cockpit) */}
      {isAuditing ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center shadow-sm">
          <RefreshCw className="w-10 h-10 text-[#FF9933] animate-spin mx-auto mb-3" />
          <h4 className="text-base font-extrabold text-[#0A2540]">
            Executing 5-Stage Multi-Threaded Forensic Audit...
          </h4>
          <p className="text-xs text-slate-500 mt-1">
            Running Bilateral CLAHE &bull; EasyOCR Field Slicing &bull; Siamese Signature Net &bull; ELA Anomaly Heatmap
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
              {/* Dynamic Speedometer Gauge */}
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

                {/* Micro Decision Metrics */}
                <div className="grid grid-cols-2 gap-2 text-xs">
                  <div className="bg-slate-50 p-2 rounded border border-slate-200">
                    <div className="text-[10px] text-slate-500 uppercase font-semibold">Cheque ID</div>
                    <div className="font-mono font-bold text-slate-900 truncate">
                      {auditResult.cheque_id}
                    </div>
                  </div>
                  <div className="bg-slate-50 p-2 rounded border border-slate-200">
                    <div className="text-[10px] text-slate-500 uppercase font-semibold">Audit Record</div>
                    <div className="font-mono font-bold text-blue-700">
                      #{auditResult.record_id}
                    </div>
                  </div>
                </div>

                {/* Primary Action Button */}
                <a
                  href={auditResult.pdf_download_url}
                  target="_blank"
                  rel="noreferrer"
                  className="w-full py-2.5 px-4 rounded-lg bg-[#138808] hover:bg-emerald-700 text-white font-bold text-xs flex items-center justify-center gap-2 shadow-sm transition"
                >
                  <Download className="w-4 h-4" />
                  <span>Download Compliance PDF Report</span>
                </a>
              </div>
            </div>
          </div>

          {/* Triad Matrix (Amount, Signature, Forensics) */}
          <TriadMatrix auditResult={auditResult} />

          {/* Normalized OCR Crops Carousel */}
          <CropsCarousel auditResult={auditResult} />
        </div>
      ) : null}

      {/* 4. Visual Pipeline Flowchart */}
      <VisualPipeline />

      {/* 5. Live CTS Settlement Ledger Feed */}
      <LiveLedgerFeed onViewAllLedger={onNavigateToLedger} />

      {/* 6. CTS-2010 Security Holograms Showcase */}
      <SecurityHolograms />
    </div>
  );
};
