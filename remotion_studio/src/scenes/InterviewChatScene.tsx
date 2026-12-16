import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Lightbulb, Sparkles } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export const InterviewChatScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  headlinePrefix: string;
  headlineHighlight: string;
  toolName: string;
  questions: string[];
  ideaLabel: string;
  ideaResult: string;
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  headlinePrefix,
  headlineHighlight,
  toolName,
  questions,
  ideaLabel,
  ideaResult,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: springConfig });
  const ideaEnter = spring({
    frame: Math.max(0, frame - 42),
    fps,
    config: springConfig,
  });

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
          fontSize: isPortrait ? 58 : 64,
          color: "#F8FAFC",
          marginBottom: 38,
          opacity: headerEnter,
        }}
      >
        <span>{headlinePrefix} </span>
        <span style={{ color: palette.accentPrimary }}>{headlineHighlight}</span>
      </div>

      {/* Chat Card */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 860 : 1040,
          backgroundColor: "#1C1F26",
          borderRadius: 28,
          border: "2px solid #2C313C",
          padding: isPortrait ? "34px 32px" : "38px 44px",
          display: "flex",
          flexDirection: "column",
          gap: 18,
        }}
      >
        {/* Card Header */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            borderBottom: "1px solid #2D3340",
            paddingBottom: 16,
            marginBottom: 8,
          }}
        >
          <span
            style={{
              backgroundColor: "#262B36",
              color: "#94A3B8",
              padding: "6px 18px",
              borderRadius: 999,
              fontFamily: "CairoArabic, sans-serif",
              fontSize: 22,
            }}
          >
            مثال حي
          </span>
          <div style={{ display: "flex", alignItems: "center", gap: 10, direction: "ltr" }}>
            <Sparkles size={22} color={palette.accentPrimary} />
            <span style={{ fontFamily: "monospace", fontWeight: 700, fontSize: 24, color: "#E2E8F0" }}>
              {toolName}
            </span>
          </div>
        </div>

        {/* Sequential Questions */}
        {questions.map((q, idx) => {
          const qEnter = spring({
            frame: Math.max(0, frame - (10 + idx * 10)),
            fps,
            config: springConfig,
          });
          return (
            <div
              key={idx}
              style={{
                backgroundColor: "#242832",
                borderRadius: 16,
                padding: "18px 24px",
                display: "flex",
                alignItems: "center",
                gap: 16,
                opacity: qEnter,
                transform: `translateX(${interpolate(qEnter, [0, 1], [36, 0])}px)`,
              }}
            >
              <div
                style={{
                  width: 14,
                  height: 14,
                  borderRadius: 99,
                  backgroundColor: palette.accentPrimary,
                  flexShrink: 0,
                }}
              />
              <span
                style={{
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 700,
                  fontSize: isPortrait ? 28 : 30,
                  color: "#F1F5F9",
                }}
              >
                {q}
              </span>
            </div>
          );
        })}

        {/* Glowing Idea Output Box */}
        <div
          style={{
            marginTop: 12,
            backgroundColor: `${palette.accentPrimary}22`,
            border: `2px solid ${palette.accentPrimary}`,
            borderRadius: 20,
            padding: "24px 28px",
            textAlign: "center",
            opacity: ideaEnter,
            transform: `scale(${interpolate(ideaEnter, [0, 1], [0.9, 1])})`,
          }}
        >
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 8,
              color: palette.accentPrimary,
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: 24,
              marginBottom: 8,
            }}
          >
            <Lightbulb size={24} color={palette.accentPrimary} />
            <span>{ideaLabel}</span>
          </div>
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: isPortrait ? 32 : 34,
              color: "#FFFFFF",
            }}
          >
            {ideaResult}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
