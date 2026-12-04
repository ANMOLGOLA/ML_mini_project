import React from 'react';
import { UserCheck, Hash, FileText, PenTool } from 'lucide-react';
import type { AuditResponse } from '../types';

interface CropsCarouselProps {
  auditResult: AuditResponse;
}

export const CropsCarousel: React.FC<CropsCarouselProps> = ({ auditResult }) => {
  const crops = [
    {
      label: 'Payee Beneficiary',
      icon: <UserCheck className="w-4 h-4 text-blue-600" />,
      image: auditResult.visual_assets.crops.payee,
      text: auditResult.fields.payee.text || 'N/A',
      confidence: Math.round((auditResult.fields.payee.confidence || 0) * 100),
      tag: 'CTS Payee Line',
    },
    {
      label: 'Amount in Figures (₹)',
      icon: <Hash className="w-4 h-4 text-emerald-600" />,
      image: auditResult.visual_assets.crops.amount_numbers,
      text: auditResult.fields.amount_numbers.text || 'N/A',
      confidence: Math.round((auditResult.fields.amount_numbers.confidence || 0) * 100),
      tag: 'Numeric Box',
    },
    {
      label: 'Amount in Words',
      icon: <FileText className="w-4 h-4 text-purple-600" />,
      image: auditResult.visual_assets.crops.amount_words,
      text: auditResult.fields.amount_words.text || 'N/A',
      confidence: Math.round((auditResult.fields.amount_words.confidence || 0) * 100),
      tag: 'Legal Words Line',
    },
    {
      label: 'Drawer Signature Crop',
      icon: <PenTool className="w-4 h-4 text-amber-600" />,
      image: auditResult.visual_assets.crops.signature,
      text: `Siamese Score: ${((auditResult.triad_checks.signature_check.similarity_score || 0) * 100).toFixed(0)}%`,
      confidence: Math.round((auditResult.triad_checks.signature_check.similarity_score || 0) * 100),
      tag: '128-d Stroke Curvature',
    },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-sm">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center space-x-2">
          <div className="w-2.5 h-5 bg-[#0B1F3A] rounded" />
          <h4 className="text-sm font-extrabold text-[#0B1F3A] uppercase tracking-wider">
            Normalized Field Slices & OCR Extraction Crops
          </h4>
        </div>
        <span className="text-[11px] font-bold text-slate-500">
          Target Resolution: 300 DPI Equivalent
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {crops.map((crop, idx) => (
          <div
            key={idx}
            className="rounded-xl border border-slate-200 bg-slate-50/70 p-3 flex flex-col justify-between hover:border-[#DCE5F0] transition-colors"
          >
            <div>
              {/* Header */}
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-1.5">
                  <span className="p-1 rounded bg-white shadow-xs border border-slate-200">
                    {crop.icon}
                  </span>
                  <span className="text-xs font-bold text-slate-800">{crop.label}</span>
                </div>
                <span className="text-[9px] font-mono font-bold text-slate-500 uppercase px-1.5 py-0.5 rounded bg-white border border-slate-200">
                  {crop.tag}
                </span>
              </div>

              {/* Crop Image Display */}
              <div className="h-20 w-full rounded-lg bg-white border border-slate-200 p-1 flex items-center justify-center overflow-hidden mb-2">
                {crop.image ? (
                  <img
                    src={crop.image}
                    alt={crop.label}
                    className="max-h-full max-w-full object-contain"
                  />
                ) : (
                  <span className="text-xs text-slate-400 italic">No image crop</span>
                )}
              </div>

              {/* Extracted Text */}
              <div className="bg-white px-2.5 py-1.5 rounded border border-slate-200 text-xs font-mono font-bold text-slate-900 truncate mb-2">
                {crop.text}
              </div>
            </div>

            {/* Confidence Progress Bar */}
            <div>
              <div className="flex justify-between items-center text-[10px] font-bold text-slate-500 mb-1">
                <span>Confidence / Match</span>
                <span
                  className={
                    crop.confidence >= 80
                      ? 'text-emerald-700'
                      : crop.confidence >= 50
                      ? 'text-amber-700'
                      : 'text-red-700'
                  }
                >
                  {crop.confidence}%
                </span>
              </div>
              <div className="w-full bg-slate-200 h-1.5 rounded-full overflow-hidden">
                <div
                  className={`h-full transition-all duration-500 ${
                    crop.confidence >= 80
                      ? 'bg-emerald-500'
                      : crop.confidence >= 50
                      ? 'bg-amber-500'
                      : 'bg-red-500'
                  }`}
                  style={{ width: `${Math.min(100, Math.max(0, crop.confidence))}%` }}
                />
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
