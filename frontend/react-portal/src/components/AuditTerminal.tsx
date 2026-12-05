import React, { useState, useEffect, useCallback, useRef } from 'react';
import {
  Upload,
  Camera,
  FileText,
  Download,
  RefreshCw,
  AlertCircle,
  CheckCircle2,
  AlertOctagon,
  Clock,
  Building2,
  Search,
  UserCheck,
  UserPlus,
  X,
} from 'lucide-react';
import { ChequeVisualizer } from './ChequeVisualizer';
import { RiskGauge } from './RiskGauge';
import { TriadMatrix } from './TriadMatrix';
import { CropsCarousel } from './CropsCarousel';
import { CameraScannerModal } from './CameraScannerModal';
import { AccountEnrollModal } from './AccountEnrollModal';
import { API_BASE_URL } from '../config';
import type { SyntheticSample, AuditResponse, BankAccountProfile } from '../types';

interface AuditTerminalProps {
  apiBaseUrl?: string;
  onNavigateToLedger?: () => void;
}

export const AuditTerminal: React.FC<AuditTerminalProps> = ({ apiBaseUrl = API_BASE_URL, onNavigateToLedger = () => {} }) => {
  const [layoutKey, setLayoutKey] = useState<string>('layout_cts2010_b');
  const [selectedBank, setSelectedBank] = useState<string>('Punjab National Bank');
  const [samples, setSamples] = useState<SyntheticSample[]>([]);
  const [selectedSampleStr, setSelectedSampleStr] = useState<string>('');
  const [expectedPayee, setExpectedPayee] = useState<string>('');
  const [uploadedFile, setUploadedFile] = useState<File | null>(null);
  const [refSignatureFile, setRefSignatureFile] = useState<File | null>(null);
  const [refSignaturePreview, setRefSignaturePreview] = useState<string | null>(null);
  const [isCameraOpen, setIsCameraOpen] = useState<boolean>(false);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [auditResult, setAuditResult] = useState<AuditResponse | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [officerDecision, setOfficerDecision] = useState<'PENDING' | 'APPROVED' | 'HOLD' | 'REJECTED'>('PENDING');
  const [authToken, setAuthToken] = useState<string | null>(null);
  const [isSavingDecision, setIsSavingDecision] = useState<boolean>(false);
  const [decisionSavedMsg, setDecisionSavedMsg] = useState<string | null>(null);

  // CBS Account Number Lookup & Biometric Vault State
  const [cbsAccounts, setCbsAccounts] = useState<BankAccountProfile[]>([]);
  const [accountSearchInput, setAccountSearchInput] = useState<string>('');
  const [activeAccount, setActiveAccount] = useState<BankAccountProfile | null>(null);
  const [accountLookupError, setAccountLookupError] = useState<string | null>(null);
  const [isLookingUpAccount, setIsLookingUpAccount] = useState<boolean>(false);
  const [isEnrollModalOpen, setIsEnrollModalOpen] = useState<boolean>(false);

  const ensureAuthToken = useCallback(async (forceRefresh = false): Promise<string | null> => {
    if (authToken && !forceRefresh) return authToken;
    try {
      const res = await fetch(`${apiBaseUrl}/api/auth/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'auditor', password: 'auditor123' }),
      });
      if (res.ok) {
        const data = await res.json();
        setAuthToken(data.access_token);
        return data.access_token;
      }
    } catch (err) {
      console.error('Auth token fetch failed:', err);
    }
    return null;
  }, [apiBaseUrl, authToken]);

  const fetchWithAuth = useCallback(async (url: string, init: RequestInit = {}): Promise<Response> => {
    const token = await ensureAuthToken(false);
    const buildHeaders = (tok: string | null): HeadersInit => ({
      ...(init.headers || {}),
      ...(tok ? { Authorization: `Bearer ${tok}` } : {}),
    });
    let res = await fetch(url, { ...init, headers: buildHeaders(token) });
    if (res.status === 401) {
      // Backend restarted / rotated JWT secret or token expired -> transparently refresh and retry once
      const freshToken = await ensureAuthToken(true);
      if (freshToken) {
        res = await fetch(url, { ...init, headers: buildHeaders(freshToken) });
      }
    }
    return res;
  }, [ensureAuthToken]);

  const fetchSamples = useCallback(async () => {
    try {
      const res = await fetch(`${apiBaseUrl}/api/samples`);
      if (res.ok) {
        const data = await res.json();
        setSamples(data.samples || []);
      }
    } catch (err) {
      console.error('Failed to fetch samples:', err);
    }
  }, [apiBaseUrl]);

  const fetchAccounts = useCallback(async () => {
    try {
      const res = await fetchWithAuth(`${apiBaseUrl}/api/accounts`);
      if (res.ok) {
        const data = await res.json();
        setCbsAccounts(data.accounts || []);
      }
    } catch (err) {
      console.error('Failed to fetch CBS accounts:', err);
    }
  }, [apiBaseUrl, fetchWithAuth]);

  const executeScenario = useCallback(async (sampleId: string, variant: string, layout: string, positivePayPayee?: string, overrideAccountId?: string | null) => {
    setIsProcessing(true);
    setErrorMsg(null);
    setOfficerDecision('PENDING');
    setDecisionSavedMsg(null);

    try {
      const formData = new FormData();
      formData.append('sample_id', sampleId);
      formData.append('sample_variant', variant);
      formData.append('cheque_id', sampleId);
      formData.append('layout_key', layout);
      formData.append('bank_name', selectedBank);
      const effectiveAccId = overrideAccountId !== undefined ? overrideAccountId : activeAccount?.account_id;
      if (effectiveAccId) {
        formData.append('account_id', effectiveAccId);
      }
      const activePayee = positivePayPayee !== undefined ? positivePayPayee : expectedPayee;
      if (activePayee.trim()) {
        formData.append('expected_payee', activePayee.trim());
      }
      if (refSignatureFile) {
        formData.append('reference_signature', refSignatureFile);
      }

      const res = await fetchWithAuth(`${apiBaseUrl}/api/audit`, {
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
  }, [apiBaseUrl, selectedBank, refSignatureFile, fetchWithAuth, expectedPayee, activeAccount]);

  const hasInitializedRef = useRef<boolean>(false);

  useEffect(() => {
    if (hasInitializedRef.current) return;
    hasInitializedRef.current = true;
    void Promise.resolve().then(() => {
      void fetchSamples();
      void fetchAccounts();
      void executeScenario('CHK_0003', 'clean', 'layout_cts2010_a', 'Kavita Deshmukh', null);
    });
  }, [fetchSamples, fetchAccounts, executeScenario]);

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      setUploadedFile(file);
      setSelectedSampleStr('');
      processUploadedFile(file);
      e.target.value = '';
    }
  };

  const handleCameraCapture = (file: File) => {
    setUploadedFile(file);
    setSelectedSampleStr('');
    processUploadedFile(file);
  };

  const processUploadedFile = async (file: File, overrideRefSig?: File | null, overrideAccountId?: string | null) => {
    setIsProcessing(true);
    setErrorMsg(null);
    setOfficerDecision('PENDING');
    setDecisionSavedMsg(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('layout_key', layoutKey);
      formData.append('bank_name', selectedBank);
      formData.append('cheque_id', file.name.replace(/\.[^/.]+$/, ''));
      const activeRef = overrideRefSig !== undefined ? overrideRefSig : refSignatureFile;
      const effectiveAccId = overrideAccountId !== undefined ? overrideAccountId : activeAccount?.account_id;
      if (effectiveAccId) {
        formData.append('account_id', effectiveAccId);
      }
      if (expectedPayee.trim()) {
        formData.append('expected_payee', expectedPayee.trim());
      }
      if (activeRef) {
        formData.append('reference_signature', activeRef);
      }

      const res = await fetchWithAuth(`${apiBaseUrl}/api/audit`, {
        method: 'POST',
        body: formData,
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.message || err.detail || 'Upload audit failed');
      }

      const data: AuditResponse = await res.json();
      setAuditResult(data);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to process uploaded cheque');
    } finally {
      setIsProcessing(false);
    }
  };

  const handleLookupAccount = async (targetAccountId?: string) => {
    const query = (targetAccountId ?? accountSearchInput).trim().toUpperCase();
    if (!query) return;
    setIsLookingUpAccount(true);
    setAccountLookupError(null);
    try {
      const res = await fetchWithAuth(`${apiBaseUrl}/api/accounts/${encodeURIComponent(query)}`);
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || `Account ${query} not found in CBS vault.`);
      }
      const profile: BankAccountProfile = await res.json();
      setActiveAccount(profile);
      setAccountSearchInput(profile.account_id);
      if (profile.bank_code) {
        setSelectedBank(profile.bank_code);
      }
      // Clear manual file override so enrolled CBS biometric embedding is used cleanly
      if (refSignatureFile) {
        setRefSignatureFile(null);
        setRefSignaturePreview(null);
      }
      if (uploadedFile) {
        void processUploadedFile(uploadedFile, null, profile.account_id);
      }
    } catch (err: unknown) {
      setAccountLookupError(err instanceof Error ? err.message : 'CBS account lookup failed');
    } finally {
      setIsLookingUpAccount(false);
    }
  };

  const handleClearActiveAccount = () => {
    setActiveAccount(null);
    setAccountSearchInput('');
    setAccountLookupError(null);
    if (uploadedFile) {
      void processUploadedFile(uploadedFile, refSignatureFile, null);
    }
  };

  const handleAccountEnrolled = (profile: BankAccountProfile) => {
    setActiveAccount(profile);
    setAccountSearchInput(profile.account_id);
    setAccountLookupError(null);
    void fetchAccounts();
    if (uploadedFile) {
      void processUploadedFile(uploadedFile, null, profile.account_id);
    }
  };

  useEffect(() => {
    return () => {
      if (refSignaturePreview) {
        URL.revokeObjectURL(refSignaturePreview);
      }
    };
  }, [refSignaturePreview]);

  const handleRefSignatureUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const sigFile = e.target.files[0];
      setRefSignatureFile(sigFile);
      setRefSignaturePreview(URL.createObjectURL(sigFile));
      if (uploadedFile) {
        void processUploadedFile(uploadedFile, sigFile);
      }
      e.target.value = '';
    }
  };

  const handleClearRefSignature = () => {
    setRefSignatureFile(null);
    setRefSignaturePreview(null);
    if (uploadedFile) {
      void processUploadedFile(uploadedFile, null);
    }
  };

  const handleOfficerStamp = async (decision: 'APPROVED' | 'HOLD' | 'REJECTED') => {
    if (!auditResult?.record_id && !auditResult?.check_id) return;
    setOfficerDecision(decision);
    setIsSavingDecision(true);
    setDecisionSavedMsg(null);
    try {
      if (auditResult?.check_id) {
        const mapped = decision === 'APPROVED' ? 'approve' : decision === 'REJECTED' ? 'reject' : 'hold';
        const res = await fetchWithAuth(`${apiBaseUrl}/api/checks/${auditResult.check_id}/review`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ decision: mapped }),
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || 'Failed to save officer decision');
        }
        setDecisionSavedMsg(`Saved to Audit Ledger • ${auditResult.check_id.slice(0, 8)}`);
      } else if (auditResult?.record_id) {
        const res = await fetch(`${apiBaseUrl}/api/ledger/${auditResult.record_id}/decision`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ decision, officer_name: 'Off. R. Sen' }),
        });
        if (!res.ok) {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || 'Failed to save officer decision');
        }
        setDecisionSavedMsg(`Saved to SQLite Ledger • REC#${auditResult.record_id}`);
      }
    } catch (err: any) {
      setDecisionSavedMsg(`Save failed: ${err.message || 'Network error'}`);
    } finally {
      setIsSavingDecision(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* 1. Bank Branch Presentment Slip Header */}
      <div className="bg-white rounded-2xl border border-[#DCE5F0] p-3.5 sm:p-5 shadow-sm space-y-3.5 sm:space-y-4 border-t-4 border-t-[#0B1F3A]">
        <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-3 sm:gap-4">
          <div className="flex items-start sm:items-center gap-3 min-w-0 w-full md:w-auto">
            <div className="w-9 h-9 sm:w-10 sm:h-10 rounded-xl bg-[#0B1F3A] text-amber-400 flex items-center justify-center font-bold flex-shrink-0">
              <Building2 className="w-5 h-5" />
            </div>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-center gap-1.5 sm:gap-2">
                <span className="font-serif font-bold text-xs sm:text-sm text-[#0B1F3A] leading-snug break-words">
                  Cheque Clearing Terminal &bull; #CTS-2026-DEL-B8492
                </span>
                <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-blue-50 text-blue-800 border border-blue-200 whitespace-nowrap">
                  SPEED CLEARING
                </span>
              </div>
              <div className="text-[11px] sm:text-xs text-slate-500 font-mono mt-0.5 break-words">
                Branch: New Delhi Main (00691) &bull; MICR: 110002001
              </div>
            </div>
          </div>

          {/* Bank Template Selector */}
          <div className="w-full md:w-auto grid grid-cols-3 md:flex items-center gap-1 bg-slate-100 p-1 rounded-xl border border-slate-200">
            {[
              { name: 'State Bank of India', short: 'SBI', key: 'layout_cts2010_a' },
              { name: 'Punjab National Bank', short: 'PNB', key: 'layout_cts2010_b' },
              { name: 'HDFC / ICICI Bank', short: 'HDFC/ICICI', key: 'layout_cts2010_b' },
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
                className={`px-2 sm:px-3 py-1.5 text-[11px] sm:text-xs font-bold rounded-lg transition text-center whitespace-nowrap ${
                  selectedBank === b.name
                    ? 'bg-white text-[#0B1F3A] shadow-sm border border-[#DCE5F0]'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <span className="sm:hidden">{b.short}</span>
                <span className="hidden sm:inline">{b.name}</span>
              </button>
            ))}
          </div>
        </div>

        {/* Row 2: Quick Synthetic Presets & Dropdown */}
        <div className="pt-3 border-t border-slate-100 flex flex-col lg:flex-row lg:items-center justify-between gap-2.5 sm:gap-3">
          <div className="grid grid-cols-2 sm:flex sm:flex-wrap items-center gap-2">
            <span className="col-span-2 sm:col-span-1 text-[11px] font-bold text-slate-500 uppercase">Presets:</span>
            <button
              onClick={() => {
                setUploadedFile(null);
                setExpectedPayee('Kavita Deshmukh');
                void executeScenario('CHK_0003', 'clean', 'layout_cts2010_a', 'Kavita Deshmukh');
              }}
              className="px-2.5 sm:px-3 py-2 sm:py-1.5 rounded-lg text-[11px] sm:text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-300 hover:bg-emerald-100 transition flex items-center justify-center sm:justify-start gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-emerald-500 flex-shrink-0" />
              <span className="truncate">Clean Presentment</span>
            </button>
            <button
              onClick={() => {
                setUploadedFile(null);
                setExpectedPayee('Rajesh Kumar Gupta');
                void executeScenario('CHK_0001', 'payee_alteration', 'layout_cts2010_b', 'Rajesh Kumar Gupta');
              }}
              className="px-2.5 sm:px-3 py-2 sm:py-1.5 rounded-lg text-[11px] sm:text-xs font-bold bg-amber-50 text-amber-800 border border-amber-300 hover:bg-amber-100 transition flex items-center justify-center sm:justify-start gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-amber-500 flex-shrink-0" />
              <span className="truncate">Payee Alteration</span>
            </button>
            <button
              onClick={() => {
                setUploadedFile(null);
                setExpectedPayee('');
                void executeScenario('CHK_0003', 'copy_move_patch', 'layout_cts2010_a', '');
              }}
              className="px-2.5 sm:px-3 py-2 sm:py-1.5 rounded-lg text-[11px] sm:text-xs font-bold bg-red-50 text-red-800 border border-red-300 hover:bg-red-100 transition flex items-center justify-center sm:justify-start gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-red-500 flex-shrink-0" />
              <span className="truncate">Copy-Move Tamper</span>
            </button>
            <button
              onClick={() => {
                setUploadedFile(null);
                setExpectedPayee('');
                void executeScenario('CHK_0001', 'forged_signature', 'layout_cts2010_b', '');
              }}
              className="px-2.5 sm:px-3 py-2 sm:py-1.5 rounded-lg text-[11px] sm:text-xs font-bold bg-red-50 text-red-800 border border-red-300 hover:bg-red-100 transition flex items-center justify-center sm:justify-start gap-1.5"
            >
              <span className="w-2 h-2 rounded-full bg-red-500 flex-shrink-0" />
              <span className="truncate">Forged Signature</span>
            </button>
          </div>

          <select
            value={selectedSampleStr}
            onChange={(e) => {
              const val = e.target.value;
              setSelectedSampleStr(val);
              if (val) {
                setUploadedFile(null);
                const [sId, sVariant] = val.split('::');
                if (sId && sVariant) {
                  void executeScenario(sId, sVariant, layoutKey);
                }
              }
            }}
            className="w-full lg:w-auto bg-slate-50 text-xs font-semibold text-slate-800 px-3 py-2 sm:py-1.5 rounded-lg border border-[#DCE5F0] focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
          >
            <option value="">Select Synthetic Sample...</option>
            {samples.slice(0, 60).map((s) => (
              <option key={`${s.cheque_id}::${s.variant}`} value={`${s.cheque_id}::${s.variant}`}>
                {s.cheque_id} &bull; {s.variant} {s.is_tampered ? '⚠️' : '✓'}
              </option>
            ))}
          </select>
        </div>

        {/* Row 2B: CBS Account Number Lookup & Customer KYC Biometric Vault */}
        <div className="pt-3 border-t border-slate-100 space-y-3">
          <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-2.5">
            <div className="flex flex-col sm:flex-row sm:flex-wrap sm:items-center gap-2 flex-1">
              <span className="text-[11px] font-bold uppercase text-[#0B1F3A] flex items-center gap-1.5">
                <UserCheck className="w-3.5 h-3.5 text-[#2563EB]" />
                CBS Account Vault:
              </span>

              <div className="flex items-center gap-1.5 w-full sm:w-auto">
                <div className="relative flex-1 sm:flex-none">
                  <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5 sm:top-2" />
                  <input
                    type="text"
                    placeholder="Account No. (e.g. SBIN0001001)"
                    value={accountSearchInput}
                    onChange={(e) => setAccountSearchInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        e.preventDefault();
                        void handleLookupAccount();
                      }
                    }}
                    className="pl-8 pr-2.5 py-2 sm:py-1.5 text-xs font-mono font-bold uppercase bg-white border border-[#CBD8E6] rounded-lg w-full sm:w-52 focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
                  />
                </div>
                <button
                  type="button"
                  onClick={() => void handleLookupAccount()}
                  disabled={isLookingUpAccount || !accountSearchInput.trim()}
                  className="px-3.5 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-[#0B1F3A] hover:bg-[#132F56] text-white transition disabled:opacity-50 whitespace-nowrap"
                >
                  {isLookingUpAccount ? 'Fetching...' : 'Fetch CBS'}
                </button>
              </div>

              <select
                value={activeAccount?.account_id || ''}
                onChange={(e) => {
                  if (e.target.value) {
                    void handleLookupAccount(e.target.value);
                  } else {
                    handleClearActiveAccount();
                  }
                }}
                className="w-full sm:w-auto bg-[#F2F6FB] text-xs font-semibold text-[#0B1F3A] px-2.5 py-2 sm:py-1.5 rounded-lg border border-[#DCE5F0] focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              >
                <option value="">Select Enrolled Account ({cbsAccounts.length})...</option>
                {cbsAccounts.map((acc) => (
                  <option key={acc.account_id} value={acc.account_id}>
                    {acc.account_id} &bull; {acc.holder_name} ({acc.bank_code})
                  </option>
                ))}
              </select>
            </div>

            <button
              type="button"
              onClick={() => setIsEnrollModalOpen(true)}
              className="w-full lg:w-auto justify-center px-3 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-[#E3EEFA] hover:bg-[#D2E4F7] text-[#0B1F3A] border border-[#C2D8F0] transition flex items-center gap-1.5"
            >
              <UserPlus className="w-3.5 h-3.5" />
              <span>Enroll New Account</span>
            </button>
          </div>

          {accountLookupError && (
            <div className="bg-amber-50 border border-amber-200 rounded-xl px-3 py-2 text-xs font-semibold text-amber-900 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-amber-600 flex-shrink-0" />
              <span>{accountLookupError}</span>
            </div>
          )}

          {/* Active CBS Customer KYC & Registered Signature Card */}
          {activeAccount && (
            <div className="bg-gradient-to-r from-[#EEF5FE] via-white to-[#F7FAFE] rounded-xl border border-[#C6DAF0] border-l-4 border-l-[#2563EB] px-4 py-3 flex flex-wrap items-center justify-between gap-4 shadow-xs">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono text-xs font-extrabold text-white bg-[#0B1F3A] px-2.5 py-0.5 rounded">
                    A/C {activeAccount.account_id}
                  </span>
                  <span className="text-sm font-extrabold text-[#0B1F3A]">
                    {activeAccount.holder_name}
                  </span>
                  <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300">
                    {activeAccount.account_status || 'ACTIVE'} &bull; BIOMETRIC ENROLLED
                  </span>
                </div>
                <div className="text-[11px] text-slate-600 font-medium flex flex-wrap items-center gap-x-3 gap-y-0.5">
                  <span><strong>Bank:</strong> {activeAccount.bank_code}</span>
                  <span><strong>Branch:</strong> {activeAccount.branch_name}</span>
                  <span className="font-mono"><strong>IFSC:</strong> {activeAccount.ifsc_code}</span>
                  <span><strong>Type:</strong> {activeAccount.account_type}</span>
                </div>
              </div>

              <div className="flex items-center gap-3">
                {activeAccount.specimen_preview && (
                  <div className="flex items-center gap-2 bg-white rounded-lg border border-[#DCE5F0] px-2.5 py-1.5 shadow-xs">
                    <div className="text-[10px] font-bold uppercase text-slate-500 leading-tight">
                      Registered
                      <br />
                      Specimen
                    </div>
                    <img
                      src={activeAccount.specimen_preview}
                      alt={`Registered signature for ${activeAccount.holder_name}`}
                      className="h-9 w-24 object-contain bg-slate-50 rounded border border-slate-200"
                    />
                  </div>
                )}
                <button
                  type="button"
                  onClick={handleClearActiveAccount}
                  className="p-1.5 rounded-lg text-slate-500 hover:text-red-700 hover:bg-red-50 border border-transparent hover:border-red-200 transition"
                  title="Unlink CBS account"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>
          )}
        </div>

        {/* Row 3: Two-Slot Presentment Capture + Reference Signature Specimen Bar */}
        <div className="pt-3 border-t border-slate-100 grid grid-cols-1 md:grid-cols-2 gap-3">
          {/* Slot 1: Cheque Leaf Input */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 bg-slate-50 rounded-xl border border-slate-200 px-3.5 py-2.5">
            <div className="flex items-center justify-between sm:justify-start gap-2 min-w-0">
              <span className="text-[11px] font-bold uppercase text-slate-600">Cheque Leaf</span>
              {uploadedFile && (
                <span className="text-[11px] font-mono font-bold text-[#0B1F3A] bg-white px-2 py-0.5 rounded border border-slate-200 truncate max-w-[170px]">
                  {uploadedFile.name}
                </span>
              )}
            </div>
            <div className="grid grid-cols-2 sm:flex items-center gap-2">
              <button
                type="button"
                onClick={() => setIsCameraOpen(true)}
                className="cursor-pointer justify-center px-3 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-[#138808] hover:bg-emerald-700 text-white transition flex items-center gap-1.5 shadow-sm"
              >
                <Camera className="w-3.5 h-3.5" />
                <span>Live Camera</span>
              </button>

              <label className="cursor-pointer justify-center px-3 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-[#0B1F3A] hover:bg-[#123B6B] text-white transition flex items-center gap-1.5 shadow-sm">
                <Upload className="w-3.5 h-3.5" />
                <span>Upload Leaf</span>
                <input type="file" accept="image/*" onChange={handleFileUpload} className="hidden" />
              </label>
            </div>
          </div>

          {/* Slot 2: Reference Signature Specimen */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 bg-slate-50 rounded-xl border border-slate-200 px-3.5 py-2.5">
            <div className="flex items-center justify-between sm:justify-start gap-2 min-w-0">
              <span className="text-[11px] font-bold uppercase text-slate-600">Ref. Specimen</span>
              {refSignaturePreview ? (
                <div className="flex items-center gap-1.5 bg-emerald-50 border border-emerald-200 rounded px-1.5 py-0.5">
                  <img
                    src={refSignaturePreview}
                    alt="Reference Signature"
                    className="h-6 w-14 object-contain bg-white rounded border border-slate-200"
                  />
                  <span className="text-[10px] font-bold text-emerald-800">Uploaded</span>
                </div>
              ) : activeAccount ? (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-50 text-emerald-800 border border-emerald-300 truncate">
                  CBS Linked ({activeAccount.account_id})
                </span>
              ) : !uploadedFile ? (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-blue-50 text-blue-800 border border-blue-200">
                  Vault Auto-Matched
                </span>
              ) : (
                <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200">
                  None Attached
                </span>
              )}
            </div>

            <div className="flex items-center gap-1.5">
              <label className="flex-1 sm:flex-none justify-center cursor-pointer px-3 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-white hover:bg-slate-100 text-[#0B1F3A] border border-[#DCE5F0] transition flex items-center gap-1.5">
                <Upload className="w-3.5 h-3.5" />
                <span>{refSignatureFile ? 'Replace Specimen' : 'Upload Specimen'}</span>
                <input type="file" accept="image/*" onChange={handleRefSignatureUpload} className="hidden" />
              </label>
              {refSignatureFile && (
                <button
                  type="button"
                  onClick={handleClearRefSignature}
                  className="px-2.5 py-2 sm:py-1.5 rounded-lg text-xs font-bold bg-red-50 text-red-700 border border-red-200 hover:bg-red-100"
                  title="Clear reference signature"
                >
                  ✕
                </button>
              )}
            </div>
          </div>
        </div>
      </div>

      <CameraScannerModal
        isOpen={isCameraOpen}
        onClose={() => setIsCameraOpen(false)}
        onCaptureComplete={handleCameraCapture}
      />

      <AccountEnrollModal
        isOpen={isEnrollModalOpen}
        apiBaseUrl={apiBaseUrl}
        onClose={() => setIsEnrollModalOpen(false)}
        onEnrolled={handleAccountEnrolled}
      />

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
          <h4 className="text-base font-extrabold text-[#0B1F3A]">
            Executing 5-Stage Multi-Threaded Forensic Verification...
          </h4>
          <p className="text-xs text-slate-500 mt-1">
            Applying Bilateral Filter &bull; Running EasyOCR &bull; Evaluating Siamese CNN &bull; Computing ELA Heatmap
          </p>
        </div>
      ) : auditResult ? (
        <div className="space-y-6">
          {/* Prominent Non-Cheque / Unverifiable Document Alert */}
          {auditResult.risk_assessment.reasons.some((r) => r.includes('NON-CHEQUE')) && (
            <div className="bg-red-50 border-2 border-red-400 rounded-2xl p-4 shadow-sm flex items-center gap-3 text-red-900">
              <AlertOctagon className="w-6 h-6 text-red-600 flex-shrink-0" />
              <div className="text-xs font-bold">
                <span className="uppercase tracking-wider text-red-700 mr-2">Non-Cheque Document Flagged:</span>
                No valid CTS-2010 bank cheque fields detected. Escalated to HIGH RISK ({auditResult.risk_assessment.risk_score}/100).
              </div>
            </div>
          )}

          {/* Main Visualizer + Bank Decision Cockpit Grid */}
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

            {/* Right 4 Cols: Bank Clearing Officer Decision Box */}
            <div className="lg:col-span-4 space-y-4">
              <RiskGauge
                score={auditResult.risk_assessment.risk_score}
                riskLevel={auditResult.risk_assessment.risk_level}
              />

              {/* Official Bank Action & Decision Card */}
              <div className="bg-white rounded-xl border border-[#DCE5F0] p-4 shadow-sm space-y-3">
                <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                  <span className="text-[10px] font-black uppercase text-slate-500 tracking-wider">
                    Officer Action Required
                  </span>
                  <span className="text-[10px] font-mono font-bold text-slate-600">
                    ID: {auditResult.cheque_id}
                  </span>
                </div>

                <div
                  className={`p-2.5 rounded-lg border text-xs font-bold leading-relaxed ${
                    auditResult.risk_assessment.risk_score < 30
                      ? 'bg-emerald-50 text-emerald-900 border-emerald-200'
                      : auditResult.risk_assessment.risk_score < 65
                      ? 'bg-amber-50 text-amber-900 border-amber-200'
                      : 'bg-red-50 text-red-900 border-red-200'
                  }`}
                >
                  {auditResult.risk_assessment.recommendation}
                </div>

                {/* Bank Officer Clearing Decision Buttons */}
                <div className="space-y-1.5 pt-1">
                  <div className="text-[10px] font-bold text-slate-500 uppercase">
                    Clearing Officer Stamp:
                  </div>

                  <div className="grid grid-cols-3 gap-1.5">
                    <button
                      disabled={isSavingDecision}
                      onClick={() => void handleOfficerStamp('APPROVED')}
                      className={`py-2 px-1 rounded-lg text-[11px] font-black uppercase tracking-wider transition flex flex-col items-center justify-center gap-1 border disabled:opacity-50 ${
                        officerDecision === 'APPROVED'
                          ? 'bg-emerald-600 text-white border-emerald-700 shadow-sm'
                          : 'bg-emerald-50 text-emerald-800 border-emerald-300 hover:bg-emerald-100'
                      }`}
                    >
                      <CheckCircle2 className="w-3.5 h-3.5" />
                      <span>Approve</span>
                    </button>

                    <button
                      disabled={isSavingDecision}
                      onClick={() => void handleOfficerStamp('HOLD')}
                      className={`py-2 px-1 rounded-lg text-[11px] font-black uppercase tracking-wider transition flex flex-col items-center justify-center gap-1 border disabled:opacity-50 ${
                        officerDecision === 'HOLD'
                          ? 'bg-amber-500 text-white border-amber-600 shadow-sm'
                          : 'bg-amber-50 text-amber-800 border-amber-300 hover:bg-amber-100'
                      }`}
                    >
                      <Clock className="w-3.5 h-3.5" />
                      <span>Hold</span>
                    </button>

                    <button
                      disabled={isSavingDecision}
                      onClick={() => void handleOfficerStamp('REJECTED')}
                      className={`py-2 px-1 rounded-lg text-[11px] font-black uppercase tracking-wider transition flex flex-col items-center justify-center gap-1 border disabled:opacity-50 ${
                        officerDecision === 'REJECTED'
                          ? 'bg-red-600 text-white border-red-700 shadow-sm'
                          : 'bg-red-50 text-red-800 border-red-300 hover:bg-red-100'
                      }`}
                    >
                      <AlertOctagon className="w-3.5 h-3.5" />
                      <span>Reject</span>
                    </button>
                  </div>

                  {officerDecision !== 'PENDING' && (
                    <div className="text-[11px] text-center font-bold font-mono py-1.5 px-2 rounded bg-slate-100 text-slate-800 border border-slate-200">
                      <div>
                        Stamped as: <strong>{officerDecision}</strong> by Off. R. Sen
                      </div>
                      {decisionSavedMsg && (
                        <div className="text-[10px] text-emerald-700 font-semibold mt-0.5">
                          {decisionSavedMsg}
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* PDF & Ledger Action Buttons */}
                <div className="pt-2 border-t border-slate-100 flex flex-col gap-2">
                  <a
                    href={`${apiBaseUrl}${auditResult.pdf_download_url}`}
                    target="_blank"
                    rel="noreferrer"
                    className="w-full py-2.5 px-4 rounded-lg bg-[#138808] hover:bg-emerald-700 text-white font-bold text-xs flex items-center justify-center gap-2 shadow-sm transition"
                  >
                    <Download className="w-4 h-4" />
                    <span>Download Compliance Audit Report</span>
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
