import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "../brandIdentities";

export const WebZoomHighlightScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  headlinePrefix: string;
  headlineHighlight: string;
  repoUrl: string;
  cardTitle: string;
  cardBody: string;
  floatingTags: string[];
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  headlinePrefix,
  headlineHighlight,
  repoUrl,
  cardTitle,
  cardBody,
  floatingTags,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pageEnter = spring({ frame, fps, config: springConfig });
  const zoomEnter = spring({
    frame: Math.max(0, frame - 14),
    fps,
    config: springConfig,
  });
  const underlineDash = interpolate(frame, [16, 36], [420, 0], {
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
        padding: isPortrait ? "0 50px" : "0 120px",
        direction: "rtl",
      }}
    >
      {/* Headline with Hand-drawn SVG Underline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 56 : 64,
          color: palette.textPrimary,
          marginBottom: 46,
          textAlign: "center",
          opacity: pageEnter,
        }}
      >
        <span>{headlinePrefix} </span>
        <span style={{ position: "relative", color: palette.accentPrimary, display: "inline-block" }}>
          {headlineHighlight}
          <svg
            viewBox="0 0 320 28"
            style={{
              position: "absolute",
              left: 0,
              bottom: -14,
              width: "100%",
              height: 22,
            }}
            preserveAspectRatio="none"
          >
            <path
              d="M 8 18 Q 160 4 312 16"
              fill="none"
              stroke={palette.accentPrimary}
              strokeWidth="6"
              strokeLinecap="round"
              strokeDasharray="420"
              strokeDashoffset={underlineDash}
            />
          </svg>
        </span>
      </div>

      {/* Background Dimmed Web Page + Zoomed Floating Card */}
      <div style={{ position: "relative", width: "100%", maxWidth: isPortrait ? 900 : 1220 }}>
        {/* Back Web Window */}
        <div
          style={{
            backgroundColor: palette.surfaceMuted,
            borderRadius: palette.cornerRadius,
            border: `2px solid ${palette.border}`,
            padding: 32,
            opacity: interpolate(zoomEnter, [0, 1], [0.95, 0.45]),
            transform: `scale(${interpolate(zoomEnter, [0, 1], [1, 0.96])})`,
            direction: "ltr",
          }}
        >
          <div style={{ fontFamily: "monospace", fontSize: 20, color: palette.textMuted, marginBottom: 18 }}>
            {repoUrl}
          </div>
          <div style={{ height: 18, width: "60%", backgroundColor: palette.border, borderRadius: 8, marginBottom: 14 }} />
          <div style={{ height: 18, width: "85%", backgroundColor: palette.border, borderRadius: 8, marginBottom: 14 }} />
          <div style={{ height: 18, width: "70%", backgroundColor: palette.border, borderRadius: 8, marginBottom: 14 }} />
          <div style={{ height: 18, width: "50%", backgroundColor: palette.border, borderRadius: 8 }} />
        </div>

        {/* Zoomed Floating Highlight Card */}
        <div
          style={{
            position: "relative",
            marginTop: -90,
            marginRight: isPortrait ? 18 : 44,
            marginLeft: isPortrait ? 18 : 44,
            backgroundColor: cardBg,
            borderRadius: palette.cornerRadius + 4,
            border: `2.5px solid ${palette.accentPrimary}`,
            boxShadow: "0 30px 70px rgba(0,0,0,0.22)",
            padding: isPortrait ? "38px 36px" : "42px 48px",
            transform: `scale(${interpolate(zoomEnter, [0, 1], [0.85, 1.03])}) translateY(${interpolate(zoomEnter, [0, 1], [30, 0])}px)`,
            opacity: zoomEnter,
          }}
        >
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: isPortrait ? 38 : 42,
              color: cardText,
              marginBottom: 14,
            }}
          >
            {cardTitle}
          </div>
          <div
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 600,
              fontSize: isPortrait ? 27 : 29,
              color: palette.textMuted,
              lineHeight: 1.55,
            }}
          >
            {cardBody}
          </div>

          {/* Floating Dark Pill Badges */}
          <div
            style={{
              display: "flex",
              flexWrap: "wrap",
              gap: 12,
              marginTop: 24,
            }}
          >
            {floatingTags.map((tag, idx) => {
              const tagEnter = spring({
                frame: Math.max(0, frame - (22 + idx * 6)),
                fps,
                config: springConfig,
              });
              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: "#111827",
                    color: "#FFFFFF",
                    padding: "10px 24px",
                    borderRadius: 999,
                    fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                    fontWeight: 700,
                    fontSize: 24,
                    opacity: tagEnter,
                    transform: `scale(${interpolate(tagEnter, [0, 1], [0.7, 1])})`,
                  }}
                >
                  {tag}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
