import { MathUtils } from 'three'
import type { Act } from '../StreetPeople'

/* What the people of the cities do. The names are given in blender/ride/cities. */
const { sin } = Math
const during = (t: number, a: number, b: number, ease = 0.7) => MathUtils.smoothstep(t, a, a + ease) * (1 - MathUtils.smoothstep(t, b - ease, b))

/** Bows and waves the other one in: "pehle aap". Two of them take turns, so nobody ever goes. */
const insist = (shift: number): Act => (p, t) => {
  const bow = during((t + shift) % 7, 0.3, 3.4, 0.8)
  p.torso.rotation.set(-0.2 * bow, 0.04 * sin(t * 0.7), 0)
  p.head.rotation.set(-0.12 * bow, 0.1 * sin(t * 0.5) * (1 - bow), 0.05 * sin(t * 3) * (1 - bow))
  p.right.reach(-0.12 * bow, 0.08 * bow + 0.02 * sin(t * 5) * bow, 0.1 * bow)
  p.left.reach(0, 0.02 * bow, 0)
}

export const RIDE_ACTS: Record<string, Act> = {
  /** Sells from a cart or a counter: picks something up, hands it over. */
  vendor(p, t) {
    const c = t % 8, give = during(c, 1, 4.4, 1), stir = during(c, 4.4, 8.6, 0.8)
    p.torso.rotation.set(-0.06 * give, 0.1 * sin(t * 0.5), 0)
    p.head.rotation.set(0.1 - 0.12 * give, 0.12 * sin(t * 0.4) + 0.12 * give, 0)
    p.right.reach(0.1 * give, 0.1 * give + 0.03 * sin(t * 4) * stir, 0.09 * give + 0.04 * sin(t * 4 + 1) * stir)
    p.left.reach(0.04 * sin(t * 2.6) * stir, 0.025 * sin(t * 5) * stir, 0.03 * sin(t * 2.6 + 1) * stir)
  },
  talker(p, t) {
    const c = t % 9, talk = during(c, 0.4, 5.6)
    p.torso.rotation.set(0, 0.06 * sin(t * 0.6), 0.015 * sin(t * 0.8))
    p.head.rotation.set(0.05 * sin(t * 4.4) * talk, 0.12 * sin(t * 0.5), 0.05 * sin(t * 2.3) * talk)
    p.right.reach(-0.05 * talk * sin(t * 2.7), 0.05 * talk + 0.05 * sin(t * 5) * talk, 0.05 * talk)
    p.left.reach(0, 0.01 * sin(t * 1.4), 0)
  },
  /** Reads; now and then he looks up over his paper at the auto. */
  reader(p, t) {
    const up = during(t % 11, 6, 9, 0.6)
    p.torso.rotation.set(0.012 * sin(t * 1.1), 0, 0)
    p.head.rotation.set(-0.3 * up, 0.12 * sin(t * 0.45) * (1 - up) - 0.35 * up, 0)
    p.right.reach(0, 0.008 * sin(t * 1.3), 0)
    p.left.reach(0, 0.008 * sin(t * 1.3), 0)
  },
  sitter(p, t) {
    // Lifts his glass of tea to his mouth
    const sip = during(t % 9, 2, 5.4, 1.1)
    p.torso.rotation.set(0.015 * sin(t * 1.1), 0.05 * sin(t * 0.4), 0)
    p.head.rotation.set(-0.12 * sip, 0.25 * sin(t * 0.32) * (1 - sip), 0)
    p.right.reach(0.02 * sip, 0.22 * sip, -0.08 * sip)
    p.left.reach(0, 0, 0)
  },
  aapA: insist(0),
  aapB: insist(3.5),
  /** Lines up the striker, holds his breath, flicks. */
  striker(p, t) {
    const c = t % 6, aim = during(c, 0.6, 3.6, 0.9), flick = during(c, 3.3, 3.75, 0.12), wait = during(c, 3.9, 6.2, 0.6)
    p.torso.rotation.set(-0.22 * aim, 0.05 * sin(t * 1.3) * aim, 0)
    p.head.rotation.set(0.1 * aim, 0.12 * sin(t * 1.7) * aim + 0.3 * sin(t * 1.1) * wait, 0)
    p.right.reach(0.05 * sin(t * 1.6) * aim, 0.02 * aim, 0.05 * aim + 0.1 * flick)
    p.left.reach(0, 0.01 * sin(t * 1.2), 0)
  },
  idler(p, t) {
    p.torso.rotation.set(0, 0.07 * sin(t * 0.45), 0.02 * sin(t * 0.7))
    p.head.rotation.set(0, 0.4 * sin(t * 0.33), 0)
    p.right.reach(0, 0.012 * sin(t * 1.2), 0.02 * sin(t * 0.7))
    p.left.reach(0, 0.012 * sin(t * 1.2 + 1), 0)
  },
  porter(p, t) {
    p.torso.rotation.set(0, 0.03 * sin(t * 0.8), 0.018 * sin(t * 1.1))
    p.head.rotation.set(0, 0, 0)
    p.right.reach(0, 0, 0)
    p.left.reach(0, 0.02 * sin(t * 1.3), 0.03 * sin(t * 0.9))
  },
}
