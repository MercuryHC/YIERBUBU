import type { Character, PawMotion } from '../bearScene';
import { deskIdlePoseAt, teaDurationMs, bobaDurationMs, type DeskIdlePose, type PhonePose } from '../idleActions';
import type { AiState } from './presentation';

// Reuse the renderer's head/gaze controls without the phone, sweat or idle lifecycle.
export function aiGesture(state: AiState, elapsed: number, reduced: boolean, character: Character = '一二'): {
  head: DeskIdlePose | null; left: PawMotion | null; right: PawMotion | null;
} {
  const t = reduced ? 0 : elapsed / 1000;
  const head: PhonePose = { hunch: 0, headExtraX: 0, headExtraY: 0, headExtraRot: 0,
    headSquash: 0, phoneLift: 0, phoneTiltExtra: 0, pawBlend: 0, gazeX: 0, gazeY: 0,
    browAlpha: 0, sweatBeat: 0, sweatOpacity: 0, shockAlpha: 0, thumbShift: 0 };
  const left = null, right = null;
  switch (state) {
    case 'waiting':
      return { head: deskIdlePoseAt(character === '布布' ? 'boba' : 'tea',
        reduced ? 2500 : elapsed % (character === '布布' ? bobaDurationMs : teaDurationMs), reduced), left, right };
    case 'stopped':
    case 'success':
      return { head: character === '布布' ? deskIdlePoseAt('phone', elapsed, reduced) : null, left, right };
    case 'error':
      head.headExtraRot = Math.sin(t * 7) * .09;
      head.headExtraX = Math.sin(t * 7) * 5;
      head.browAlpha = 1; head.shockAlpha = 1;
      break;
    default: return { head: null, left, right };
  }
  return { head: { kind: 'phone', pose: head }, left, right };
}
