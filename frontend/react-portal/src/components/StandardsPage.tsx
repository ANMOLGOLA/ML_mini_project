import React from 'react';
import { AlertCircle, FileCheck, Layers, Eye, Cpu } from 'lucide-react';

export const StandardsPage: React.FC = () => {
  return (
    <div className="space-y-8 max-w-5xl mx-auto">
      {/* Header */}
      <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-0.5 rounded text-xs font-bold bg-gov-saffron/10 text-gov-saffron border border-gov-saffron/30 uppercase">
            Regulatory Framework
          </span>
          <span className="text-xs text-gray-500 font-mono">RBI / 2009-10 / DPSS.CO.CHD.No. / 2010</span>
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mt-2">
          CTS-2010 Cheque Standards & Forensic Audit Guidelines
        </h1>
        <p className="text-sm text-gray-600 mt-1">
          Technical specifications prescribed by the Reserve Bank of India (RBI) and National Payments Corporation of
          India (NPCI) for Cheque Truncation System operations across India.
        </p>
      </div>

      {/* Core CTS-2010 Security Features Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Mandatory Feature 1 */}
        <div className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm space-y-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-blue-50 text-gov-blue flex items-center justify-center font-bold">
              <Layers className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-gray-900">Standardized Paper & Watermark</h3>
              <p className="text-xs text-gray-500">CTS-2010 Clause 1.1 & 1.2</p>
            </div>
          </div>
          <p className="text-xs text-gray-700 leading-relaxed">
            All cheques must use standardized security paper carrying the standardized “CTS-INDIA” watermark, visible
            when held against transmitted light. The paper must have chemical sensitisation to prevent erasure through
            acids, alkalis, bleaches, or organic solvents.
          </p>
          <div className="p-3 bg-slate-50 rounded text-xs text-slate-700 border border-slate-200">
            <strong>Audit Engine Verification:</strong> Sobel edge-gradient texture analysis and bilateral intensity
            filtering measure spectral consistency across the cheque canvas.
          </div>
        </div>

        {/* Mandatory Feature 2 */}
        <div className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm space-y-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-amber-50 text-amber-700 flex items-center justify-center font-bold">
              <Eye className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-gray-900">VOID Pantograph / Anti-Copy Feature</h3>
              <p className="text-xs text-gray-500">CTS-2010 Clause 1.3</p>
            </div>
          </div>
          <p className="text-xs text-gray-700 leading-relaxed">
            Cheque leaves must incorporate a pantograph with hidden words such as "VOID" or "COPY" that remain invisible
            under normal viewing but become clearly legible when the document is photocopied or scanned on commercial
            color scanners.
          </p>
          <div className="p-3 bg-slate-50 rounded text-xs text-slate-700 border border-slate-200">
            <strong>Audit Engine Verification:</strong> Error Level Analysis (ELA) and DCT quantization delta mapping
            reveal pixel compression artifacts around concealed high-frequency patterns.
          </div>
        </div>

        {/* Mandatory Feature 3 */}
        <div className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm space-y-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-green-50 text-gov-green flex items-center justify-center font-bold">
              <FileCheck className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-gray-900">Prohibition of Alterations & Corrections</h3>
              <p className="text-xs text-gray-500">RBI Circular DPSS.CO.CHD.No. 1832/04.07.05/2009-10</p>
            </div>
          </div>
          <p className="text-xs text-gray-700 leading-relaxed">
            No changes or corrections are permitted on cheques processed under CTS. For any change in payee name, amount
            (figures or words), or date, a fresh cheque must be issued by the drawer. Any overwriting triggers immediate
            rejection.
          </p>
          <div className="p-3 bg-slate-50 rounded text-xs text-slate-700 border border-slate-200">
            <strong>Audit Engine Verification:</strong> Dual-layer OCR extracts both Legal Words and Figures, cross-parsing
            using the Indian numbering scheme (Lakhs/Crores) with zero tolerance for discrepancies.
          </div>
        </div>

        {/* Mandatory Feature 4 */}
        <div className="bg-white rounded-lg border border-gray-200 p-5 shadow-sm space-y-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-purple-50 text-purple-700 flex items-center justify-center font-bold">
              <Cpu className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-gray-900">Dual-Stage Signature Verification</h3>
              <p className="text-xs text-gray-500">NPCI Clearing House Interoperability Benchmark</p>
            </div>
          </div>
          <p className="text-xs text-gray-700 leading-relaxed">
            Bank branch signatures captured at account opening must be matched against clearing presentments. High-value
            clearing requires automated geometric similarity coupled with deep morphological verification to counter
            traced and simulated forgeries.
          </p>
          <div className="p-3 bg-slate-50 rounded text-xs text-slate-700 border border-slate-200">
            <strong>Audit Engine Verification:</strong> Hybrid baseline (SSIM + ORB keypoints) paired with a PyTorch
            Siamese Convolutional Network trained with contrastive loss on normalized 128x256 stroke canvases.
          </div>
        </div>
      </div>

      {/* Decision-Support Philosophy Notice */}
      <div className="bg-amber-50 rounded-lg border border-amber-300 p-6 shadow-sm">
        <div className="flex items-start gap-4">
          <div className="p-2 rounded-full bg-amber-200 text-amber-900 mt-0.5">
            <AlertCircle className="w-5 h-5" />
          </div>
          <div className="space-y-2">
            <h3 className="text-base font-bold text-amber-900">
              Statutory Decision-Support Mandate (RBI CTS Clearing Framework)
            </h3>
            <p className="text-xs text-amber-800 leading-relaxed">
              This system operates strictly under the <strong>Statutory Decision-Support Paradigm</strong>. The engine computes
              calibrated statistical probabilities, structural similarity indices, and optical anomaly heatmaps. It
              <strong> does NOT unilaterally approve or reject financial transactions</strong>.
            </p>
            <ul className="text-xs text-amber-800 list-disc list-inside space-y-1">
              <li>
                <strong>Risk Score &lt; 30 / 100:</strong> Recommended for automated straight-through clearing.
              </li>
              <li>
                <strong>Risk Score 30 – 64.9 / 100:</strong> Flagged for Tier-2 Human Clearing Officer visual inspection.
              </li>
              <li>
                <strong>Risk Score &ge; 65 / 100:</strong> High risk alert; mandatory signature card retrieval & physical review.
              </li>
              <li>
                <strong>Missing or Inconclusive Inputs:</strong> Explicitly marked{' '}
                <code className="bg-amber-100 px-1 py-0.5 rounded font-mono font-bold">UNABLE_TO_DETERMINE</code>; never
                defaulted to clean.
              </li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};
