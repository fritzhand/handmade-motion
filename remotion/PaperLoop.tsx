/**
 * The demo loop: a Lottie ball bouncing on a hand-drawn floor, on paper.
 * What keeps it from looking generated:
 *  - "boil": every line is re-wobbled every 3 frames (on threes), the way hand-traced cel art shimmers
 *  - paper grain and an uneven ink edge instead of flat fills and perfect vectors
 *  - a held, imperfect frame rate for the drawn layer while the Lottie keeps its smooth timing
 */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import bounce from "./bounce.json";

const INK = "#211f1f";
const PAPER = "#f3ede2";

export const PaperLoop: React.FC = () => {
  const frame = useCurrentFrame();
  const boil = Math.floor(frame / 3) % 4; // four drawings, cycled on threes, so the loop is seamless
  const filter = `url(#boil${boil})`;
  // the shadow tracks the ball: small and faint at the top of the bounce, wide and dark on contact
  const phase = (frame % 48) / 48;
  const height = Math.abs(Math.cos(Math.PI * phase));
  return (
    <AbsoluteFill style={{ background: PAPER }}>
      <svg width={1080} height={1080} style={{ position: "absolute" }}>
        <defs>
          {[0, 1, 2, 3].map((s) => (
            <filter id={`boil${s}`} key={s}>
              <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={2} seed={s * 7 + 3} />
              <feDisplacementMap in="SourceGraphic" scale={6} />
            </filter>
          ))}
          <filter id="grain">
            <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={3} seed={2} />
            <feColorMatrix values="0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 0 0.25  0 0 0 0.18 0" />
          </filter>
        </defs>
        <g filter={filter} stroke={INK} strokeWidth={7} strokeLinecap="round" fill="none">
          <path d="M150 860 C 360 846, 700 874, 930 856" />
          <path d="M210 900 L 270 900 M 420 905 L 520 902 M 760 898 L 830 900" strokeWidth={4} />
          <ellipse cx={540} cy={858} rx={70 + 60 * (1 - height)} ry={12} fill={INK}
                   opacity={0.12 + 0.2 * (1 - height)} stroke="none" />
        </g>
        <g filter={filter}>
          <text x={540} y={110} textAnchor="middle" fontFamily="Georgia, serif" fontStyle="italic"
                fontSize={64} fill={INK}>boing.</text>
        </g>
      </svg>
      <AbsoluteFill style={{ filter: `url(#boil${boil})` }}>
        <Lottie animationData={bounce as LottieAnimationData} style={{ width: 1080, height: 1080 }} />
      </AbsoluteFill>
      <svg width={1080} height={1080} style={{ position: "absolute", mixBlendMode: "multiply" }}>
        <rect width={1080} height={1080} filter="url(#grain)" />
      </svg>
    </AbsoluteFill>
  );
};
