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
      <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-amber-100 text-amber-800 border border-amber-200 uppercase">
                RBI CTS-2010 Clearing Ledger
              </span>
              <span className="text-xs text-gray-500 font-mono">SQLite WAL Engine</span>
            </div>
            <h1 className="text-2xl font-bold text-gray-900 mt-1">Audit Ledger & Clearing Analytics</h1>
            <p className="text-sm text-gray-600 mt-0.5">
              Immutable record of scanned cheques, forensic risk scores, extracted amounts, and settlement compliance.
            </p>
          </div>
          <button
            onClick={fetchLedger}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 bg-gov-blue hover:bg-gov-navy text-white text-sm font-semibold rounded-md shadow-sm transition disabled:opacity-50"
          >
            <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh Records
          </button>
        </div>

        {/* Stats Strip */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6 pt-6 border-t border-gray-100">
          <div className="bg-slate-50 rounded-lg p-3 border border-slate-200">
            <div className="text-xs text-slate-500 font-semibold uppercase">Total Scanned</div>
            <div className="text-2xl font-extrabold text-slate-900 mt-1">{ledger.length}</div>
          </div>
          <div className="bg-green-50 rounded-lg p-3 border border-green-200">
            <div className="text-xs text-green-700 font-semibold uppercase">Auto-Cleared</div>
            <div className="text-2xl font-extrabold text-green-800 mt-1">
              {ledger.filter((x) => x.status === 'CLEARED').length}
            </div>
          </div>
          <div className="bg-amber-50 rounded-lg p-3 border border-amber-200">
            <div className="text-xs text-amber-700 font-semibold uppercase">Under Review</div>
            <div className="text-2xl font-extrabold text-amber-800 mt-1">
              {ledger.filter((x) => x.status === 'UNDER_REVIEW').length}
            </div>
          </div>
          <div className="bg-red-50 rounded-lg p-3 border border-red-200">
            <div className="text-xs text-red-700 font-semibold uppercase">High Risk / Rejected</div>
            <div className="text-2xl font-extrabold text-red-800 mt-1">
              {ledger.filter((x) => x.status === 'REJECTED').length}
            </div>
          </div>
        </div>
      </div>

      {/* Filters and Search */}
      <div className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm flex flex-col sm:flex-row items-center justify-between gap-4">
        <div className="relative w-full sm:w-80">
          <Search className="w-4 h-4 text-gray-400 absolute left-3 top-3" />
          <input
            type="text"
            placeholder="Search Cheque ID, Payee, Bank..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-3 py-2 text-sm border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gov-blue focus:border-gov-blue"
          />
        </div>

        <div className="flex items-center gap-2 w-full sm:w-auto">
          <span className="text-xs font-semibold text-gray-500 uppercase">Filter Status:</span>
          {['ALL', 'CLEARED', 'UNDER_REVIEW', 'REJECTED'].map((st) => (
            <button
              key={st}
              onClick={() => setFilterStatus(st)}
              className={`px-3 py-1.5 text-xs font-bold rounded-md transition ${
                filterStatus === st
                  ? 'bg-gov-navy text-white shadow-sm'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {st}
            </button>
          ))}
        </div>
      </div>

      {/* Ledger Table */}
      <div className="bg-white rounded-lg border border-gray-200 shadow-sm overflow-hidden">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-gray-200 text-sm">
            <thead className="bg-slate-50 text-slate-700">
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
                          className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-semibold text-gov-blue hover:text-gov-navy border border-gov-blue/30 hover:border-gov-blue rounded bg-blue-50/50"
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
