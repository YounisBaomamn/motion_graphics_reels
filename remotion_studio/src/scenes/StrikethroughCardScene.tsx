import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "../brandIdentities";

export const StrikethroughCardScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  oldLabel: string;
  newPill: string;
  headline: string;
  subline: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, oldLabel, newPill, headline, subline, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardEnter = spring({ frame, fps, config: springConfig });
  const strikeProgress = interpolate(frame, [16, 30], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const pillEnter = spring({
    frame: Math.max(0, frame - 26),
    fps,
    config: springConfig,
  });
  const textEnter = spring({
    frame: Math.max(0, frame - 34),
    fps,
    config: springConfig,
  });

  const isDark = palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  const cardBg = isDark ? palette.surface : "#FFFFFF";
  const cardText = palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 60px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 860 : 1120,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius + 6,
          border: `2px solid ${palette.border}`,
          boxShadow: "0 24px 60px rgba(0,0,0,0.1)",
          padding: isPortrait ? "52px 44px" : "56px 64px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 28,
          opacity: cardEnter,
          transform: `translateY(${interpolate(cardEnter, [0, 1], [50, 0])}px) scale(${interpolate(cardEnter, [0, 1], [0.94, 1])})`,
        }}
      >
        {/* Old label with animated strikethrough */}
        <div
          style={{
            position: "relative",
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "8px 18px",
          }}
        >
          <span
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: isPortrait ? 52 : 58,
              color: palette.textMuted,
              opacity: interpolate(strikeProgress, [0, 100], [1, 0.5]),
            }}
          >
            {oldLabel}
          </span>
          <div
            style={{
              position: "absolute",
              left: 0,
              top: "52%",
              height: 6,
              borderRadius: 99,
              width: `${strikeProgress}%`,
              backgroundColor: palette.accentPrimary,
            }}
          />
        </div>

        {/* New Pill Replacement */}
        <div
          style={{
            backgroundColor: palette.accentPrimary,
            color: "#FFFFFF",
            padding: isPortrait ? "16px 40px" : "18px 48px",
            borderRadius: 999,
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 700,
            fontSize: isPortrait ? 34 : 38,
            boxShadow: `0 14px 32px ${palette.accentPrimary}44`,
            opacity: pillEnter,
            transform: `scale(${interpolate(pillEnter, [0, 1], [0.75, 1])}) translateY(${interpolate(pillEnter, [0, 1], [20, 0])}px)`,
          }}
        >
          {newPill}
        </div>
      </div>

      {/* Bottom Headline */}
      <div
        style={{
          marginTop: 46,
          textAlign: "center",
          opacity: textEnter,
          transform: `translateY(${interpolate(textEnter, [0, 1], [24, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 56 : 62,
            color: palette.textPrimary,
            lineHeight: 1.25,
          }}
        >
          {headline}
        </div>
        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 30 : 34,
            color: isDark ? palette.textMuted : cardText,
            opacity: 0.78,
            marginTop: 12,
          }}
        >
          {subline}
        </div>
      </div>
    </AbsoluteFill>
  );
};
