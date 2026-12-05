import React from 'react';
import { Download, Share, X, WifiOff } from 'lucide-react';

interface InstallPromptBannerProps {
  canInstall: boolean;
  hasNativePrompt: boolean;
  isIos: boolean;
  isOnline: boolean;
  dismissed: boolean;
  onInstall: () => void;
  onDismiss: () => void;
}

export const InstallPromptBanner: React.FC<InstallPromptBannerProps> = ({
  canInstall,
  hasNativePrompt,
  isIos,
  isOnline,
  dismissed,
  onInstall,
  onDismiss,
}) => {
  return (
    <>
      {!isOnline && (
        <div className="bg-amber-500 text-white text-xs font-bold px-4 py-1.5 flex items-center justify-center gap-2">
          <WifiOff className="w-3.5 h-3.5 flex-shrink-0" />
          <span>Offline mode — cached UI available; live audit requires internet.</span>
        </div>
      )}

      {canInstall && !dismissed && (
        <div className="fixed bottom-20 md:bottom-5 left-3 right-3 md:left-auto md:right-5 md:max-w-sm z-40">
          <div className="bg-[#0B1F3A] text-white rounded-2xl border border-sky-400/25 shadow-[0_14px_36px_rgba(11,31,58,0.38)] p-3.5 flex items-center gap-3">
            <img
              src="/icons/icon-192.png"
              alt="CTS Audit App Icon"
              className="w-11 h-11 rounded-xl flex-shrink-0 border border-white/15"
            />
            <div className="min-w-0 flex-1">
              <div className="text-xs font-extrabold tracking-tight text-white">
                Install CTS Audit App
              </div>
              {hasNativePrompt ? (
                <p className="text-[11px] text-sky-200/90 leading-snug mt-0.5">
                  Add to your phone for instant full-screen cheque scanning.
                </p>
              ) : isIos ? (
                <p className="text-[11px] text-sky-200/90 leading-snug mt-0.5">
                  Tap <Share className="w-3 h-3 inline -mt-0.5 mx-0.5 text-amber-300" /> Share, then <strong>Add to Home Screen</strong>.
                </p>
              ) : null}
            </div>

            {hasNativePrompt && (
              <button
                type="button"
                onClick={onInstall}
                className="px-3 py-2 rounded-xl bg-gradient-to-r from-[#F97316] to-[#EA580C] hover:from-[#FB923C] hover:to-[#EA580C] text-white text-xs font-extrabold flex items-center gap-1.5 flex-shrink-0 shadow-sm"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Install</span>
              </button>
            )}

            <button
              type="button"
              onClick={onDismiss}
              aria-label="Dismiss install banner"
              className="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 flex-shrink-0"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </>
  );
};
