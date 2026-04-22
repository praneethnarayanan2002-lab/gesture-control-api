export type GestureLabel = 'fist' | 'open_palm' | 'peace' | '3_fingers' | 'unknown' | 'none';

export interface GestureResult {
  gesture: GestureLabel;
  confidence: number;
  action: string;
}

export interface GestureConfig {
  emoji: string;
  label: string;
  aura: 'fire' | 'water' | 'purple' | 'gold' | '';
  pill: 'fire' | 'water' | 'purple' | 'gold' | 'muted';
  icon: string;
  actionLabel: string;
}

export const GESTURE_CONFIG: Record<GestureLabel, GestureConfig> = {
  fist:       { emoji: '✊', label: 'FIST',      aura: 'fire',   pill: 'fire',   icon: '⏸', actionLabel: 'PAUSE'     },
  open_palm:  { emoji: '🖐', label: 'OPEN PALM', aura: 'water',  pill: 'water',  icon: '▶️', actionLabel: 'PLAY'      },
  peace:      { emoji: '✌️', label: 'PEACE',      aura: 'purple', pill: 'purple', icon: '🔊', actionLabel: 'VOLUME UP' },
  '3_fingers':{ emoji: '🤟', label: '3 FINGERS', aura: 'gold',   pill: 'gold',   icon: '⏭', actionLabel: 'NEXT'      },
  none:       { emoji: '✋', label: 'WAITING',   aura: '',       pill: 'muted',  icon: '—',  actionLabel: 'no action' },
  unknown:    { emoji: '🤔', label: 'UNKNOWN',   aura: '',       pill: 'muted',  icon: '?',  actionLabel: 'no action' },
};
