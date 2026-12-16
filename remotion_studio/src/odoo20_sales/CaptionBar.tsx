import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_FAMILY, ODOO_PALETTE, SceneTheme } from "./theme";

export interface CaptionCue {
  startFrame: number;
  endFrame: number;
  text: string;
}

export interface CaptionBarProps {
  cues: readonly CaptionCue[];
  theme: SceneTheme;
}

export const CaptionBar: React.FC<CaptionBarProps> = ({ cues, theme }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const activeCue = cues.find(
    (cue) => frame >= cue.startFrame && frame <= cue.endFrame
  );

  if (!activeCue) {
    return null;
  }

  const fadeIn = spring({
    frame: frame - activeCue.startFrame,
    fps,
    config: { damping: 20, stiffness: 220, mass: 0.7 },
  });

  const fadeOut = interpolate(
    frame,
    [activeCue.endFrame - 6, activeCue.endFrame],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const opacity = Math.min(fadeIn, fadeOut);
  const translateY = interpolate(fadeIn, [0, 1], [14, 0]);

  const isDark = theme === "dark";

  return (
    <div
      dir="rtl"
      style={{
        position: "absolute",
        bottom: 150,
        left: 56,
        right: 56,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
        zIndex: 60,
        opacity,
        transform: `translateY(${translateY}px)`,
      }}
    >
      <div
        style={{
          fontFamily: FONT_FAMILY,
          fontWeight: 700,
          fontSize: 36,
          lineHeight: 1.45,
          textAlign: "center",
          padding: "18px 34px",
          borderRadius: 9999,
          maxWidth: 940,
          backgroundColor: isDark
            ? "rgba(255, 255, 255, 0.94)"
            : "rgba(31, 41, 55, 0.92)",
          color: isDark ? ODOO_PALETTE.textDark : ODOO_PALETTE.white,
          boxShadow: isDark
            ? "0 16px 40px rgba(0, 0, 0, 0.35)"
            : "0 16px 40px rgba(17, 24, 39, 0.22)",
          border: isDark
            ? "1px solid rgba(255, 255, 255, 0.6)"
            : "1px solid rgba(255, 255, 255, 0.12)",
        }}
      >
        {activeCue.text}
      </div>
    </div>
  );
};
