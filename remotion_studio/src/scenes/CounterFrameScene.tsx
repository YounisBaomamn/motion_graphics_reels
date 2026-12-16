import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "../brandIdentities";

export interface CounterSlide {
  category: string;
  title: string;
  exampleHeader: string;
  exampleBody: string;
}

export const CounterFrameScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  slides: CounterSlide[];
  totalSteps?: number;
  isPortrait: boolean;
}> = ({ palette, springConfig, slides, totalSteps = 10, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const segment = Math.max(1, Math.floor(durationInFrames / Math.max(1, slides.length)));
  const activeIdx = Math.min(slides.length - 1, Math.floor(frame / segment));
  const localFrame = Math.max(0, frame - activeIdx * segment);
  const slideSpring = spring({ frame: localFrame, fps, config: springConfig });

  const current = slides[activeIdx];
  const counterLabel = `${String(activeIdx + 1).padStart(2, "0")} / ${String(slides.length).padStart(2, "0")}`;

  const isDark = palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  const cardBg = isDark ? palette.surface : "#FFFFFF";
  const cardText = palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "space-between",
        alignItems: "center",
        padding: isPortrait ? "140px 56px 180px" : "80px 140px 100px",
        direction: "rtl",
      }}
    >
      {/* Top Counter & Category Header */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1240,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: `2px solid ${palette.border}`,
          paddingBottom: 18,
        }}
      >
        <span
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 700,
            fontSize: 26,
            color: palette.accentPrimary,
          }}
        >
          {current.category}
        </span>
        <span
          style={{
            fontFamily: "monospace",
            fontWeight: 800,
            fontSize: 28,
            color: palette.textPrimary,
            direction: "ltr",
          }}
        >
          {counterLabel}
        </span>
      </div>

      {/* Main Title */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 58 : 62,
          color: palette.textPrimary,
          textAlign: "center",
          opacity: slideSpring,
          transform: `translateY(${interpolate(slideSpring, [0, 1], [24, 0])}px)`,
        }}
      >
        {current.title}
      </div>

      {/* Fixed Browser Example Mockup */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1140,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.border}`,
          boxShadow: "0 24px 60px rgba(0,0,0,0.12)",
          overflow: "hidden",
          transform: `scale(${interpolate(slideSpring, [0, 1], [0.95, 1])})`,
        }}
      >
        <div
          style={{
            height: 46,
            backgroundColor: palette.surfaceMuted,
            borderBottom: `1px solid ${palette.border}`,
            padding: "0 20px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            direction: "ltr",
          }}
        >
          <div style={{ display: "flex", gap: 8 }}>
            <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: "#E4E4E7" }} />
            <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: "#E4E4E7" }} />
            <div style={{ width: 12, height: 12, borderRadius: 99, backgroundColor: "#E4E4E7" }} />
          </div>
          <span style={{ fontFamily: "monospace", fontSize: 18, color: palette.textMuted }}>
            UI EXAMPLE
          </span>
        </div>

        <div
          style={{
            padding: isPortrait ? "56px 40px" : "48px 56px",
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: isPortrait ? 40 : 44,
              color: palette.accentPrimary,
              marginBottom: 14,
            }}
          >
            {current.exampleHeader}
          </div>
          <div
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 600,
              fontSize: isPortrait ? 28 : 30,
              color: cardText,
              opacity: 0.85,
            }}
          >
            {current.exampleBody}
          </div>
        </div>
      </div>

      {/* Bottom Segmented Progress Bar */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1240,
          display: "flex",
          gap: 10,
          direction: "ltr",
        }}
      >
        {Array.from({ length: totalSteps }).map((_, i) => {
          const filledThreshold = Math.ceil(((activeIdx + 1) / slides.length) * totalSteps);
          const isFilled = i < filledThreshold;
          return (
            <div
              key={i}
              style={{
                flex: 1,
                height: 8,
                borderRadius: 99,
                backgroundColor: isFilled ? palette.accentPrimary : palette.border,
              }}
            />
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
