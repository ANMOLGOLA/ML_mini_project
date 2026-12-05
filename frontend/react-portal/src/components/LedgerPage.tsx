import React, { useEffect, useState } from 'react';
import { Database, Search, RefreshCw, FileText, CheckCircle2, AlertTriangle, AlertOctagon, HelpCircle } from 'lucide-react';
import { API_BASE_URL } from '../config';
import type { LedgerItem } from '../types';

interface LedgerPageProps {
  onSelectAudit?: (item: LedgerItem) => void;
}

export const LedgerPage: React.FC<LedgerPageProps> = () => {
  const [ledger, setLedger] = useState<LedgerItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [filterStatus, setFilterStatus] = useState<string>('ALL');
  const [searchTerm, setSearchTerm] = useState<string>('');

  const fetchLedger = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/ledger`);
      if (res.ok) {
        const data = await res.json();
        setLedger(data.records || data.ledger || []);
      }
    } catch (err) {
      console.error('Failed to load ledger:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    let active = true;
    const load = async () => {
      try {
        const res = await fetch(`${API_BASE_URL}/api/ledger`);
        if (res.ok && active) {
          const data = await res.json();
          setLedger(data.records || data.ledger || []);
        }
      } catch (err) {
        console.error('Failed to load ledger:', err);
      } finally {
        if (active) setLoading(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, []);

  const filtered = ledger.filter((item) => {
    const matchesStatus = filterStatus === 'ALL' || item.status === filterStatus;
    const matchesSearch =
      searchTerm === '' ||
      item.cheque_id?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.payee?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.bank?.toLowerCase().includes(searchTerm.toLowerCase());
    return matchesStatus && matchesSearch;
  });

  const getStatusBadge = (status: string) => {
    switch (status) {
      case 'CLEARED':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-green-100 text-green-800 border border-green-300">
            <CheckCircle2 className="w-3.5 h-3.5" /> CLEARED
          </span>
        );
      case 'UNDER_REVIEW':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-amber-100 text-amber-800 border border-amber-300">
            <AlertTriangle className="w-3.5 h-3.5" /> UNDER REVIEW
          </span>
        );
      case 'REJECTED':
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-red-100 text-red-800 border border-red-300">
            <AlertOctagon className="w-3.5 h-3.5" /> REJECTED
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-xs font-bold bg-gray-100 text-gray-800 border border-gray-300">
            <HelpCircle className="w-3.5 h-3.5" /> {status}
          </span>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="bg-white rounded-2xl border border-[#DCE5F0] p-4 sm:p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 sm:gap-4">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-2.5 py-0.5 rounded text-[11px] sm:text-xs font-bold bg-[#E3EEFA] text-[#0B1F3A] border border-[#C6DAF0] uppercase">
                RBI CTS-2010 Clearing Ledger
              </span>
              <span className="text-[11px] sm:text-xs text-slate-500 font-mono">SQLite Persistent Store</span>
            </div>
            <h1 className="text-xl sm:text-2xl font-bold text-[#0B1F3A] mt-1">Audit Ledger &amp; Officer Decisions</h1>
          </div>
          <button
            onClick={fetchLedger}
            disabled={loading}
            className="w-full sm:w-auto justify-center flex items-center gap-2 px-4 py-2 bg-[#0B1F3A] hover:bg-[#132F56] text-white text-xs sm:text-sm font-bold rounded-xl shadow-sm transition disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh Records
          </button>
        </div>

        {/* Stats Strip */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-2.5 sm:gap-4 mt-4 sm:mt-5 pt-4 sm:pt-5 border-t border-slate-100">
          <div className="bg-gradient-to-r from-blue-50/80 via-white to-white rounded-xl p-3 sm:p-3.5 border border-[#DCE5F0] border-l-4 border-l-[#2563EB]">
            <div className="text-[10px] sm:text-xs text-slate-500 font-bold uppercase">Total Audited</div>
            <div className="text-xl sm:text-2xl font-bold font-mono text-[#0B1F3A] mt-0.5">{ledger.length}</div>
          </div>
          <div className="bg-gradient-to-r from-emerald-50/80 via-white to-white rounded-xl p-3 sm:p-3.5 border border-[#DCE5F0] border-l-4 border-l-[#22C55E]">
            <div className="text-[10px] sm:text-xs text-emerald-700 font-bold uppercase">Cleared</div>
            <div className="text-xl sm:text-2xl font-bold font-mono text-emerald-800 mt-0.5">
              {ledger.filter((x) => x.status === 'CLEARED').length}
            </div>
          </div>
          <div className="bg-gradient-to-r from-amber-50/80 via-white to-white rounded-xl p-3 sm:p-3.5 border border-[#DCE5F0] border-l-4 border-l-[#F59E0B]">
            <div className="text-[10px] sm:text-xs text-amber-700 font-bold uppercase">Under Review</div>
            <div className="text-xl sm:text-2xl font-bold font-mono text-amber-800 mt-0.5">
              {ledger.filter((x) => x.status === 'UNDER_REVIEW').length}
            </div>
          </div>
          <div className="bg-gradient-to-r from-red-50/80 via-white to-white rounded-xl p-3 sm:p-3.5 border border-[#DCE5F0] border-l-4 border-l-[#EF4444]">
            <div className="text-[10px] sm:text-xs text-red-700 font-bold uppercase">Rejected</div>
            <div className="text-xl sm:text-2xl font-bold font-mono text-red-800 mt-0.5">
              {ledger.filter((x) => x.status === 'REJECTED').length}
            </div>
          </div>
        </div>
      </div>

      {/* Filters and Search */}
      <div className="bg-white rounded-2xl border border-[#DCE5F0] p-3.5 sm:p-4 shadow-sm flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5 sm:top-3" />
          <input
            type="text"
            placeholder="Search Cheque ID, Payee, Bank..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-3 py-2 text-sm border border-[#CBD8E6] rounded-xl focus:outline-none focus:ring-2 focus:ring-[#0B1F3A]"
          />
        </div>

        <div className="flex items-center gap-1.5 overflow-x-auto no-scrollbar pb-0.5 sm:flex-wrap">
          <span className="text-[11px] font-bold text-slate-500 uppercase flex-shrink-0">Status:</span>
          {['ALL', 'CLEARED', 'UNDER_REVIEW', 'REJECTED'].map((st) => (
            <button
              key={st}
              onClick={() => setFilterStatus(st)}
              className={`px-3 py-1.5 text-xs font-bold rounded-lg transition whitespace-nowrap flex-shrink-0 ${
                filterStatus === st
                  ? 'bg-[#0B1F3A] text-white shadow-sm'
                  : 'bg-[#F2F6FB] text-[#0B1F3A] hover:bg-[#E3EEFA]'
              }`}
            >
              {st.replace('_', ' ')}
            </button>
          ))}
        </div>
      </div>

      {/* Mobile Card List (< md) */}
      <div className="md:hidden space-y-3">
        {filtered.length === 0 ? (
          <div className="bg-white rounded-2xl border border-[#DCE5F0] px-4 py-10 text-center text-gray-500 text-sm">
            <Database className="w-8 h-8 text-gray-300 mx-auto mb-2" />
            {loading ? 'Loading ledger records...' : 'No audit records match the selected filter.'}
          </div>
        ) : (
          filtered.map((row) => (
            <div
              key={row.id}
              className="bg-white rounded-2xl border border-[#DCE5F0] p-4 shadow-sm space-y-2.5"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="min-w-0">
                  <div className="font-mono font-bold text-sm text-[#0B1F3A] truncate">
                    {row.cheque_id || `AUD-${row.id}`}
                  </div>
                  <div className="text-[11px] text-slate-500">
                    REC#{row.id} &bull; {row.timestamp ? new Date(row.timestamp).toLocaleString('en-IN') : 'N/A'}
                  </div>
                </div>
                <div className="flex-shrink-0">{getStatusBadge(row.status)}</div>
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs bg-[#F7FAFE] rounded-xl p-2.5 border border-[#E5EDF6]">
                <div className="min-w-0">
                  <div className="text-[10px] font-bold uppercase text-slate-400">Payee</div>
                  <div className="font-semibold text-slate-900 truncate">{row.payee || 'Self / Bearer'}</div>
                </div>
                <div className="text-right">
                  <div className="text-[10px] font-bold uppercase text-slate-400">Amount</div>
                  <div className="font-mono font-bold text-[#0B1F3A]">
                    ₹{row.amount ? Number(row.amount).toLocaleString('en-IN') : '0'}
                  </div>
                </div>
                <div className="col-span-2 min-w-0 border-t border-slate-200/70 pt-1.5 flex items-center justify-between gap-2">
                  <span className="text-[11px] text-slate-600 truncate">{row.bank || 'State Bank of India'}</span>
                  <span
                    className={`px-2 py-0.5 rounded text-[11px] font-mono font-bold flex-shrink-0 ${
                      (row.risk_score || 0) < 30
                        ? 'bg-green-100 text-green-800'
                        : (row.risk_score || 0) < 65
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-red-100 text-red-800'
                    }`}
                  >
                    Risk {row.risk_score?.toFixed(1) || '0.0'}/100
                  </span>
                </div>
              </div>

              <div className="flex items-center justify-between gap-2 pt-0.5">
                <div className="text-[11px] font-mono text-slate-500 truncate">
                  {row.officer_decision && row.officer_decision !== 'PENDING'
                    ? `${row.officer_decision} (${row.officer_name || 'Officer'})`
                    : 'Awaiting officer stamp'}
                </div>
                {row.report_path ? (
                  <a
                    href={`${API_BASE_URL}/api/download-report/${encodeURIComponent(row.report_path.split('\\').pop()?.split('/').pop() || '')}`}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 px-3 py-1.5 text-xs font-bold text-[#0B1F3A] hover:text-white hover:bg-[#0B1F3A] border border-[#C6DAF0] rounded-lg bg-[#E3EEFA]/70 transition flex-shrink-0"
                  >
                    <FileText className="w-3.5 h-3.5" /> PDF
                  </a>
                ) : null}
              </div>
            </div>
          ))
        )}
      </div>

      {/* Desktop Ledger Table (>= md) */}
      <div className="hidden md:block bg-white rounded-2xl border border-[#DCE5F0] shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-[#E5EDF6] text-sm">
            <thead className="bg-[#F5F8FC] text-[#0B1F3A]">
              <tr>
                <th className="px-4 py-3 text-left font-bold uppercase tracking-wider text-xs">Audit ID / Cheque</th>
                <th className="px-4 py-3 text-left font-bold uppercase tracking-wider text-xs">Timestamp</th>
                <th className="px-4 py-3 text-left font-bold uppercase tracking-wider text-xs">Bank</th>
                <th className="px-4 py-3 text-left font-bold uppercase tracking-wider text-xs">Payee Name</th>
                <th className="px-4 py-3 text-right font-bold uppercase tracking-wider text-xs">Amount (₹)</th>
                <th className="px-4 py-3 text-center font-bold uppercase tracking-wider text-xs">Risk Score</th>
                <th className="px-4 py-3 text-center font-bold uppercase tracking-wider text-xs">Settlement Status</th>
                <th className="px-4 py-3 text-center font-bold uppercase tracking-wider text-xs">PDF Report</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200 bg-white">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={8} className="px-4 py-12 text-center text-gray-500">
                    <Database className="w-8 h-8 text-gray-300 mx-auto mb-2" />
                    {loading ? 'Loading ledger records...' : 'No audit records match the selected filter.'}
                  </td>
                </tr>
              ) : (
                filtered.map((row) => (
                  <tr key={row.id} className="hover:bg-slate-50 transition">
                    <td className="px-4 py-3 font-mono font-bold text-gray-900">
                      <div>{row.cheque_id || `AUD-${row.id}`}</div>
                      <div className="text-[11px] text-gray-400 font-sans font-normal">REC#{row.id}</div>
                    </td>
                    <td className="px-4 py-3 text-gray-600 text-xs">
                      {row.timestamp ? new Date(row.timestamp).toLocaleString('en-IN') : 'N/A'}
                    </td>
                    <td className="px-4 py-3 text-gray-800 font-medium">{row.bank || 'State Bank of India'}</td>
                    <td className="px-4 py-3 text-gray-900 font-semibold">{row.payee || 'Self / Bearer'}</td>
                    <td className="px-4 py-3 text-right font-mono font-bold text-gray-900">
                      ₹{row.amount ? Number(row.amount).toLocaleString('en-IN') : '0'}
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span
                        className={`inline-block px-2.5 py-0.5 rounded text-xs font-mono font-bold ${
                          (row.risk_score || 0) < 30
                            ? 'bg-green-100 text-green-800'
                            : (row.risk_score || 0) < 65
                            ? 'bg-amber-100 text-amber-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {row.risk_score?.toFixed(1) || '0.0'}/100
                      </span>
                    </td>
                    <td className="px-4 py-3 text-center">
                      <div>{getStatusBadge(row.status)}</div>
                      {row.officer_decision && row.officer_decision !== 'PENDING' && (
                        <div className="text-[10px] font-mono text-slate-500 mt-1">
                          {row.officer_decision} ({row.officer_name || 'Officer'})
                        </div>
                      )}
                    </td>
                    <td className="px-4 py-3 text-center">
                      {row.report_path ? (
                        <a
                          href={`${API_BASE_URL}/api/download-report/${encodeURIComponent(row.report_path.split('\\').pop()?.split('/').pop() || '')}`}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-bold text-[#0B1F3A] hover:text-white hover:bg-[#0B1F3A] border border-[#C6DAF0] rounded-lg bg-[#E3EEFA]/70 transition"
                        >
                          <FileText className="w-3.5 h-3.5" /> PDF
                        </a>
                      ) : (
                        <span className="text-gray-400 text-xs">-</span>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
