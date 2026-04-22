import styles from './GestureMap.module.css';
import { GESTURE_CONFIG, GestureLabel } from '../types/gesture';

const ROWS: { gesture: GestureLabel; pillClass: string }[] = [
  { gesture: 'fist',      pillClass: 'fire'   },
  { gesture: 'open_palm', pillClass: 'water'  },
  { gesture: 'peace',     pillClass: 'purple' },
  { gesture: '3_fingers', pillClass: 'gold'   },
];

export default function GestureMap() {
  return (
    <div className={styles.card}>
      <h3 className={styles.heading}>Gesture Map</h3>
      {ROWS.map(({ gesture, pillClass }) => {
        const cfg = GESTURE_CONFIG[gesture];
        return (
          <div className={styles.row} key={gesture}>
            <div className={styles.left}>
              <span className={styles.emo}>{cfg.emoji}</span>
              <span className={styles.label}>{cfg.label}</span>
            </div>
            <span className={`${styles.pill} ${styles[`pill_${pillClass}`]}`}>
              {cfg.actionLabel}
            </span>
          </div>
        );
      })}
    </div>
  );
}
