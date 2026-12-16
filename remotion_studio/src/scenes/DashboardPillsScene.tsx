import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Activity, BarChart3, CheckSquare } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export interface GaugeMetric {
  label: string;
  percent: number;
}

export const DashboardPillsScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  title: string;
  sidePills: string[];
  gauges: GaugeMetric[];
  isPortrait: boolean;
}> = ({ palette, springConfig, title, sidePills, gauges, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const boardEnter = spring({ frame, fps, config: springConfig });

  const isDark = palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  const cardBg = isDark ? palette.surface : "#FFFFFF";
  const cardText = palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 44px" : "0 100px",
        direction: "rtl",
      }}
    >
      {/* Header Title */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 50 : 54,
          color: palette.textPrimary,
          marginBottom: 34,
          textAlign: "center",
          opacity: boardEnter,
        }}
      >
        {title}
      </div>

      {/* Dashboard + Pop-out Side Pills */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 940 : 1380,
          display: "flex",
          flexDirection: isPortrait ? "column" : "row",
          alignItems: "center",
          gap: 28,
        }}
      >
        {/* Stacked Side Pills */}
        <div
          style={{
            display: "flex",
            flexDirection: isPortrait ? "row" : "column",
            flexWrap: "wrap",
            justifyContent: "center",
            gap: 16,
            minWidth: isPortrait ? "100%" : 300,
          }}
        >
          {sidePills.map((pill, idx) => {
            const pillEnter = spring({
              frame: Math.max(0, frame - (12 + idx * 7)),
              fps,
              config: springConfig,
            });
            return (
              <div
                key={idx}
                style={{
                  backgroundColor: palette.accentPrimary,
                  color: "#FFFFFF",
                  padding: "16px 28px",
                  borderRadius: 999,
                  boxShadow: `0 12px 26px ${palette.accentPrimary}38`,
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 700,
                  fontSize: 26,
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                  opacity: pillEnter,
                  transform: `translateX(${interpolate(pillEnter, [0, 1], [-40, 0])}px) scale(${interpolate(pillEnter, [0, 1], [0.85, 1])})`,
                }}
              >
                <CheckSquare size={22} color="#FFFFFF" />
                <span>{pill}</span>
              </div>
            );
          })}
        </div>

        {/* Central Tablet Dashboard Frame */}
        <div
          style={{
            flex: 1,
            width: "100%",
            backgroundColor: cardBg,
            borderRadius: palette.cornerRadius + 4,
            border: `2px solid ${palette.border}`,
            boxShadow: "0 28px 65px rgba(0,0,0,0.14)",
            padding: isPortrait ? "34px 28px" : "40px 44px",
            opacity: boardEnter,
            transform: `perspective(1200px) rotateY(${interpolate(boardEnter, [0, 1], [-8, 0])}deg) scale(${interpolate(boardEnter, [0, 1], [0.92, 1])})`,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              borderBottom: `2px solid ${palette.border}`,
              paddingBottom: 16,
              marginBottom: 28,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
              <BarChart3 size={28} color={palette.accentPrimary} />
              <span
                style={{
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 800,
                  fontSize: 26,
                  color: cardText,
                }}
              >
                لوحة التحكم المباشرة
              </span>
            </div>
            <Activity size={24} color={palette.success} />
          </div>

          {/* Animated Gauge Meters */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: isPortrait ? "1fr 1fr" : "1fr 1fr 1fr",
              gap: 20,
            }}
          >
            {gauges.map((g, idx) => {
              const fill = interpolate(frame, [16 + idx * 5, 48 + idx * 5], [0, g.percent], {
                extrapolateLeft: "clamp",
                extrapolateRight: "clamp",
              });
              const radius = 44;
              const circ = 2 * Math.PI * radius;
              const offset = circ - (fill / 100) * circ;

              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: palette.surfaceMuted,
                    borderRadius: 20,
                    padding: "22px 16px",
                    display: "flex",
                    flexDirection: "column",
                    alignItems: "center",
                    gap: 12,
                  }}
                >
                  <div style={{ position: "relative", width: 110, height: 110 }}>
                    <svg width="110" height="110" style={{ transform: "rotate(-90deg)" }}>
                      <circle
                        cx="55"
                        cy="55"
                        r={radius}
                        stroke={palette.border}
                        strokeWidth="10"
                        fill="none"
                      />
                      <circle
                        cx="55"
                        cy="55"
                        r={radius}
                        stroke={palette.accentPrimary}
                        strokeWidth="10"
                        fill="none"
                        strokeDasharray={circ}
                        strokeDashoffset={offset}
                        strokeLinecap="round"
                      />
                    </svg>
                    <div
                      style={{
                        position: "absolute",
                        inset: 0,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                        fontFamily: "monospace",
                        fontWeight: 800,
                        fontSize: 24,
                        color: cardText,
                      }}
                    >
                      {Math.round(fill)}%
                    </div>
                  </div>
                  <span
                    style={{
                      fontFamily: "CairoArabic, sans-serif",
                      fontWeight: 700,
                      fontSize: 22,
                      color: cardText,
                      textAlign: "center",
                    }}
                  >
                    {g.label}
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
