import React from 'react';
import { Download, Share, Smartphone, X } from 'lucide-react';

interface InstallPromptBannerProps {
  hasNativePrompt: boolean;
  isIos: boolean;
  isInstalled: boolean;
  dismissed: boolean;
  onInstall: () => void;
  onDismiss: () => void;
}

export const InstallPromptBanner: React.FC<InstallPromptBannerProps> = ({
  hasNativePrompt,
  isIos,
  isInstalled,
  dismissed,
  onInstall,
  onDismiss,
}) => {
  if (isInstalled || dismissed) return null;

  return (
    <div className="bg-[#0B1F3A] text-white rounded-2xl border border-[#1E3A63] shadow-md p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
      <div className="flex items-center gap-3 min-w-0">
        <img
          src="/icons/icon-192.png"
          alt="CTS Audit App Icon"
          className="w-11 h-11 rounded-xl flex-shrink-0 border border-white/15"
        />
        <div className="min-w-0">
          <div className="text-sm font-extrabold tracking-tight text-white flex items-center gap-1.5">
            <Smartphone className="w-4 h-4 text-[#FF9933] flex-shrink-0" />
            <span>Install CTS Audit on Your Phone</span>
          </div>
          {hasNativePrompt ? (
            <p className="text-xs text-sky-200/90 leading-snug mt-0.5">
              Add to your home screen for full-screen cheque scanning &amp; quick offline access.
            </p>
          ) : isIos ? (
            <p className="text-xs text-sky-200/90 leading-snug mt-0.5">
              Tap <Share className="w-3.5 h-3.5 inline -mt-0.5 mx-0.5 text-amber-300" /> <strong>Share</strong> in Safari, then choose <strong>Add to Home Screen</strong>.
            </p>
          ) : (
            <p className="text-xs text-sky-200/90 leading-snug mt-0.5">
              Open your browser menu (⋮) and tap <strong>Install app</strong> or <strong>Add to Home screen</strong>.
            </p>
          )}
        </div>
      </div>

      <div className="flex items-center gap-2 self-end sm:self-center flex-shrink-0">
        {hasNativePrompt && (
          <button
            type="button"
            onClick={onInstall}
            className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#F97316] to-[#EA580C] hover:from-[#FB923C] hover:to-[#EA580C] text-white text-xs font-extrabold inline-flex items-center gap-1.5 shadow-sm"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Install App</span>
          </button>
        )}
        <button
          type="button"
          onClick={onDismiss}
          aria-label="Dismiss install card"
          className="p-2 rounded-lg text-slate-300 hover:text-white hover:bg-white/10"
        >
          <X className="w-4 h-4" />
        </button>
      </div>
    </div>
  );
};
