import React, { useState, useEffect } from 'react';
import { Upload, Shield, FileText, Download, RotateCcw, Layers } from 'lucide-react';
import type { SyntheticSample, AuditResponse } from '../types';

interface AuditTerminalProps {
  apiBaseUrl?: string;
  onNavigateToLedger?: () => void;
}

export const AuditTerminal: React.FC<AuditTerminalProps> = ({ apiBaseUrl = '', onNavigateToLedger = () => {} }) => {
  const [layoutKey, setLayoutKey] = useState<string>('layout_cts2010_a');
  const [samples, setSamples] = useState<SyntheticSample[]>([]);
  const [selectedSampleStr, setSelectedSampleStr] = useState<string>('');
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [auditResult, setAuditResult] = useState<AuditResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  useEffect(() => {
    fetchSamples();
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

  const handleFileDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      setUploadedFile(e.dataTransfer.files[0]);
      setSelectedSampleStr('');
    }
  };

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setUploadedFile(e.target.files[0]);
      setSelectedSampleStr('');
    }
  };

  const handleSampleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const val = e.target.value;
    setSelectedSampleStr(val);
    if (val) {
      const parsed = JSON.parse(val);
      setLayoutKey(parsed.layout || 'layout_cts2010_a');
      setUploadedFile(null);
    }
  };

  const executeAudit = async () => {
    if (!uploadedFile && !selectedSampleStr) {
      alert('Please select a synthetic test sample or upload a cheque image.');
      return;
    }

    setIsProcessing(true);
    setErrorMsg(null);
    setAuditResult(null);

    const formData = new FormData();
    formData.append('layout_key', layoutKey);

    if (uploadedFile) {
      formData.append('file', uploadedFile);
      formData.append('cheque_id', uploadedFile.name.replace(/\.[^/.]+$/, ''));
    } else {
      const parsed = JSON.parse(selectedSampleStr);
      formData.append('sample_id', parsed.cheque_id);
      formData.append('sample_variant', parsed.variant);
      formData.append('cheque_id', parsed.cheque_id);
    }

    try {
      const res = await fetch(`${apiBaseUrl}/api/audit`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.message || 'Audit execution failed.');
      }

      const data: AuditResponse = await res.json();
      setAuditResult(data);
    } catch (err: any) {
      setErrorMsg(err.message || 'Unable to connect to audit backend.');
    } finally {
      setIsProcessing(false);
    }
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Statutory Legal Disclaimer Notice */}
      <div className="bg-emerald-50 border-l-4 border-emerald-600 p-4 rounded-r-lg text-emerald-900 text-xs md:text-sm flex items-start space-x-3">
        <Shield className="w-5 h-5 text-emerald-700 flex-shrink-0 mt-0.5" />
        <div>
          <strong className="font-bold">BANKING CLEARING OFFICER NOTICE:</strong> This terminal functions strictly as an explainable decision-support tool under RBI CTS regulations.
          It isolates anomalies and provides review indicators; it <strong>NEVER</strong> unilaterally authorizes or rejects payment.
          Inconclusive or low-confidence entries are explicitly marked as <code className="bg-emerald-100 px-1.5 py-0.5 rounded text-emerald-800 font-bold">UNABLE TO DETERMINE</code>.
        </div>
      </div>

      {/* Terminal Workspace Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left Column: Ingestion Controls */}
        <div className="lg:col-span-4 bg-white border border-slate-200 rounded-xl p-5 shadow-sm space-y-5">
          <div className="border-b border-slate-100 pb-3">
            <h3 className="font-bold text-sm text-[#0A2540] uppercase tracking-wider">Cheque Ingestion Controls</h3>
            <p className="text-xs text-slate-500">Select template and input image source</p>
          </div>

          {/* Template Selector */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase mb-1.5">Bank Cheque Template</label>
            <select
              value={layoutKey}
              onChange={(e) => setLayoutKey(e.target.value)}
              className="w-full text-xs font-medium bg-slate-50 border border-slate-300 rounded-lg p-2.5 text-slate-800 focus:ring-2 focus:ring-blue-500 outline-none"
            >
              <option value="layout_cts2010_a">Template A &bull; State Bank / Public Bank Style</option>
              <option value="layout_cts2010_b">Template B &bull; HDFC / Private Bank Style</option>
            </select>
          </div>

          {/* Synthetic Samples Dropdown */}
          <div>
            <label className="block text-xs font-bold text-slate-700 uppercase mb-1.5">Pre-Generated CTS Test Dataset</label>
            <select
              value={selectedSampleStr}
              onChange={handleSampleChange}
              className="w-full text-xs font-medium bg-slate-50 border border-slate-300 rounded-lg p-2.5 text-slate-800 focus:ring-2 focus:ring-blue-500 outline-none"
            >
              <option value="">-- Choose from 300 Synthetic Cheques --</option>
              {samples.slice(0, 45).map((s) => (
                <option key={`${s.cheque_id}_${s.variant}`} value={JSON.stringify(s)}>
                  {s.cheque_id} &bull; [{s.variant.toUpperCase()}] &bull; {s.split.toUpperCase()}
                </option>
              ))}
            </select>
          </div>

          <div className="relative flex py-1 items-center">
            <div className="flex-grow border-t border-slate-200" />
            <span className="flex-shrink mx-3 text-[11px] font-bold text-slate-400 uppercase">OR Upload Scan</span>
            <div className="flex-grow border-t border-slate-200" />
          </div>

          {/* Drag & Drop File Upload */}
          <div
            onDragOver={(e) => e.preventDefault()}
            onDrop={handleFileDrop}
            onClick={() => document.getElementById('cheque-file-input')?.click()}
            className="border-2 border-dashed border-slate-300 hover:border-blue-500 bg-slate-50 hover:bg-blue-50/40 rounded-xl p-5 text-center cursor-pointer transition-colors"
          >
            <input
              id="cheque-file-input"
              type="file"
              accept="image/png,image/jpeg"
              onChange={handleFileInput}
              className="hidden"
            />
            <Upload className="w-8 h-8 text-blue-600 mx-auto mb-2" />
            <div className="text-xs font-bold text-slate-700">Click to upload or drag & drop</div>
            <div className="text-[11px] text-slate-500">PNG or JPG (Min 600x250)</div>
            {uploadedFile && (
              <div className="mt-2 text-xs font-bold text-blue-700 bg-blue-100/70 py-1 px-2 rounded">
                Selected: {uploadedFile.name}
              </div>
            )}
          </div>

          {/* Audit Button */}
          <button
            onClick={executeAudit}
            disabled={isProcessing}
            className={`w-full py-3.5 px-4 rounded-lg font-bold text-sm text-white shadow-md transition-all flex items-center justify-center space-x-2 ${
              isProcessing
                ? 'bg-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-[#0A2540] to-[#003366] hover:from-[#003366] hover:to-[#0284C7]'
            }`}
          >
            {isProcessing ? (
              <>
                <RotateCcw className="w-4 h-4 animate-spin mr-2" />
                <span>Running Multi-Spectral Audit...</span>
              </>
            ) : (
              <>
                <Shield className="w-4 h-4 text-amber-400" />
                <span>Execute Forensic Audit</span>
              </>
            )}
          </button>
        </div>

        {/* Right Column: Audit Results & Anomaly Heatmaps */}
        <div className="lg:col-span-8 bg-white border border-slate-200 rounded-xl p-6 shadow-sm min-h-[500px]">
          {errorMsg && (
            <div className="p-4 bg-red-50 border-l-4 border-red-600 text-red-800 rounded-r text-xs font-semibold mb-4">
              {errorMsg}
            </div>
          )}

          {!auditResult && !isProcessing && (
            <div className="text-center py-24 text-slate-400 space-y-3">
              <div className="w-16 h-16 mx-auto rounded-full bg-slate-100 flex items-center justify-center text-slate-400">
                <FileText className="w-8 h-8" />
              </div>
              <h4 className="text-base font-bold text-slate-700">Audit Terminal Standby</h4>
              <p className="text-xs text-slate-500 max-w-sm mx-auto">
                Select a CTS synthetic sample or upload a scanned cheque on the left panel, then click <strong>Execute Forensic Audit</strong>.
              </p>
            </div>
          )}

          {isProcessing && (
            <div className="text-center py-24 space-y-4">
              <div className="w-16 h-16 mx-auto rounded-full bg-blue-50 text-blue-600 flex items-center justify-center animate-pulse">
                <RotateCcw className="w-8 h-8 animate-spin" />
              </div>
              <h4 className="text-base font-bold text-[#0A2540]">Running Autonomous Forensic Pipeline</h4>
              <p className="text-xs text-slate-500">
                Deskewing &bull; Layout OCR &bull; Words Parsing &bull; Siamese Biometrics &bull; Error Level Analysis
              </p>
            </div>
          )}

          {auditResult && !isProcessing && (
            <div className="space-y-6">
              {/* Header Info */}
              <div className="flex flex-wrap justify-between items-center pb-4 border-b border-slate-100 gap-2">
                <div>
                  <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">Screening Record</span>
                  <h3 className="text-xl font-extrabold text-[#0A2540]">{auditResult.cheque_id}</h3>
                </div>
                <div className="flex space-x-2">
                  <span className="px-2.5 py-1 rounded bg-slate-100 text-slate-700 text-xs font-bold border border-slate-200">
                    Template: {auditResult.layout_used === 'layout_cts2010_a' ? 'Template A (SBI)' : 'Template B (HDFC)'}
                  </span>
                  <span className="px-2.5 py-1 rounded bg-blue-50 text-blue-700 text-xs font-bold border border-blue-200">
                    Deskew: {auditResult.preprocessing.skew_angle.toFixed(2)}°
                  </span>
                </div>
              </div>

              {/* Layout Crops Grid */}
              <div>
                <h4 className="text-xs font-extrabold text-slate-500 uppercase tracking-wider mb-2.5">
                  Extracted Field Crops & OCR Confidence
                </h4>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  {/* Payee */}
                  <div className="border border-slate-200 rounded-lg p-2.5 bg-slate-50/60">
                    <div className="text-[10px] font-bold text-slate-500 uppercase mb-1">Payee Name</div>
                    <div className="h-16 bg-white border border-slate-200 rounded flex items-center justify-center overflow-hidden mb-2">
                      {auditResult.visual_assets.crops.payee ? (
                        <img src={auditResult.visual_assets.crops.payee} alt="Payee" className="max-h-full max-w-full object-contain" />
                      ) : (
                        <span className="text-[11px] text-slate-400">Crop N/A</span>
                      )}
                    </div>
                    <div className="text-xs font-bold text-slate-900 truncate">{auditResult.fields.payee.text || 'Not detected'}</div>
                    <div className="text-[10px] text-slate-500">Conf: {auditResult.fields.payee.confidence.toFixed(2)}</div>
                  </div>

                  {/* Numbers */}
                  <div className="border border-slate-200 rounded-lg p-2.5 bg-slate-50/60">
                    <div className="text-[10px] font-bold text-slate-500 uppercase mb-1">Amount in Figures</div>
                    <div className="h-16 bg-white border border-slate-200 rounded flex items-center justify-center overflow-hidden mb-2">
                      {auditResult.visual_assets.crops.amount_numbers ? (
                        <img src={auditResult.visual_assets.crops.amount_numbers} alt="Figures" className="max-h-full max-w-full object-contain" />
                      ) : (
                        <span className="text-[11px] text-slate-400">Crop N/A</span>
                      )}
                    </div>
                    <div className="text-xs font-bold text-slate-900 truncate">{auditResult.fields.amount_numbers.text || 'Not detected'}</div>
                    <div className="text-[10px] text-slate-500">Conf: {auditResult.fields.amount_numbers.confidence.toFixed(2)}</div>
                  </div>

                  {/* Words */}
                  <div className="border border-slate-200 rounded-lg p-2.5 bg-slate-50/60">
                    <div className="text-[10px] font-bold text-slate-500 uppercase mb-1">Amount in Legal Words</div>
                    <div className="h-16 bg-white border border-slate-200 rounded flex items-center justify-center overflow-hidden mb-2">
                      {auditResult.visual_assets.crops.amount_words ? (
                        <img src={auditResult.visual_assets.crops.amount_words} alt="Words" className="max-h-full max-w-full object-contain" />
                      ) : (
                        <span className="text-[11px] text-slate-400">Crop N/A</span>
                      )}
                    </div>
                    <div className="text-xs font-bold text-slate-900 truncate">{auditResult.fields.amount_words.text || 'Not detected'}</div>
                    <div className="text-[10px] text-slate-500">Conf: {auditResult.fields.amount_words.confidence.toFixed(2)}</div>
                  </div>

                  {/* Signature */}
                  <div className="border border-slate-200 rounded-lg p-2.5 bg-slate-50/60">
                    <div className="text-[10px] font-bold text-slate-500 uppercase mb-1">Cheque Signature</div>
                    <div className="h-16 bg-white border border-slate-200 rounded flex items-center justify-center overflow-hidden mb-2">
                      {auditResult.visual_assets.crops.signature ? (
                        <img src={auditResult.visual_assets.crops.signature} alt="Signature" className="max-h-full max-w-full object-contain" />
                      ) : (
                        <span className="text-[11px] text-slate-400">Crop N/A</span>
                      )}
                    </div>
                    <div className="text-xs font-bold text-slate-900">Isolated Ink Crop</div>
                    <div className="text-[10px] text-slate-500">Normalized 128x256</div>
                  </div>
                </div>
              </div>

              {/* Triad Verification Modules */}
              <div>
                <h4 className="text-xs font-extrabold text-slate-500 uppercase tracking-wider mb-2.5">
                  Triad Autonomous Verification Findings
                </h4>
                <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                  {/* Amount Check */}
                  <div className="border border-slate-200 rounded-lg p-3.5 bg-white">
                    <div className="text-xs font-bold text-slate-500 mb-1">1. Amount Discrepancy</div>
                    {auditResult.triad_checks.amount_check.status === 'MATCH' && (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-emerald-100 text-emerald-800 mb-2">
                        MATCH (Strict Equality)
                      </span>
                    )}
                    {auditResult.triad_checks.amount_check.status === 'MISMATCH' && (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-red-100 text-red-800 mb-2">
                        CRITICAL MISMATCH
                      </span>
                    )}
                    {auditResult.triad_checks.amount_check.status === 'UNABLE_TO_DETERMINE' && (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-amber-100 text-amber-800 mb-2">
                        UNABLE TO DETERMINE
                      </span>
                    )}
                    <p className="text-xs text-slate-700 leading-relaxed mb-2">{auditResult.triad_checks.amount_check.reason}</p>
                    {auditResult.triad_checks.amount_check.numeric_normalized !== undefined && (
                      <div className="text-[11px] text-slate-500 font-medium">
                        Figures: ₹ {auditResult.triad_checks.amount_check.numeric_normalized.toLocaleString('en-IN')}
                      </div>
                    )}
                  </div>

                  {/* Signature Check */}
                  <div className="border border-slate-200 rounded-lg p-3.5 bg-white">
                    <div className="text-xs font-bold text-slate-500 mb-1">2. Signature Biometrics</div>
                    {auditResult.triad_checks.signature_check.status === 'PASS' ? (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-emerald-100 text-emerald-800 mb-2">
                        VERIFIED ({auditResult.triad_checks.signature_check.similarity_score.toFixed(2)})
                      </span>
                    ) : (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-red-100 text-red-800 mb-2">
                        DIVERGENCE ({auditResult.triad_checks.signature_check.similarity_score.toFixed(2)})
                      </span>
                    )}
                    <div className="w-full bg-slate-100 rounded-full h-2 mb-2">
                      <div
                        className={`h-2 rounded-full ${auditResult.triad_checks.signature_check.status === 'PASS' ? 'bg-emerald-500' : 'bg-red-500'}`}
                        style={{ width: `${Math.min(100, auditResult.triad_checks.signature_check.similarity_score * 100)}%` }}
                      />
                    </div>
                    <p className="text-xs text-slate-700 leading-relaxed mb-1">{auditResult.triad_checks.signature_check.reason}</p>
                    <div className="text-[11px] text-slate-500">
                      Baseline SSIM: {auditResult.triad_checks.signature_check.baseline_score.toFixed(2)} &bull; Siamese CNN:{' '}
                      {auditResult.triad_checks.signature_check.siamese_score?.toFixed(2) || 'N/A'}
                    </div>
                  </div>

                  {/* Forensics Check */}
                  <div className="border border-slate-200 rounded-lg p-3.5 bg-white">
                    <div className="text-xs font-bold text-slate-500 mb-1">3. Image Forensics</div>
                    {auditResult.triad_checks.forensics_check.anomaly_score < 0.35 ? (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-emerald-100 text-emerald-800 mb-2">
                        CLEAN PATTERNS ({auditResult.triad_checks.forensics_check.anomaly_score.toFixed(2)})
                      </span>
                    ) : (
                      <span className="inline-block px-2.5 py-1 rounded text-xs font-extrabold bg-red-100 text-red-800 mb-2">
                        ANOMALIES DETECTED ({auditResult.triad_checks.forensics_check.anomaly_score.toFixed(2)})
                      </span>
                    )}
                    <p className="text-xs text-slate-700 leading-relaxed mb-2">{auditResult.triad_checks.forensics_check.summary}</p>
                    <div className="text-[11px] text-slate-500">
                      ELA Variance: {auditResult.triad_checks.forensics_check.metrics.ela_max_variance.toFixed(1)} &bull; Clones:{' '}
                      {auditResult.triad_checks.forensics_check.metrics.copy_move_matches}
                    </div>
                  </div>
                </div>
              </div>

              {/* Multi-Spectral Heatmap Visualizer */}
              <div className="border border-slate-200 rounded-xl p-4 bg-slate-50/70">
                <div className="flex flex-wrap justify-between items-center mb-3">
                  <div className="flex items-center space-x-2">
                    <Layers className="w-4 h-4 text-blue-600" />
                    <h4 className="text-xs font-extrabold text-slate-700 uppercase tracking-wider">
                      Multi-Spectral Anomaly Heatmap Visualizer
                    </h4>
                  </div>
                  {/* Color Legend */}
                  <div className="flex items-center space-x-3 text-[11px] font-semibold text-slate-600">
                    <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-blue-600 mr-1" /> Clean Paper</span>
                    <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-amber-400 mr-1" /> Noise Grain</span>
                    <span className="flex items-center"><span className="w-3 h-3 rounded-full bg-red-600 mr-1" /> Tamper Hotspot</span>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <div className="text-[11px] font-bold text-slate-500 uppercase mb-1">Preprocessed Cheque</div>
                    <div className="border border-slate-200 rounded-lg overflow-hidden bg-white">
                      <img src={auditResult.visual_assets.original_cheque} alt="Cheque" className="w-full h-auto block" />
                    </div>
                  </div>
                  <div>
                    <div className="text-[11px] font-bold text-slate-500 uppercase mb-1">Forensic Anomaly Overlay (Red Hotspots)</div>
                    <div className="border border-slate-200 rounded-lg overflow-hidden bg-white">
                      <img src={auditResult.visual_assets.heatmap_overlay} alt="Heatmap" className="w-full h-auto block" />
                    </div>
                  </div>
                </div>
              </div>

              {/* Risk Assessment Summary Card */}
              {(() => {
                const score = auditResult.risk_assessment.risk_score;
                const level = auditResult.risk_assessment.risk_level;
                const isLow = level.includes('LOW');
                const isMed = level.includes('MEDIUM');
                const colorClass = isLow ? 'text-emerald-700 border-emerald-500' : isMed ? 'text-amber-700 border-amber-500' : 'text-red-700 border-red-500';
                const bgClass = isLow ? 'bg-emerald-50 text-emerald-800' : isMed ? 'bg-amber-50 text-amber-800' : 'bg-red-50 text-red-800';

                return (
                  <div className={`border-2 rounded-xl p-5 bg-white grid grid-cols-1 sm:grid-cols-12 gap-5 items-center ${colorClass}`}>
                    <div className="sm:col-span-4 text-center border-b sm:border-b-0 sm:border-r border-slate-200 pb-4 sm:pb-0 sm:pr-4">
                      <div className="text-[11px] font-bold text-slate-400 uppercase tracking-wider">National Risk Index</div>
                      <div className="text-5xl font-black my-1">{score} <span className="text-xl text-slate-400">/ 100</span></div>
                      <span className={`inline-block px-3 py-1 rounded-md text-xs font-black ${bgClass}`}>{level}</span>
                    </div>

                    <div className="sm:col-span-8 space-y-2">
                      <div className="text-xs font-bold text-slate-800">Auditor Recommended Action:</div>
                      <p className="text-xs text-slate-600 bg-slate-50 p-2.5 rounded border border-slate-200 font-medium">
                        {auditResult.risk_assessment.recommendation}
                      </p>

                      <div className="text-xs font-bold text-slate-800 pt-1">Synthesized Audit Reasons:</div>
                      <ul className="text-xs text-slate-600 space-y-1 list-disc pl-4">
                        {auditResult.risk_assessment.reasons.map((r, i) => (
                          <li key={i}>{r}</li>
                        ))}
                      </ul>

                      {auditResult.risk_assessment.missing_checks.length > 0 && (
                        <div className="pt-2">
                          <div className="text-xs font-bold text-amber-800">Unresolved / Missing Checks (Abstained from clearing):</div>
                          <ul className="text-xs text-amber-700 space-y-1 list-disc pl-4">
                            {auditResult.risk_assessment.missing_checks.map((m, i) => (
                              <li key={i}>{m}</li>
                            ))}
                          </ul>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })()}

              {/* Action Toolbar */}
              <div className="flex flex-wrap justify-end gap-3 pt-2">
                <button
                  type="button"
                  onClick={onNavigateToLedger}
                  className="inline-flex items-center space-x-2 bg-slate-800 hover:bg-slate-900 text-white font-bold text-xs py-3 px-5 rounded-lg shadow transition-colors"
                >
                  <FileText className="w-4 h-4" />
                  <span>Open Audit Clearing Ledger</span>
                </button>
                <a
                  href={`${apiBaseUrl}${auditResult.pdf_download_url}`}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center space-x-2 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-xs py-3 px-5 rounded-lg shadow transition-colors"
                >
                  <Download className="w-4 h-4" />
                  <span>Download Official Compliance Audit Report (PDF)</span>
                </a>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
