import { useCallback, useEffect, useRef, useState } from 'react';
import { GestureResult } from '../types/gesture';

const INTERVAL_MS = 300;
const API_URL = '/api/v1/detect-gesture';

interface Stats {
  fps: number;
  frameCount: number;
  latencyMs: number;
}

interface UseGestureDetectionReturn {
  result: GestureResult | null;
  stats: Stats;
  startDetection: (videoEl: HTMLVideoElement) => void;
  stopDetection: () => void;
}

export function useGestureDetection(): UseGestureDetectionReturn {
  const [result, setResult]   = useState<GestureResult | null>(null);
  const [stats, setStats]     = useState<Stats>({ fps: 0, frameCount: 0, latencyMs: 0 });

  const runningRef   = useRef(false);
  const videoRef     = useRef<HTMLVideoElement | null>(null);
  const canvasRef    = useRef<HTMLCanvasElement>(document.createElement('canvas'));
  const frameCount   = useRef(0);
  const fpsFrames    = useRef(0);
  const lastFpsTime  = useRef(performance.now());

  const detect = useCallback(async () => {
    if (!runningRef.current) return;
    const video = videoRef.current;
    if (!video || video.readyState < 2) {
      setTimeout(detect, INTERVAL_MS);
      return;
    }

    const canvas = canvasRef.current;
    canvas.width  = video.videoWidth;
    canvas.height = video.videoHeight;
    canvas.getContext('2d')!.drawImage(video, 0, 0);

    canvas.toBlob(async (blob) => {
      if (!blob || !runningRef.current) return;

      const t0   = performance.now();
      const form = new FormData();
      form.append('file', blob, 'frame.jpg');

      try {
        const res  = await fetch(API_URL, { method: 'POST', body: form });
        const data = (await res.json()) as GestureResult;
        const latencyMs = Math.round(performance.now() - t0);

        setResult(data);

        frameCount.current++;
        fpsFrames.current++;
        const now = performance.now();
        if (now - lastFpsTime.current >= 1000) {
          setStats({ fps: fpsFrames.current, frameCount: frameCount.current, latencyMs });
          fpsFrames.current = 0;
          lastFpsTime.current = now;
        }
      } catch {
        // API not ready yet — silently retry
      }

      setTimeout(detect, INTERVAL_MS);
    }, 'image/jpeg', 0.82);
  }, []);

  const startDetection = useCallback((videoEl: HTMLVideoElement) => {
    videoRef.current  = videoEl;
    runningRef.current = true;
    detect();
  }, [detect]);

  const stopDetection = useCallback(() => {
    runningRef.current = false;
    videoRef.current   = null;
  }, []);

  useEffect(() => () => { runningRef.current = false; }, []);

  return { result, stats, startDetection, stopDetection };
}
