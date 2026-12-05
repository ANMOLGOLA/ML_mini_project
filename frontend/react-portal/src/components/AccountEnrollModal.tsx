import React, { useState, useEffect } from 'react';
import { UserPlus, Upload, X, ShieldCheck, AlertCircle, RefreshCw } from 'lucide-react';
import type { BankAccountProfile } from '../types';

interface AccountEnrollModalProps {
  isOpen: boolean;
  apiBaseUrl: string;
  onClose: () => void;
  onEnrolled: (account: BankAccountProfile) => void;
}

export const AccountEnrollModal: React.FC<AccountEnrollModalProps> = ({
  isOpen,
  apiBaseUrl,
  onClose,
  onEnrolled,
}) => {
  const [accountId, setAccountId] = useState<string>('');
  const [holderName, setHolderName] = useState<string>('');
  const [bankCode, setBankCode] = useState<string>('State Bank of India');
  const [branchName, setBranchName] = useState<string>('New Delhi Main (00691)');
  const [ifscCode, setIfscCode] = useState<string>('SBIN0000691');
  const [accountType, setAccountType] = useState<string>('Savings');
  const [sigFile, setSigFile] = useState<File | null>(null);
  const [sigPreview, setSigPreview] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    return () => {
      if (sigPreview) URL.revokeObjectURL(sigPreview);
    };
  }, [sigPreview]);

  if (!isOpen) return null;

  const handleBankChange = (bank: string) => {
    setBankCode(bank);
    if (bank === 'State Bank of India') {
      setIfscCode('SBIN0000691');
      setBranchName('New Delhi Main (00691)');
    } else if (bank === 'Punjab National Bank') {
      setIfscCode('PUNB0004200');
      setBranchName('Connaught Place (00420)');
    } else if (bank === 'HDFC Bank') {
      setIfscCode('HDFC0000060');
      setBranchName('Mumbai Fort (00060)');
    } else {
      setIfscCode('ICIC0000555');
      setBranchName('Bandra Kurla Complex (00555)');
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) {
      if (sigPreview) URL.revokeObjectURL(sigPreview);
      setSigFile(f);
      setSigPreview(URL.createObjectURL(f));
      setError(null);
    }
    e.target.value = '';
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!accountId.trim() || !holderName.trim() || !sigFile) {
      setError('Account Number, Holder Name, and Specimen Signature image are required.');
      return;
    }

    setIsSubmitting(true);
    setError(null);
    try {
      // Obtain local Admin JWT token for biometric enrollment endpoint
      const authRes = await fetch(`${apiBaseUrl}/api/auth/token`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username: 'admin', password: 'admin123' }),
      });
      if (!authRes.ok) {
        throw new Error('Failed to authenticate CBS Admin session.');
      }
      const { access_token } = await authRes.json();

      const fd = new FormData();
      fd.append('account_id', accountId.trim().toUpperCase());
      fd.append('holder_name', holderName.trim());
      fd.append('bank_code', bankCode);
      fd.append('branch_name', branchName.trim());
      fd.append('ifsc_code', ifscCode.trim().toUpperCase());
      fd.append('account_type', accountType);
      fd.append('file', sigFile);

      const res = await fetch(`${apiBaseUrl}/api/signatures/enroll`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${access_token}` },
        body: fd,
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || 'Account biometric enrollment failed.');
      }

      onEnrolled({
        account_id: data.account_id,
        holder_name: data.holder_name,
        bank_code: data.bank_code || bankCode,
        branch_name: data.branch_name || branchName,
        ifsc_code: data.ifsc_code || ifscCode,
        account_type: data.account_type || accountType,
        account_status: data.account_status || 'ACTIVE',
        specimen_preview: data.specimen_preview || '',
        ref_count: 1,
        has_signature: true,
        embedding_sha256: data.embedding_sha256,
        created_at: data.created_at,
      });

      setAccountId('');
      setHolderName('');
      setSigFile(null);
      setSigPreview(null);
      onClose();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : 'Enrollment error');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-[#0B1F3A]/60 backdrop-blur-xs flex items-end sm:items-center justify-center p-0 sm:p-4">
      <div className="bg-white rounded-t-2xl sm:rounded-2xl border border-[#DCE5F0] shadow-2xl w-full max-w-lg max-h-[92dvh] flex flex-col overflow-hidden safe-bottom">
        {/* Header */}
        <div className="bg-[#0B1F3A] text-white px-4 sm:px-5 py-3.5 flex items-center justify-between flex-shrink-0">
          <div className="flex items-center gap-2.5 min-w-0">
            <UserPlus className="w-4 h-4 text-[#FF9933] flex-shrink-0" />
            <div className="min-w-0">
              <h3 className="text-sm font-bold leading-tight truncate">Enroll CBS Account &amp; Biometric Signature</h3>
              <p className="text-[11px] text-sky-200/80 truncate">
                Encrypts 128-D Siamese embedding in SQLite Vault
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 flex-shrink-0"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="p-4 sm:p-5 space-y-4 overflow-y-auto">
          {error && (
            <div className="bg-red-50 border border-red-200 rounded-xl p-3 text-xs font-semibold text-red-800 flex items-center gap-2">
              <AlertCircle className="w-4 h-4 text-red-600 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                Account Number *
              </label>
              <input
                type="text"
                required
                placeholder="e.g. SBIN0009001"
                value={accountId}
                onChange={(e) => setAccountId(e.target.value)}
                className="w-full px-3 py-2 text-xs font-mono font-bold uppercase border border-[#CBD8E6] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              />
            </div>

            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                Account Holder Name *
              </label>
              <input
                type="text"
                required
                placeholder="e.g. Rohan Verma"
                value={holderName}
                onChange={(e) => setHolderName(e.target.value)}
                className="w-full px-3 py-2 text-xs font-semibold border border-[#CBD8E6] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              />
            </div>

            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                Bank Name
              </label>
              <select
                value={bankCode}
                onChange={(e) => handleBankChange(e.target.value)}
                className="w-full px-3 py-2 text-xs font-semibold border border-[#CBD8E6] rounded-xl bg-white focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              >
                <option value="State Bank of India">State Bank of India</option>
                <option value="Punjab National Bank">Punjab National Bank</option>
                <option value="HDFC Bank">HDFC Bank</option>
                <option value="ICICI Bank">ICICI Bank</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                Account Type
              </label>
              <select
                value={accountType}
                onChange={(e) => setAccountType(e.target.value)}
                className="w-full px-3 py-2 text-xs font-semibold border border-[#CBD8E6] rounded-xl bg-white focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              >
                <option value="Savings">Savings</option>
                <option value="Current">Current</option>
                <option value="Corporate">Corporate</option>
              </select>
            </div>

            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                IFSC Code
              </label>
              <input
                type="text"
                value={ifscCode}
                onChange={(e) => setIfscCode(e.target.value)}
                className="w-full px-3 py-2 text-xs font-mono font-semibold uppercase border border-[#CBD8E6] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              />
            </div>

            <div>
              <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
                Branch Name
              </label>
              <input
                type="text"
                value={branchName}
                onChange={(e) => setBranchName(e.target.value)}
                className="w-full px-3 py-2 text-xs font-semibold border border-[#CBD8E6] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
              />
            </div>
          </div>

          {/* Specimen Signature Upload Box */}
          <div>
            <label className="block text-[11px] font-bold uppercase text-slate-600 mb-1">
              Specimen Signature Image *
            </label>
            <div className="border-2 border-dashed border-[#CBD8E6] rounded-xl p-3 bg-[#F7FAFE] flex items-center justify-between gap-3">
              {sigPreview ? (
                <div className="flex items-center gap-3 min-w-0">
                  <img
                    src={sigPreview}
                    alt="Specimen Preview"
                    className="h-12 w-28 object-contain bg-white rounded-lg border border-slate-200 p-1"
                  />
                  <div className="text-xs text-emerald-800 font-bold truncate">
                    {sigFile?.name}
                  </div>
                </div>
              ) : (
                <span className="text-xs text-slate-500">
                  Upload clear pen signature on plain/cheque paper (PNG/JPG)
                </span>
              )}
              <label className="cursor-pointer px-3 py-1.5 rounded-lg text-xs font-bold bg-[#0B1F3A] hover:bg-[#132F56] text-white flex items-center gap-1.5 flex-shrink-0">
                <Upload className="w-3.5 h-3.5" />
                <span>{sigFile ? 'Change' : 'Choose Image'}</span>
                <input type="file" accept="image/*" onChange={handleFileChange} className="hidden" />
              </label>
            </div>
          </div>

          {/* Actions */}
          <div className="flex items-center justify-end gap-2.5 pt-2 border-t border-slate-100">
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl text-xs font-bold text-slate-600 hover:bg-slate-100"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={isSubmitting}
              className="px-5 py-2 rounded-xl text-xs font-bold bg-[#138808] hover:bg-emerald-700 text-white shadow-sm flex items-center gap-1.5 disabled:opacity-50"
            >
              {isSubmitting ? (
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              ) : (
                <ShieldCheck className="w-3.5 h-3.5" />
              )}
              <span>{isSubmitting ? 'Encrypting & Enrolling...' : 'Enroll in CBS Vault'}</span>
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
