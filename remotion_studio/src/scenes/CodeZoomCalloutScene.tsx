import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "../brandIdentities";

export const CodeZoomCalloutScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  fileName: string;
  codeLines: string[];
  highlightLineIndex: number;
  calloutTitle: string;
  calloutDesc: string;
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  fileName,
  codeLines,
  highlightLineIndex,
  calloutTitle,
  calloutDesc,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const winEnter = spring({ frame, fps, config: springConfig });
  const calloutEnter = spring({
    frame: Math.max(0, frame - 22),
    fps,
    config: springConfig,
  });
  const ovalProgress = interpolate(frame, [16, 36], [600, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isDark = palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  const cardBg = isDark ? palette.surface : "#FFFFFF";
  const cardText = palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 48px" : "0 120px",
      }}
    >
      {/* Code Editor Window */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 940 : 1260,
          backgroundColor: "#161B22",
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.accentPrimary}55`,
          boxShadow: "0 28px 70px rgba(0,0,0,0.28)",
          overflow: "hidden",
          opacity: winEnter,
          transform: `translateY(${interpolate(winEnter, [0, 1], [50, 0])}px) scale(${interpolate(winEnter, [0, 1], [0.94, 1])})`,
        }}
      >
        {/* Mac Header */}
        <div
          style={{
            height: 54,
            backgroundColor: "#0D1117",
            padding: "0 24px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            borderBottom: "1px solid #30363D",
          }}
        >
          <div style={{ display: "flex", gap: 10 }}>
            <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#FF5F56" }} />
            <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#FFBD2E" }} />
            <div style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#27C93F" }} />
          </div>
          <span style={{ color: "#8B949E", fontFamily: "monospace", fontSize: 20 }}>
            {fileName}
          </span>
          <div style={{ width: 50 }} />
        </div>

        {/* Code Lines */}
        <div style={{ padding: isPortrait ? "34px 28px" : "36px 40px", direction: "ltr" }}>
          {codeLines.map((line, idx) => {
            const isHighlighted = idx === highlightLineIndex;
            return (
              <div
                key={idx}
                style={{
                  position: "relative",
                  display: "flex",
                  alignItems: "center",
                  gap: 22,
                  padding: "12px 18px",
                  borderRadius: 12,
                  backgroundColor: isHighlighted ? `${palette.accentPrimary}26` : "transparent",
                  marginBottom: 8,
                }}
              >
                <span style={{ color: "#6E7681", fontFamily: "monospace", fontSize: 22, width: 32 }}>
                  0{idx + 1}
                </span>
                <span
                  style={{
                    color: isHighlighted ? "#FFFFFF" : "#C9D1D9",
                    fontFamily: "monospace",
                    fontWeight: isHighlighted ? 700 : 400,
                    fontSize: isPortrait ? 25 : 27,
                  }}
                >
                  {line}
                </span>

                {/* Hand-drawn Animated Oval around highlighted line */}
                {isHighlighted && (
                  <svg
                    viewBox="0 0 600 64"
                    style={{
                      position: "absolute",
                      left: 56,
                      top: -4,
                      width: "88%",
                      height: 66,
                      pointerEvents: "none",
                    }}
                    preserveAspectRatio="none"
                  >
                    <ellipse
                      cx="300"
                      cy="32"
                      rx="290"
                      ry="26"
                      fill="none"
                      stroke={palette.accentPrimary}
                      strokeWidth="4"
                      strokeDasharray="600"
                      strokeDashoffset={ovalProgress}
                    />
                  </svg>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Floating Arabic Callout Card */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 860 : 1080,
          marginTop: 28,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius - 4,
          borderRight: `8px solid ${palette.accentPrimary}`,
          boxShadow: "0 18px 40px rgba(0,0,0,0.12)",
          padding: "26px 34px",
          direction: "rtl",
          opacity: calloutEnter,
          transform: `translateY(${interpolate(calloutEnter, [0, 1], [35, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 34 : 36,
            color: palette.accentPrimary,
            marginBottom: 6,
          }}
        >
          {calloutTitle}
        </div>
        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 26 : 28,
            color: cardText,
          }}
        >
          {calloutDesc}
        </div>
      </div>
    </AbsoluteFill>
  );
};
