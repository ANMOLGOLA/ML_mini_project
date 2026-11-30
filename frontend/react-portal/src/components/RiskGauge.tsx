import React from 'react';

interface RiskGaugeProps {
  score: number; // 0 to 100
  riskLevel: string;
}

export const RiskGauge: React.FC<RiskGaugeProps> = ({ score, riskLevel }) => {
  // Clamp score between 0 and 100
  const clamped = Math.max(0, Math.min(100, score));
  
  // Angle: -120 deg (0 score, green) to +120 deg (100 score, red)
  const angle = -120 + (clamped / 100) * 240;

  // Determine color based on score
  let strokeColor = '#10B981'; // green
  let glowColor = 'rgba(16, 185, 129, 0.4)';
  let bgBadge = 'bg-emerald-50 text-emerald-800 border-emerald-300';

  if (clamped >= 65) {
    strokeColor = '#EF4444'; // red
    glowColor = 'rgba(239, 68, 68, 0.4)';
    bgBadge = 'bg-red-50 text-red-800 border-red-300';
  } else if (clamped >= 30) {
    strokeColor = '#F59E0B'; // amber
    glowColor = 'rgba(245, 158, 11, 0.4)';
    bgBadge = 'bg-amber-50 text-amber-800 border-amber-300';
  }

  // Calculate needle tip coordinates
  const radius = 68;
  const centerX = 100;
  const centerY = 95;
  const rad = (angle - 90) * (Math.PI / 180);
  const needleX = centerX + radius * Math.cos(rad);
  const needleY = centerY + radius * Math.sin(rad);

  return (
    <div className="flex flex-col items-center justify-center p-3 bg-white rounded-xl border border-slate-200 shadow-sm">
      <div className="text-[11px] font-extrabold uppercase tracking-widest text-slate-500 mb-1">
        Calibrated Forensic Risk Index
      </div>

      <div className="relative w-48 h-32 flex items-center justify-center">
        <svg viewBox="0 0 200 130" className="w-full h-full">
          <defs>
            <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#10B981" />
              <stop offset="50%" stopColor="#F59E0B" />
              <stop offset="100%" stopColor="#EF4444" />
            </linearGradient>
            <filter id="gaugeGlow" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="2" stdDeviation="3" floodColor={glowColor} />
            </filter>
          </defs>

          {/* Background Track Arc */}
          <path
            d="M 30 110 A 80 80 0 1 1 170 110"
            fill="none"
            stroke="#E2E8F0"
            strokeWidth="14"
            strokeLinecap="round"
          />

          {/* Colored Active Arc */}
          <path
            d="M 30 110 A 80 80 0 1 1 170 110"
            fill="none"
            stroke="url(#gaugeGradient)"
            strokeWidth="14"
            strokeLinecap="round"
            strokeDasharray="335"
            strokeDashoffset={335 - (335 * (clamped / 100))}
            style={{ transition: 'stroke-dashoffset 0.8s ease-in-out' }}
            filter="url(#gaugeGlow)"
          />

          {/* Zone Tick Labels */}
          <text x="24" y="125" fontSize="9" fontWeight="bold" fill="#10B981">0</text>
          <text x="94" y="24" fontSize="9" fontWeight="bold" fill="#F59E0B">50</text>
          <text x="168" y="125" fontSize="9" fontWeight="bold" fill="#EF4444">100</text>

          {/* Center Pivot */}
          <circle cx={centerX} cy={centerY} r="7" fill="#0A2540" />
          <circle cx={centerX} cy={centerY} r="3" fill="#FFFFFF" />

          {/* Needle */}
          <line
            x1={centerX}
            y1={centerY}
            x2={needleX}
            y2={needleY}
            stroke="#0A2540"
            strokeWidth="3.5"
            strokeLinecap="round"
            style={{ transition: 'all 0.8s cubic-bezier(0.34, 1.56, 0.64, 1)' }}
          />
        </svg>

        {/* Center Score readout */}
        <div className="absolute bottom-0 text-center">
          <div className="text-3xl font-black font-mono tracking-tight" style={{ color: strokeColor }}>
            {score.toFixed(1)}
            <span className="text-xs text-slate-400 font-sans font-normal ml-0.5">/100</span>
          </div>
        </div>
      </div>

      {/* Decision Pill */}
      <div className={`mt-2 px-3 py-1 rounded-full text-xs font-black uppercase tracking-wider border ${bgBadge}`}>
        {riskLevel || (score < 30 ? 'LOW RISK' : score < 65 ? 'MEDIUM RISK' : 'HIGH RISK')}
      </div>
    </div>
  );
};
