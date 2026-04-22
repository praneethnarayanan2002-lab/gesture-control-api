import { useEffect, useRef, useState } from 'react';
import styles from './CameraFeed.module.css';

interface CameraFeedProps {
  onVideoReady: (video: HTMLVideoElement) => void;
  onError: (msg: string) => void;
}

export default function CameraFeed({ onVideoReady, onError }: CameraFeedProps) {
  const videoRef  = useRef<HTMLVideoElement>(null);
  const [live, setLive] = useState(false);

  useEffect(() => {
    let stream: MediaStream;

    (async () => {
      try {
        stream = await navigator.mediaDevices.getUserMedia({
          video: { width: 640, height: 480, facingMode: 'user' },
        });
        const video = videoRef.current!;
        video.srcObject = stream;
        await video.play();
        setLive(true);
        onVideoReady(video);
      } catch {
        onError('Camera access denied or unavailable.');
      }
    })();

    return () => { stream?.getTracks().forEach(t => t.stop()); };
  }, [onVideoReady, onError]);

  return (
    <div className={styles.wrapper}>
      {/* Status badge */}
      <div className={styles.badge}>
        <span className={`${styles.dot} ${live ? styles.dotLive : ''}`} />
        <span>{live ? 'LIVE' : 'Starting…'}</span>
      </div>

      {/* Mirrored video */}
      <video
        ref={videoRef}
        className={styles.video}
        autoPlay
        playsInline
        muted
      />

      {/* Glass glare overlay */}
      <div className={styles.glare} />
    </div>
  );
}
