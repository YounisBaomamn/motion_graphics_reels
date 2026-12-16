import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Check, Code2, Cpu, Layers, PenTool, Sparkles, Terminal } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export interface BentoToolItem {
  num: string;
  label: string;
}

export const BentoGridScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  titlePrefix: string;
  titleHighlight: string;
  tools: BentoToolItem[];
  bottomPills: string[];
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  titlePrefix,
  titleHighlight,
  tools,
  bottomPills,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: springConfig });
  const icons = [Sparkles, Layers, PenTool, Terminal, Code2, Cpu];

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
      {/* Top Headline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 58 : 64,
          color: "#F8FAFC",
          marginBottom: 42,
          textAlign: "center",
          opacity: headerEnter,
          transform: `translateY(${interpolate(headerEnter, [0, 1], [-24, 0])}px)`,
        }}
      >
        <span style={{ color: palette.accentPrimary }}>{titleHighlight} </span>
        <span>{titlePrefix}</span>
      </div>

      {/* 2x3 Bento Grid */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 840 : 1080,
          display: "grid",
          gridTemplateColumns: isPortrait ? "1fr 1fr" : "1fr 1fr 1fr",
          gap: 20,
        }}
      >
        {tools.map((tool, idx) => {
          const itemSpring = spring({
            frame: Math.max(0, frame - (8 + idx * 5)),
            fps,
            config: springConfig,
          });
          const IconComp = icons[idx % icons.length];
          const isFeatured = idx === 0;

          return (
            <div
              key={idx}
              style={{
                position: "relative",
                backgroundColor: isFeatured ? "#1F242D" : "#1A1D24",
                borderRadius: 24,
                border: `2px solid ${isFeatured ? palette.accentPrimary : "#2A2F3A"}`,
                padding: isPortrait ? "28px 22px" : "28px 24px",
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: 16,
                opacity: itemSpring,
                transform: `scale(${interpolate(itemSpring, [0, 1], [0.82, 1])}) translateY(${interpolate(itemSpring, [0, 1], [24, 0])}px)`,
              }}
            >
              <span
                style={{
                  position: "absolute",
                  top: 14,
                  left: 18,
                  fontFamily: "monospace",
                  fontWeight: 700,
                  fontSize: 18,
                  color: palette.accentPrimary,
                }}
              >
                {tool.num}
              </span>

              <div
                style={{
                  width: 64,
                  height: 64,
                  borderRadius: 18,
                  backgroundColor: isFeatured ? palette.accentPrimary : "#262B36",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <IconComp size={34} color={isFeatured ? "#FFFFFF" : palette.accentPrimary} />
              </div>

              <span
                style={{
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 700,
                  fontSize: 25,
                  color: "#F1F5F9",
                  direction: "ltr",
                }}
              >
                {tool.label}
              </span>
            </div>
          );
        })}
      </div>

      {/* Bottom Check Pills */}
      <div
        style={{
          display: "flex",
          gap: 20,
          marginTop: 38,
        }}
      >
        {bottomPills.map((pill, idx) => {
          const pillSpring = spring({
            frame: Math.max(0, frame - (40 + idx * 8)),
            fps,
            config: springConfig,
          });
          return (
            <div
              key={idx}
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: "14px 32px",
                borderRadius: 999,
                border: `2px solid ${palette.accentPrimary}`,
                backgroundColor: `${palette.accentPrimary}18`,
                color: "#FFFFFF",
                fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                fontWeight: 700,
                fontSize: 28,
                opacity: pillSpring,
                transform: `scale(${interpolate(pillSpring, [0, 1], [0.75, 1])})`,
              }}
            >
              <span>{pill}</span>
              <div
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: 99,
                  backgroundColor: palette.accentPrimary,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                <Check size={18} color="#FFFFFF" />
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
