import { useCallback } from 'react';
import ParticleBackground from './components/ParticleBackground';
import CameraFeed from './components/CameraFeed';
import GestureDisplay from './components/GestureDisplay';
import GestureMap from './components/GestureMap';
import { useGestureDetection } from './hooks/useGestureDetection';
import styles from './App.module.css';

export default function App() {
  const { result, stats, startDetection, stopDetection } = useGestureDetection();

  const handleVideoReady = useCallback(
    (video: HTMLVideoElement) => startDetection(video),
    [startDetection],
  );
  const handleError = useCallback(
    (msg: string) => { stopDetection(); console.error(msg); },
    [stopDetection],
  );

  return (
    <>
      {/* Animated background layers */}
      <div className={styles.bg} />
      <div className={`${styles.orb} ${styles.orbFire}`} />
      <div className={`${styles.orb} ${styles.orbWater}`} />
      <div className={`${styles.orb} ${styles.orbPurple}`} />
      <ParticleBackground />

      {/* Main layout */}
      <main className={styles.app}>
        {/* Left: webcam feed */}
        <section className={styles.cameraSection}>
          <CameraFeed onVideoReady={handleVideoReady} onError={handleError} />
        </section>

        {/* Right: info panel */}
        <aside className={styles.sidePanel}>
          {/* Title */}
          <div className={styles.titleCard}>
            <h1 className={styles.title}>Gesture Control</h1>
            <p className={styles.subtitle}>
              Real-time detection · MediaPipe + FastAPI + React
            </p>
          </div>

          {/* Live gesture result */}
          <GestureDisplay result={result} stats={stats} />

          {/* Reference table */}
          <GestureMap />
        </aside>
      </main>
    </>
  );
}
