import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Film } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export const ExportTimelineScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  headlinePrefix: string;
  headlineHighlight: string;
  codeSnippet: string[];
  frameLabels: string[];
  exportLabel: string;
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  headlinePrefix,
  headlineHighlight,
  codeSnippet,
  frameLabels,
  exportLabel,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: springConfig });
  const exportPct = Math.round(
    interpolate(frame, [20, 78], [0, 100], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  return (
    <AbsoluteFill
      style={{
        backgroundColor: "#14161A",
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 52px" : "0 140px",
        direction: "rtl",
      }}
    >
      {/* Headline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 56 : 62,
          color: "#F8FAFC",
          marginBottom: 38,
          opacity: enter,
        }}
      >
        <span>{headlinePrefix} </span>
        <span style={{ color: palette.accentPrimary }}>{headlineHighlight}</span>
      </div>

      {/* Main Container */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 860 : 1080,
          backgroundColor: "#1C1F26",
          borderRadius: 28,
          border: "2px solid #2D323E",
          padding: isPortrait ? "34px 30px" : "36px 44px",
          display: "flex",
          flexDirection: "column",
          gap: 28,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [34, 0])}px)`,
        }}
      >
        {/* Top HTML / TSX Code Snippet */}
        <div
          style={{
            backgroundColor: "#121418",
            borderRadius: 18,
            border: "1px solid #2A2F3A",
            padding: "22px 26px",
            direction: "ltr",
            position: "relative",
          }}
        >
          <span
            style={{
              position: "absolute",
              top: 14,
              right: 16,
              backgroundColor: palette.accentPrimary,
              color: "#FFFFFF",
              padding: "4px 14px",
              borderRadius: 999,
              fontFamily: "monospace",
              fontWeight: 700,
              fontSize: 16,
            }}
          >
            TSX / HTML
          </span>
          {codeSnippet.map((line, i) => (
            <div
              key={i}
              style={{
                fontFamily: "monospace",
                fontSize: isPortrait ? 22 : 24,
                color: i === 1 ? "#FDE68A" : "#94A3B8",
                lineHeight: 1.6,
              }}
            >
              {line}
            </div>
          ))}
        </div>

        {/* Filmstrip Preview Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr 1fr",
            gap: 16,
            direction: "ltr",
          }}
        >
          {frameLabels.map((lbl, idx) => {
            const thumbEnter = spring({
              frame: Math.max(0, frame - (14 + idx * 8)),
              fps,
              config: springConfig,
            });
            return (
              <div
                key={idx}
                style={{
                  backgroundColor: "#F8FAFC",
                  borderRadius: 14,
                  padding: "20px 14px",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 10,
                  border: `2px solid ${palette.accentPrimary}`,
                  opacity: thumbEnter,
                  transform: `scale(${interpolate(thumbEnter, [0, 1], [0.85, 1])})`,
                }}
              >
                <Film size={28} color={palette.accentPrimary} />
                <span
                  style={{
                    fontFamily: "CairoArabic, sans-serif",
                    fontWeight: 700,
                    fontSize: 20,
                    color: "#0F172A",
                  }}
                >
                  {lbl}
                </span>
              </div>
            );
          })}
        </div>

        {/* Export Progress Bar */}
        <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: 24,
              color: "#E2E8F0",
            }}
          >
            <span>{exportLabel}</span>
            <span style={{ fontFamily: "monospace", color: palette.accentPrimary }}>
              {exportPct}%
            </span>
          </div>
          <div
            style={{
              width: "100%",
              height: 14,
              borderRadius: 99,
              backgroundColor: "#262B36",
              overflow: "hidden",
              direction: "ltr",
            }}
          >
            <div
              style={{
                width: `${exportPct}%`,
                height: "100%",
                borderRadius: 99,
                backgroundColor: palette.accentPrimary,
              }}
            />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
