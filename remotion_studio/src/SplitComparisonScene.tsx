import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "./brandIdentities";

export const SplitComparisonScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  beforeTitle: string;
  beforeItems: string[];
  afterTitle: string;
  afterItems: string[];
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  beforeTitle,
  beforeItems,
  afterTitle,
  afterItems,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftEnter = spring({ frame, fps, config: springConfig });
  const rightEnter = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: springConfig,
  });

  const cardBg =
    palette.name === "satr_teal_gold" || palette.name === "espresso_luxury"
      ? palette.surface
      : "#FFFFFF";
  const cardText =
    palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 54px" : "0 120px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: isPortrait ? "column" : "row",
          gap: isPortrait ? 28 : 40,
          width: "100%",
          maxWidth: isPortrait ? 940 : 1560,
        }}
      >
        {/* Before Card */}
        <div
          style={{
            flex: 1,
            backgroundColor: palette.surfaceMuted,
            borderRadius: palette.cornerRadius,
            border: `2px solid ${palette.border}`,
            padding: isPortrait ? "36px 38px" : "48px 44px",
            opacity: leftEnter,
            transform: `translateY(${interpolate(leftEnter, [0, 1], [40, 0])}px)`,
          }}
        >
          <div
            style={{
              display: "inline-block",
              padding: "6px 18px",
              borderRadius: 999,
              backgroundColor: "#FEE2E2",
              color: "#DC2626",
              fontFamily: "IBMPlexSansArabic, sans-serif",
              fontWeight: 700,
              fontSize: 24,
              marginBottom: 18,
            }}
          >
            قبل
          </div>
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: isPortrait ? 44 : 46,
              color: cardText,
              marginBottom: 20,
            }}
          >
            {beforeTitle}
          </div>
          {beforeItems.map((item, idx) => (
            <div
              key={idx}
              style={{
                fontFamily: "CairoArabic, sans-serif",
                fontWeight: 600,
                fontSize: isPortrait ? 30 : 32,
                color: palette.textMuted,
                marginBottom: 12,
                display: "flex",
                alignItems: "center",
                gap: 12,
              }}
            >
              <span style={{ color: "#DC2626", fontWeight: 700 }}>✕</span>
              <span>{item}</span>
            </div>
          ))}
        </div>

        {/* After Card */}
        <div
          style={{
            flex: 1,
            backgroundColor: cardBg,
            borderRadius: palette.cornerRadius,
            border: `2.5px solid ${palette.accentPrimary}`,
            boxShadow: `0 22px 50px ${palette.accentPrimary}28`,
            padding: isPortrait ? "36px 38px" : "48px 44px",
            opacity: rightEnter,
            transform: `translateY(${interpolate(rightEnter, [0, 1], [40, 0])}px) scale(${interpolate(rightEnter, [0, 1], [0.95, 1])})`,
          }}
        >
          <div
            style={{
              display: "inline-block",
              padding: "6px 18px",
              borderRadius: 999,
              backgroundColor: palette.accentSoft,
              color: palette.accentPrimary,
              fontFamily: "IBMPlexSansArabic, sans-serif",
              fontWeight: 700,
              fontSize: 24,
              marginBottom: 18,
            }}
          >
            بعد
          </div>
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: isPortrait ? 44 : 46,
              color: cardText,
              marginBottom: 20,
            }}
          >
            {afterTitle}
          </div>
          {afterItems.map((item, idx) => (
            <div
              key={idx}
              style={{
                fontFamily: "CairoArabic, sans-serif",
                fontWeight: 700,
                fontSize: isPortrait ? 30 : 32,
                color: cardText,
                marginBottom: 12,
                display: "flex",
                alignItems: "center",
                gap: 12,
              }}
            >
              <span style={{ color: palette.success, fontWeight: 700 }}>✓</span>
              <span>{item}</span>
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
