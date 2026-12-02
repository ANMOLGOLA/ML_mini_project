import React, { useEffect, useState } from 'react';
import { Database, FileText, CheckCircle2, AlertTriangle, AlertOctagon, RefreshCw } from 'lucide-react';
import { API_BASE_URL } from '../config';
import type { LedgerItem } from '../types';

interface LiveLedgerFeedProps {
  onViewAllLedger?: () => void;
}

export const LiveLedgerFeed: React.FC<LiveLedgerFeedProps> = ({ onViewAllLedger }) => {
  const [records, setRecords] = useState<LedgerItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);

  const fetchRecords = async () => {
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/ledger`);
      if (res.ok) {
        const data = await res.json();
        setRecords((data.records || data.ledger || []).slice(0, 6)); // top 6 recent
      }
    } catch (err) {
      console.error('Failed to load ledger feed:', err);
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
          setRecords((data.records || data.ledger || []).slice(0, 6)); // top 6 recent
        }
      } catch (err) {
        console.error('Failed to load ledger feed:', err);
      } finally {
        if (active) setLoading(false);
      }
    };
    void load();
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-5 bg-[#138808] rounded" />
          <h4 className="text-sm font-extrabold text-[#0A2540] uppercase tracking-wider">
            Live CTS Settlement Ledger Feed (Recent Audits)
          </h4>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={fetchRecords}
            disabled={loading}
            className="p-1.5 rounded-lg border border-slate-200 hover:bg-slate-50 text-slate-600 transition"
            title="Refresh Feed"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>
          {onViewAllLedger && (
            <button
              onClick={onViewAllLedger}
              className="text-xs font-bold text-blue-700 hover:text-blue-900 transition"
            >
              View Full Ledger &rarr;
            </button>
          )}
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full text-xs">
          <thead>
            <tr className="border-b border-slate-200 text-slate-500 font-bold uppercase text-[10px]">
              <th className="py-2 text-left">Cheque ID</th>
              <th className="py-2 text-left">Timestamp</th>
              <th className="py-2 text-left">Payee Beneficiary</th>
              <th className="py-2 text-right">Amount</th>
              <th className="py-2 text-center">Risk Index</th>
              <th className="py-2 text-center">Settlement Status</th>
              <th className="py-2 text-center">Compliance PDF</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {records.length === 0 ? (
              <tr>
                <td colSpan={7} className="py-6 text-center text-slate-400">
                  <Database className="w-6 h-6 mx-auto mb-1 text-slate-300" />
                  {loading ? 'Fetching live audit records...' : 'No ledger records logged yet.'}
                </td>
              </tr>
            ) : (
              records.map((r) => (
                <tr key={r.id} className="hover:bg-slate-50/70 transition-colors">
                  <td className="py-2.5 font-mono font-bold text-slate-900">{r.cheque_id || `AUD-${r.id}`}</td>
                  <td className="py-2.5 text-slate-500">
                    {r.timestamp ? new Date(r.timestamp).toLocaleTimeString('en-IN') : 'N/A'}
                  </td>
                  <td className="py-2.5 font-semibold text-slate-800">{r.payee || 'Self / Bearer'}</td>
                  <td className="py-2.5 text-right font-mono font-bold text-slate-900">
                    ₹{r.amount ? Number(r.amount).toLocaleString('en-IN') : '0'}
                  </td>
                  <td className="py-2.5 text-center">
                    <span
                      className={`inline-block px-2 py-0.5 rounded text-[11px] font-mono font-bold ${
                        (r.risk_score || 0) < 30
                          ? 'bg-emerald-100 text-emerald-800'
                          : (r.risk_score || 0) < 65
                          ? 'bg-amber-100 text-amber-800'
                          : 'bg-red-100 text-red-800'
                      }`}
                    >
                      {r.risk_score?.toFixed(1) || '0.0'}/100
                    </span>
                  </td>
                  <td className="py-2.5 text-center">
                    {r.status === 'CLEARED' ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-100 text-emerald-800">
                        <CheckCircle2 className="w-3 h-3" /> CLEARED
                      </span>
                    ) : r.status === 'UNDER_REVIEW' ? (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-100 text-amber-800">
                        <AlertTriangle className="w-3 h-3" /> REVIEW
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-red-100 text-red-800">
                        <AlertOctagon className="w-3 h-3" /> REJECTED
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 text-center">
                    {r.report_path ? (
                      <a
                        href={`${API_BASE_URL}/api/download-report/${encodeURIComponent(r.report_path.split('\\').pop()?.split('/').pop() || '')}`}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-1 px-2 py-0.5 text-[11px] font-bold text-blue-700 hover:text-blue-900 border border-blue-200 rounded bg-blue-50/50"
                      >
                        <FileText className="w-3 h-3" /> PDF
                      </a>
                    ) : (
                      <span className="text-slate-400">-</span>
                    )}
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};
