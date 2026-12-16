import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Layers, Sparkles, Zap } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export interface CarouselItem {
  badge: string;
  title: string;
  desc: string;
  footerTag: string;
}

export const CarouselCardsScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  headerEyebrow: string;
  headerTitle: string;
  items: CarouselItem[];
  isPortrait: boolean;
}> = ({ palette, springConfig, headerEyebrow, headerTitle, items, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: springConfig });
  const segment = Math.max(1, Math.floor(durationInFrames / Math.max(1, items.length)));
  const activeIdx = Math.min(items.length - 1, Math.floor(frame / segment));

  const icons = [Sparkles, Zap, Layers];

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 54px" : "0 120px",
        direction: "rtl",
      }}
    >
      {/* Top Header */}
      <div
        style={{
          textAlign: "center",
          marginBottom: isPortrait ? 44 : 36,
          opacity: headerEnter,
          transform: `translateY(${interpolate(headerEnter, [0, 1], [-24, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 700,
            fontSize: 24,
            color: palette.accentPrimary,
            letterSpacing: 1,
            marginBottom: 10,
          }}
        >
          {headerEyebrow}
        </div>
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 52 : 56,
            color: palette.textPrimary,
          }}
        >
          {headerTitle}
        </div>
      </div>

      {/* Carousel Viewport */}
      <div
        style={{
          position: "relative",
          width: "100%",
          maxWidth: isPortrait ? 860 : 980,
          height: isPortrait ? 620 : 460,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
        }}
      >
        {items.map((item, idx) => {
          const offset = idx - activeIdx;
          const localFrame = Math.max(0, frame - activeIdx * segment);
          const slideSpring = spring({
            frame: localFrame,
            fps,
            config: springConfig,
          });
          const xShift = interpolate(slideSpring, [0, 1], [offset * 100 + 28, offset * 100]);
          const scale = idx === activeIdx ? 1 : 0.86;
          const opacity = Math.abs(offset) > 1 ? 0 : idx === activeIdx ? 1 : 0.35;
          const IconComp = icons[idx % icons.length];

          return (
            <div
              key={idx}
              style={{
                position: "absolute",
                width: "100%",
                height: "100%",
                backgroundColor: idx === activeIdx ? palette.accentPrimary : palette.surface,
                borderRadius: palette.cornerRadius + 10,
                border: `2px solid ${idx === activeIdx ? palette.accentPrimary : palette.border}`,
                boxShadow:
                  idx === activeIdx
                    ? `0 28px 65px ${palette.accentPrimary}40`
                    : "0 12px 30px rgba(0,0,0,0.08)",
                padding: isPortrait ? "48px 44px" : "44px 56px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                alignItems: "center",
                textAlign: "center",
                opacity,
                transform: `translateX(${-xShift}%) scale(${scale})`,
                zIndex: idx === activeIdx ? 10 : 5 - Math.abs(offset),
              }}
            >
              <div
                style={{
                  backgroundColor: "rgba(255,255,255,0.18)",
                  color: "#FFFFFF",
                  padding: "8px 24px",
                  borderRadius: 999,
                  fontFamily: "CairoArabic, sans-serif",
                  fontWeight: 700,
                  fontSize: 22,
                }}
              >
                {item.badge}
              </div>

              <div
                style={{
                  width: 96,
                  height: 96,
                  borderRadius: 24,
                  backgroundColor: "#FFFFFF",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: "0 10px 25px rgba(0,0,0,0.12)",
                }}
              >
                <IconComp size={48} color={palette.accentPrimary} />
              </div>

              <div>
                <div
                  style={{
                    fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                    fontWeight: 800,
                    fontSize: isPortrait ? 46 : 48,
                    color: idx === activeIdx ? "#FFFFFF" : palette.textPrimary,
                    marginBottom: 12,
                  }}
                >
                  {item.title}
                </div>
                <div
                  style={{
                    fontFamily: "CairoArabic, sans-serif",
                    fontWeight: 600,
                    fontSize: isPortrait ? 28 : 30,
                    color: idx === activeIdx ? "rgba(255,255,255,0.9)" : palette.textMuted,
                  }}
                >
                  {item.desc}
                </div>
              </div>

              <div
                style={{
                  backgroundColor: "rgba(0,0,0,0.18)",
                  color: "#FFFFFF",
                  padding: "8px 22px",
                  borderRadius: 12,
                  fontFamily: "monospace",
                  fontSize: 20,
                  direction: "ltr",
                }}
              >
                {item.footerTag}
              </div>
            </div>
          );
        })}
      </div>

      {/* Pagination Dots */}
      <div
        style={{
          display: "flex",
          flexDirection: "row",
          gap: 12,
          marginTop: 36,
          direction: "ltr",
        }}
      >
        {items.map((_, idx) => {
          const isActive = idx === activeIdx;
          return (
            <div
              key={idx}
              style={{
                width: isActive ? 36 : 12,
                height: 12,
                borderRadius: 999,
                backgroundColor: isActive ? palette.accentPrimary : palette.border,
              }}
            />
          );
        })}
      </div>
    </AbsoluteFill>
  );
};
