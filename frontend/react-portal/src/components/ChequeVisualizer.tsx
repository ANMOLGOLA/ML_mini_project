import React, { useState } from 'react';
import { Layers, Eye, Sliders, CheckCircle2, ShieldAlert } from 'lucide-react';

interface ChequeVisualizerProps {
  originalImage: string;
  heatmapImage: string;
  anomalyScore: number;
  layoutName: string;
}

export const ChequeVisualizer: React.FC<ChequeVisualizerProps> = ({
  originalImage,
  heatmapImage,
  anomalyScore,
  layoutName,
}) => {
  const [viewMode, setViewMode] = useState<'single' | 'heatmap' | 'split' | 'fade'>('fade');
  const [fadeOpacity, setFadeOpacity] = useState<number>(55);
  const [showBoxes, setShowBoxes] = useState<boolean>(true);

  // Approximate normalized bounding boxes for visual feedback
  const boxes = [
    { label: 'PAYEE NAME', top: '22%', left: '12%', width: '60%', height: '12%', color: 'border-blue-500 bg-blue-500/10 text-blue-700' },
    { label: 'AMOUNT IN FIGURES (₹)', top: '35%', left: '72%', width: '22%', height: '14%', color: 'border-emerald-500 bg-emerald-500/10 text-emerald-700' },
    { label: 'AMOUNT IN WORDS', top: '35%', left: '12%', width: '58%', height: '16%', color: 'border-purple-500 bg-purple-500/10 text-purple-700' },
    { label: 'DRAWER SIGNATURE', top: '65%', left: '68%', width: '26%', height: '22%', color: 'border-amber-500 bg-amber-500/10 text-amber-700' },
  ];

  return (
    <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
      {/* Top Controls Bar */}
      <div className="bg-slate-50/80 px-3 sm:px-4 py-3 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2.5 sm:gap-3">
        <div className="flex items-center flex-wrap gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse" />
          <span className="text-xs font-extrabold text-[#0B1F3A] uppercase tracking-wide">
            Cheque Canvas &amp; Forensic Spectrum
          </span>
          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-200 text-slate-700 font-bold">
            {layoutName}
          </span>
        </div>

        {/* View Mode Pills */}
        <div className="flex items-center space-x-1 bg-white p-1 rounded-lg border border-slate-200 overflow-x-auto no-scrollbar max-w-full">
          <button
            type="button"
            onClick={() => setViewMode('fade')}
            className={`px-2.5 py-1.5 sm:py-1 text-xs font-bold rounded transition whitespace-nowrap ${
              viewMode === 'fade' ? 'bg-[#0B1F3A] text-white' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <span className="inline-flex items-center gap-1">
              <Sliders className="w-3 h-3" /> Cross-Fade
            </span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode('split')}
            className={`px-2.5 py-1.5 sm:py-1 text-xs font-bold rounded transition whitespace-nowrap ${
              viewMode === 'split' ? 'bg-[#0B1F3A] text-white' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <span className="inline-flex items-center gap-1">
              <Layers className="w-3 h-3" /> Side-by-Side
            </span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode('single')}
            className={`px-2.5 py-1.5 sm:py-1 text-xs font-bold rounded transition whitespace-nowrap ${
              viewMode === 'single' ? 'bg-[#0B1F3A] text-white' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <span className="inline-flex items-center gap-1">
              <Eye className="w-3 h-3" /> Original
            </span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode('heatmap')}
            className={`px-2.5 py-1.5 sm:py-1 text-xs font-bold rounded transition whitespace-nowrap ${
              viewMode === 'heatmap' ? 'bg-[#0B1F3A] text-white' : 'text-slate-600 hover:text-slate-900'
            }`}
          >
            <span className="inline-flex items-center gap-1">
              <Layers className="w-3 h-3 text-red-500" /> Heatmap
            </span>
          </button>
        </div>

        {/* Bounding Box Toggle */}
        <label className="flex items-center space-x-2 text-xs font-bold text-slate-700 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={showBoxes}
            onChange={(e) => setShowBoxes(e.target.checked)}
            className="rounded border-[#DCE5F0] text-blue-600 focus:ring-blue-500"
          />
          <span>Show Crop Anchors</span>
        </label>
      </div>

      {/* Main Visual Display */}
      <div className="p-2.5 sm:p-4 bg-slate-900 flex flex-col items-center justify-center min-h-[200px] sm:min-h-[320px] relative">
        {viewMode === 'split' ? (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 w-full">
            <div className="relative rounded-lg overflow-hidden border border-slate-700 bg-black">
              <div className="absolute top-2 left-2 z-10 px-2 py-0.5 rounded text-[10px] font-bold bg-black/70 text-white backdrop-blur-sm">
                ORIGINAL CHEQUE
              </div>
              <img src={originalImage} alt="Cheque" className="w-full h-auto block" />
            </div>
            <div className="relative rounded-lg overflow-hidden border border-slate-700 bg-black">
              <div className="absolute top-2 left-2 z-10 px-2 py-0.5 rounded text-[10px] font-bold bg-black/70 text-amber-300 backdrop-blur-sm flex items-center gap-1">
                <span>SPECTRAL ANOMALY HEATMAP</span>
                <span className="text-red-400">({anomalyScore.toFixed(2)})</span>
              </div>
              <img src={heatmapImage} alt="Forensic Overlay" className="w-full h-auto block" />
            </div>
          </div>
        ) : (
          <div className="relative max-w-4xl w-full rounded-lg overflow-hidden border border-slate-700 bg-black shadow-2xl">
            {/* Original Cheque Layer */}
            <img
              src={originalImage}
              alt="Cheque Under Audit"
              className="w-full h-auto block"
              style={{
                opacity: viewMode === 'heatmap' ? 0 : 1,
              }}
            />

            {/* Heatmap Overlay Layer with adjustable opacity */}
            {heatmapImage && (
              <img
                src={heatmapImage}
                alt="Heatmap Overlay"
                className="absolute inset-0 w-full h-full object-fill pointer-events-none transition-opacity duration-200"
                style={{
                  opacity:
                    viewMode === 'single'
                      ? 0
                      : viewMode === 'heatmap'
                      ? 1
                      : fadeOpacity / 100,
                  mixBlendMode: 'screen',
                }}
              />
            )}

            {/* Bounding Box Anchors */}
            {showBoxes && viewMode !== 'heatmap' && (
              <div className="absolute inset-0 pointer-events-none">
                {boxes.map((box, idx) => (
                  <div
                    key={idx}
                    className={`absolute border-2 border-dashed rounded transition-all duration-300 ${box.color}`}
                    style={{
                      top: box.top,
                      left: box.left,
                      width: box.width,
                      height: box.height,
                    }}
                  >
                    <span className="absolute -top-3.5 sm:-top-4 left-1 text-[7px] sm:text-[9px] font-black uppercase px-1 rounded bg-black/80 text-white backdrop-blur-sm tracking-wider whitespace-nowrap">
                      {box.label}
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Cross-fade slider bar when in 'fade' mode */}
        {viewMode === 'fade' && (
          <div className="mt-4 w-full max-w-md bg-slate-800/90 backdrop-blur-md px-4 py-2.5 rounded-full border border-slate-700 flex items-center space-x-3 text-xs text-white">
            <span className="text-[11px] font-bold text-slate-300 whitespace-nowrap">Original</span>
            <input
              type="range"
              min="0"
              max="100"
              value={fadeOpacity}
              onChange={(e) => setFadeOpacity(Number(e.target.value))}
              className="w-full accent-[#FF9933] cursor-pointer"
            />
            <span className="text-[11px] font-bold text-amber-300 whitespace-nowrap">Heatmap ({fadeOpacity}%)</span>
          </div>
        )}
      </div>

      {/* Visual Spectral Legend Strip */}
      <div className="bg-slate-50 px-3 sm:px-4 py-2 border-t border-slate-200 flex flex-wrap items-center justify-between text-xs text-slate-600 gap-2">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-1">
          <span className="text-[11px] font-bold uppercase text-slate-400">Spectrum Legend:</span>
          <span className="inline-flex items-center text-[11px] font-medium text-blue-700">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600 mr-1.5" />
            Clean Security Paper
          </span>
          <span className="inline-flex items-center text-[11px] font-medium text-amber-700">
            <span className="w-2.5 h-2.5 rounded-full bg-amber-500 mr-1.5" />
            Background Noise Grain
          </span>
          <span className="inline-flex items-center text-[11px] font-medium text-red-700">
            <span className="w-2.5 h-2.5 rounded-full bg-red-600 mr-1.5" />
            Tamper Hotspot (Clone / ELA)
          </span>
        </div>

        <div className="flex items-center space-x-1 text-[11px] font-mono font-bold text-slate-500">
          {anomalyScore < 0.35 ? (
            <span className="text-emerald-700 inline-flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5" /> Spectral Status: Clean
            </span>
          ) : (
            <span className="text-red-700 inline-flex items-center gap-1">
              <ShieldAlert className="w-3.5 h-3.5" /> Spectral Status: Anomaly Detected
            </span>
          )}
        </div>
      </div>
    </div>
  );
};
