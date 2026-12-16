import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MODULE_THEMES, ModuleKey } from "../moduleThemes";

export const AmbientShapes: React.FC<{ moduleKey?: ModuleKey }> = ({
  moduleKey = "sales",
}) => {
  const frame = useCurrentFrame();
  const theme = MODULE_THEMES[moduleKey];

  const drift1X = Math.sin(frame / 75) * 18;
  const drift1Y = Math.cos(frame / 65) * 22;
  const drift2X = Math.cos(frame / 85) * 20;
  const drift2Y = Math.sin(frame / 70) * 18;
  const rot = (frame * 0.12) % 360;

  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden", zIndex: 1 }}>
      {/* Soft Purple Orb Top-Left */}
      <div
        style={{
          position: "absolute",
          top: 260 + drift1Y,
          left: -120 + drift1X,
          width: 340,
          height: 340,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.accent}14 0%, transparent 70%)`,
        }}
      />

      {/* Subtle Teal Ring Bottom-Right */}
      <svg
        width="260"
        height="260"
        viewBox="0 0 260 260"
        style={{
          position: "absolute",
          bottom: 240 + drift2Y,
          right: -70 + drift2X,
          opacity: 0.14,
          transform: `rotate(${rot}deg)`,
        }}
      >
        <circle
          cx="130"
          cy="130"
          r="96"
          fill="none"
          stroke={theme.secondary}
          strokeWidth="2.5"
          strokeDasharray="14 12"
        />
      </svg>

      {/* Minimal Geometric Diamond */}
      <svg
        width="90"
        height="90"
        viewBox="0 0 90 90"
        style={{
          position: "absolute",
          bottom: 340 - drift1Y * 0.6,
          left: 72 + drift2X * 0.5,
          opacity: 0.1,
          transform: `rotate(${-rot * 0.7}deg)`,
        }}
      >
        <rect
          x="20"
          y="20"
          width="50"
          height="50"
          rx="12"
          fill="none"
          stroke={theme.accent}
          strokeWidth="2.5"
        />
      </svg>
    </AbsoluteFill>
  );
};
