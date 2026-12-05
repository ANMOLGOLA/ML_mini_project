import React, { useEffect, useRef, useState, useCallback } from 'react';
import {
  Camera,
  X,
  RotateCcw,
  CheckCircle2,
  SwitchCamera,
  AlertCircle,
  ScanLine,
  Upload,
} from 'lucide-react';

interface CameraScannerModalProps {
  isOpen: boolean;
  onClose: () => void;
  onCaptureComplete: (file: File) => void;
}

export const CameraScannerModal: React.FC<CameraScannerModalProps> = ({
  isOpen,
  onClose,
  onCaptureComplete,
}) => {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const guideRef = useRef<HTMLDivElement | null>(null);
  const streamRef = useRef<MediaStream | null>(null);

  const [devices, setDevices] = useState<MediaDeviceInfo[]>([]);
  const [activeDeviceIndex, setActiveDeviceIndex] = useState<number>(0);
  const [facingMode, setFacingMode] = useState<'environment' | 'user'>('environment');
  const [cameraError, setCameraError] = useState<string | null>(null);
  const [isCameraReady, setIsCameraReady] = useState<boolean>(false);
  const [cropToGuide, setCropToGuide] = useState<boolean>(true);
  const [capturedPreviewUrl, setCapturedPreviewUrl] = useState<string | null>(null);
  const [capturedFile, setCapturedFile] = useState<File | null>(null);

  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    if (videoRef.current) {
      videoRef.current.srcObject = null;
    }
    setIsCameraReady(false);
  }, []);

  const startCamera = useCallback(
    async (deviceId?: string, preferredFacing: 'environment' | 'user' = 'environment') => {
      stopCamera();
      setCameraError(null);

      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        setCameraError(
          'Live camera API is unavailable in this browser context. Use the "Device Camera / Photo" fallback below.'
        );
        return;
      }

      try {
        const videoConstraints: MediaTrackConstraints = deviceId
          ? {
              deviceId: { exact: deviceId },
              width: { ideal: 1920 },
              height: { ideal: 1080 },
            }
          : {
              facingMode: { ideal: preferredFacing },
              width: { ideal: 1920 },
              height: { ideal: 1080 },
            };

        let stream: MediaStream;
        try {
          stream = await navigator.mediaDevices.getUserMedia({
            video: videoConstraints,
            audio: false,
          });
        } catch {
          // Fallback to any available video device if ideal constraints fail
          stream = await navigator.mediaDevices.getUserMedia({
            video: true,
            audio: false,
          });
        }

        streamRef.current = stream;

        if (videoRef.current) {
          videoRef.current.srcObject = stream;
          await videoRef.current.play();
          setIsCameraReady(true);
        }

        const allDevices = await navigator.mediaDevices.enumerateDevices();
        const videoInputs = allDevices.filter((d) => d.kind === 'videoinput');
        setDevices(videoInputs);
      } catch (err: any) {
        const msg =
          err?.name === 'NotAllowedError'
            ? 'Camera permission denied. Please allow camera access in your browser settings and try again.'
            : err?.name === 'NotFoundError'
            ? 'No camera device detected on this machine.'
            : err?.message || 'Unable to initialize camera stream.';
        setCameraError(msg);
      }
    },
    [stopCamera]
  );

  useEffect(() => {
    let active = true;
    if (isOpen) {
      void Promise.resolve().then(() => {
        if (!active) return;
        setCapturedPreviewUrl(null);
        setCapturedFile(null);
        void startCamera(undefined, facingMode);
      });
    }
    return () => {
      active = false;
      stopCamera();
    };
  }, [isOpen]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    return () => {
      if (capturedPreviewUrl) {
        URL.revokeObjectURL(capturedPreviewUrl);
      }
    };
  }, [capturedPreviewUrl]);

  const handleSwitchCamera = () => {
    if (devices.length > 1) {
      const nextIdx = (activeDeviceIndex + 1) % devices.length;
      setActiveDeviceIndex(nextIdx);
      startCamera(devices[nextIdx].deviceId);
    } else {
      const nextFacing = facingMode === 'environment' ? 'user' : 'environment';
      setFacingMode(nextFacing);
      startCamera(undefined, nextFacing);
    }
  };

  const handleCapturePhoto = () => {
    const video = videoRef.current;
    if (!video || video.videoWidth === 0 || video.videoHeight === 0) return;

    const vw = video.videoWidth;
    const vh = video.videoHeight;

    let sx = 0;
    let sy = 0;
    let sw = vw;
    let sh = vh;

    if (cropToGuide && guideRef.current) {
      const vRect = video.getBoundingClientRect();
      const gRect = guideRef.current.getBoundingClientRect();
      const videoAspect = vw / vh;
      const elemAspect = vRect.width / vRect.height;

      let scale: number;
      let offsetX = 0;
      let offsetY = 0;

      if (elemAspect > videoAspect) {
        scale = vw / vRect.width;
        const renderedHeight = vw / elemAspect;
        offsetY = (vh - renderedHeight) / 2;
      } else {
        scale = vh / vRect.height;
        const renderedWidth = vh * elemAspect;
        offsetX = (vw - renderedWidth) / 2;
      }

      sx = Math.max(0, offsetX + (gRect.left - vRect.left) * scale);
      sy = Math.max(0, offsetY + (gRect.top - vRect.top) * scale);
      sw = Math.min(vw - sx, gRect.width * scale);
      sh = Math.min(vh - sy, gRect.height * scale);
    } else {
      // Ensure aspect ratio stays within CTS-2010 valid bounds (1.5 - 3.2)
      const currentAspect = vw / vh;
      if (currentAspect < 1.55) {
        const targetH = Math.round(vw / 2.18);
        sy = Math.max(0, Math.round((vh - targetH) / 2));
        sh = Math.min(vh, targetH);
      }
    }

    // Guarantee resolution meets CTS-2010 backend threshold (min 600x250)
    let outW = Math.round(sw);
    let outH = Math.round(sh);
    if (outW < 1200) {
      const upscale = 1200 / Math.max(outW, 1);
      outW = 1200;
      outH = Math.round(outH * upscale);
    }

    const canvas = document.createElement('canvas');
    canvas.width = outW;
    canvas.height = outH;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    ctx.imageSmoothingEnabled = true;
    ctx.imageSmoothingQuality = 'high';
    ctx.drawImage(video, sx, sy, sw, sh, 0, 0, outW, outH);

    canvas.toBlob(
      (blob) => {
        if (!blob) return;
        const timestamp = new Date().toISOString().replace(/\D/g, '').slice(0, 14);
        const file = new File([blob], `CAM_SCAN_${timestamp}.jpg`, {
          type: 'image/jpeg',
        });
        const previewUrl = URL.createObjectURL(blob);
        setCapturedFile(file);
        setCapturedPreviewUrl(previewUrl);
        stopCamera();
      },
      'image/jpeg',
      0.95
    );
  };

  const handleRetake = () => {
    if (capturedPreviewUrl) {
      URL.revokeObjectURL(capturedPreviewUrl);
    }
    setCapturedPreviewUrl(null);
    setCapturedFile(null);
    startCamera(devices[activeDeviceIndex]?.deviceId, facingMode);
  };

  const handleConfirmScan = () => {
    if (!capturedFile) return;
    stopCamera();
    onCaptureComplete(capturedFile);
    onClose();
  };

  const handleNativeCameraFallback = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const file = e.target.files[0];
      stopCamera();
      onCaptureComplete(file);
      onClose();
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-end sm:items-center justify-center bg-slate-950/85 backdrop-blur-sm p-0 sm:p-4">
      <div className="bg-white rounded-t-2xl sm:rounded-2xl border border-[#DCE5F0] shadow-2xl w-full max-w-3xl max-h-[96dvh] flex flex-col overflow-hidden border-t-4 border-t-[#0B1F3A] safe-bottom">
        {/* Modal Header */}
        <div className="flex items-center justify-between px-4 sm:px-5 py-3 sm:py-3.5 bg-slate-50 border-b border-slate-200 flex-shrink-0">
          <div className="flex items-center gap-2.5 min-w-0">
            <div className="w-8 h-8 rounded-lg bg-[#0B1F3A] text-amber-400 flex items-center justify-center flex-shrink-0">
              <Camera className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <h3 className="text-sm font-extrabold text-[#0B1F3A] leading-tight truncate">
                Live CTS-2010 Cheque Camera Scanner
              </h3>
              <p className="text-[11px] text-slate-500 truncate">
                Align physical cheque inside frame &amp; capture for audit
              </p>
            </div>
          </div>

          <button
            onClick={() => {
              stopCamera();
              onClose();
            }}
            className="p-2 rounded-lg text-slate-500 hover:text-slate-900 hover:bg-slate-200 transition flex-shrink-0"
            aria-label="Close camera scanner"
          >
            <X className="w-5 h-5 sm:w-4 sm:h-4" />
          </button>
        </div>

        {/* Viewport Area */}
        <div className="p-3.5 sm:p-5 space-y-3.5 sm:space-y-4 overflow-y-auto">
          {cameraError ? (
            <div className="rounded-xl border border-red-200 bg-red-50 p-6 text-center space-y-3">
              <AlertCircle className="w-8 h-8 text-red-600 mx-auto" />
              <div className="text-xs font-bold text-red-900">{cameraError}</div>
              <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
                <button
                  onClick={() => startCamera(undefined, facingMode)}
                  className="px-4 py-2 rounded-lg text-xs font-bold bg-[#0B1F3A] text-white hover:bg-[#123B6B] transition"
                >
                  Retry Camera
                </button>
                <label className="cursor-pointer px-4 py-2 rounded-lg text-xs font-bold bg-emerald-600 text-white hover:bg-emerald-700 transition inline-flex items-center gap-1.5">
                  <Upload className="w-3.5 h-3.5" />
                  <span>Use Device Camera / Photo</span>
                  <input
                    type="file"
                    accept="image/*"
                    capture="environment"
                    onChange={handleNativeCameraFallback}
                    className="hidden"
                  />
                </label>
              </div>
            </div>
          ) : capturedPreviewUrl ? (
            <div className="space-y-3">
              <div className="relative rounded-xl overflow-hidden bg-slate-900 border border-[#DCE5F0] flex items-center justify-center p-2">
                <img
                  src={capturedPreviewUrl}
                  alt="Captured cheque leaf preview"
                  className="max-h-[420px] w-auto object-contain rounded-lg shadow"
                />
                <span className="absolute top-3 left-3 px-2.5 py-1 rounded-md text-[10px] font-bold uppercase tracking-wider bg-emerald-600/90 text-white">
                  Photo Captured &bull; Ready for 5-Stage Audit
                </span>
              </div>
            </div>
          ) : (
            <div className="relative w-full aspect-[16/10] bg-slate-950 rounded-xl overflow-hidden border border-[#DCE5F0]">
              <video
                ref={videoRef}
                autoPlay
                playsInline
                muted
                className="w-full h-full object-cover"
              />

              {/* CTS-2010 Alignment Guide Overlay */}
              {cropToGuide && (
                <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
                  <div
                    ref={guideRef}
                    className="relative w-[88%] aspect-[22/10] rounded-lg border-2 border-amber-400 shadow-[0_0_0_9999px_rgba(2,6,23,0.58)]"
                  >
                    {/* Corner brackets */}
                    <span className="absolute -top-0.5 -left-0.5 w-6 h-6 border-t-4 border-l-4 border-emerald-400 rounded-tl-md" />
                    <span className="absolute -top-0.5 -right-0.5 w-6 h-6 border-t-4 border-r-4 border-emerald-400 rounded-tr-md" />
                    <span className="absolute -bottom-0.5 -left-0.5 w-6 h-6 border-b-4 border-l-4 border-emerald-400 rounded-bl-md" />
                    <span className="absolute -bottom-0.5 -right-0.5 w-6 h-6 border-b-4 border-r-4 border-emerald-400 rounded-br-md" />

                    <div className="absolute -top-7 left-1/2 -translate-x-1/2 whitespace-nowrap px-2.5 py-0.5 rounded bg-slate-900/85 text-[10px] font-bold text-amber-300 tracking-wide uppercase">
                      CTS-2010 Cheque Frame (2.2 : 1)
                    </div>
                  </div>
                </div>
              )}

              {!isCameraReady && (
                <div className="absolute inset-0 flex items-center justify-center bg-slate-950/80 text-white text-xs font-bold">
                  Initializing camera feed...
                </div>
              )}
            </div>
          )}

          {/* Controls Bar */}
          <div className="flex flex-col sm:flex-row sm:flex-wrap items-stretch sm:items-center justify-between gap-3 pt-1">
            {!capturedPreviewUrl ? (
              <>
                <div className="flex flex-wrap items-center justify-between sm:justify-start gap-2.5">
                  <label className="inline-flex items-center gap-2 text-xs font-semibold text-slate-700 cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={cropToGuide}
                      onChange={(e) => setCropToGuide(e.target.checked)}
                      className="rounded border-[#DCE5F0] text-[#0B1F3A] focus:ring-[#0B1F3A]"
                    />
                    <span>Auto-crop guide</span>
                  </label>

                  {isCameraReady && (
                    <button
                      type="button"
                      onClick={handleSwitchCamera}
                      className="px-3 py-1.5 rounded-lg text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-800 border border-[#DCE5F0] transition flex items-center gap-1.5"
                    >
                      <SwitchCamera className="w-3.5 h-3.5" />
                      <span>Flip Camera</span>
                    </button>
                  )}
                </div>

                <div className="grid grid-cols-2 sm:flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      stopCamera();
                      onClose();
                    }}
                    className="px-4 py-2.5 sm:py-2 rounded-xl sm:rounded-lg text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-700 transition"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    disabled={!isCameraReady}
                    onClick={handleCapturePhoto}
                    className="px-4 sm:px-5 py-2.5 sm:py-2 rounded-xl sm:rounded-lg text-xs font-bold bg-[#0B1F3A] hover:bg-[#123B6B] disabled:opacity-50 text-white transition flex items-center justify-center gap-2 shadow-sm"
                  >
                    <ScanLine className="w-4 h-4 text-amber-400" />
                    <span>Capture Cheque</span>
                  </button>
                </div>
              </>
            ) : (
              <div className="grid grid-cols-2 sm:flex sm:w-full sm:justify-between gap-2">
                <button
                  type="button"
                  onClick={handleRetake}
                  className="px-4 py-2.5 sm:py-2 rounded-xl sm:rounded-lg text-xs font-bold bg-slate-100 hover:bg-slate-200 text-slate-800 border border-[#DCE5F0] transition flex items-center justify-center gap-1.5"
                >
                  <RotateCcw className="w-3.5 h-3.5" />
                  <span>Retake</span>
                </button>

                <button
                  type="button"
                  onClick={handleConfirmScan}
                  className="px-4 sm:px-5 py-2.5 rounded-xl sm:rounded-lg text-xs font-bold bg-[#138808] hover:bg-emerald-700 text-white transition flex items-center justify-center gap-2 shadow-sm"
                >
                  <CheckCircle2 className="w-4 h-4" />
                  <span>Run Forensic Audit</span>
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
