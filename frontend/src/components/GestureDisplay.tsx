import { useEffect, useRef, useState } from 'react';
import { GestureResult, GESTURE_CONFIG, GestureLabel } from '../types/gesture';
import styles from './GestureDisplay.module.css';

interface GestureDisplayProps {
  result: GestureResult | null;
  stats: { fps: number; frameCount: number; latencyMs: number };
}

export default function GestureDisplay({ result, stats }: GestureDisplayProps) {
  const gesture  = (result?.gesture ?? 'none') as GestureLabel;
  const conf     = result?.confidence ?? 0;
  const cfg      = GESTURE_CONFIG[gesture] ?? GESTURE_CONFIG.none;

  const [popping, setPopping] = useState(false);
  const prevGesture = useRef<GestureLabel>('none');

  useEffect(() => {
    if (gesture !== prevGesture.current) {
      setPopping(false);
      requestAnimationFrame(() => setPopping(true));
      prevGesture.current = gesture;
    }
  }, [gesture]);

  const pct = Math.round(conf * 100);

  return (
    <div className={`${styles.card} ${cfg.aura ? styles[`aura_${cfg.aura}`] : ''}`}>
      {/* Emoji */}
      <span
        className={`${styles.emoji} ${popping ? styles.pop : ''}`}
        onAnimationEnd={() => setPopping(false)}
      >
        {cfg.emoji}
      </span>

      {/* Gesture name */}
      <div className={`${styles.name} ${styles[`name_${gesture.replace('-','_')}`]}`}>
        {cfg.label}
      </div>

      {/* Action pill */}
      <div className={`${styles.pill} ${styles[`pill_${cfg.pill}`]}`}>
        <span>{cfg.icon}</span>
        <span>{cfg.actionLabel}</span>
      </div>

      {/* Confidence bar */}
      <div className={styles.confWrap}>
        <div className={styles.confRow}>
          <span>Confidence</span>
          <span>{pct}%</span>
        </div>
        <div className={styles.track}>
          <div className={styles.fill} style={{ width: `${pct}%` }} />
        </div>
      </div>

      {/* Stats row */}
      <div className={styles.stats}>
        <span>FPS <b>{stats.fps || '—'}</b></span>
        <span>Frames <b>{stats.frameCount}</b></span>
        <span>Latency <b>{stats.latencyMs || '—'} ms</b></span>
      </div>
    </div>
  );
}
