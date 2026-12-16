import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { SPRING_SMOOTH, SPRING_SNAPPY } from "../../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  ExplainerIconName,
  MixedRtlText,
  SvgIcon,
} from "../components/ExplainerHelpers";
import { ExplainerHeadline } from "../components/ExplainerHeadline";

export interface Scene5WhoNeedsItProps {
  durationInFrames: number;
}

const SECTORS: Array<{ label: string; icon: ExplainerIconName }> = [
  { label: "متاجر ومطاعم", icon: "trending_up" },
  { label: "شركات خدمات", icon: "workflow" },
  { label: "مقاولات", icon: "layers" },
  { label: "مصانع وتوزيع", icon: "rocket" },
];

export const Scene5WhoNeedsIt: React.FC<Scene5WhoNeedsItProps> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rightCardPop = spring({
    frame: Math.max(0, frame - 150),
    fps,
    config: SPRING_SMOOTH,
  });

  const leftCardPop = spring({
    frame: Math.max(0, frame - 220),
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill>
      <ExplainerHeadline
        text="هل شركتك [تحتاج Odoo] فعلاً؟"
        fontSize={50}
        top={158}
        sceneDuration={durationInFrames}
      />

      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 385,
          left: 56,
          right: 56,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 34,
        }}
      >
        {/* Top Row: 4 Crisp Sector Icon Pills */}
        <div
          style={{
            width: "100%",
            maxWidth: 920,
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 16,
          }}
        >
          {SECTORS.map((sec, idx) => {
            const pop = spring({
              frame: Math.max(0, frame - (16 + idx * 14)),
              fps,
              config: SPRING_SNAPPY,
            });
            return (
              <div
                key={sec.label}
                style={{
                  padding: "18px 22px",
                  borderRadius: 20,
                  backgroundColor: EXPLAINER_COLORS.cardBg,
                  border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
                  boxShadow: "0 12px 28px rgba(15, 23, 42, 0.05)",
                  display: "flex",
                  alignItems: "center",
                  gap: 14,
                  transform: `translateY(${interpolate(
                    pop,
                    [0, 1],
                    [20, 0]
                  )}px) scale(${interpolate(pop, [0, 1], [0.92, 1])})`,
                  opacity: interpolate(pop, [0, 0.4, 1], [0, 1, 1]),
                }}
              >
                <div
                  style={{
                    width: 48,
                    height: 48,
                    borderRadius: 14,
                    backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  <SvgIcon name={sec.icon} size={26} />
                </div>
                <span
                  style={{
                    fontFamily: EXPLAINER_FONTS.headline,
                    fontSize: 26,
                    fontWeight: 800,
                    color: EXPLAINER_COLORS.textPrimary,
                  }}
                >
                  {sec.label}
                </span>
              </div>
            );
          })}
        </div>

        {/* Bottom 2-Column Decision Card */}
        <div
          style={{
            width: "100%",
            maxWidth: 920,
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 22,
          }}
        >
          {/* Right Card (first in RTL): Simple project -> Excel */}
          <div
            style={{
              padding: "32px 26px",
              borderRadius: 28,
              backgroundColor: EXPLAINER_COLORS.cardBg,
              border: `2px solid ${EXPLAINER_COLORS.cardBorder}`,
              boxShadow: "0 16px 36px rgba(15, 23, 42, 0.05)",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              textAlign: "center",
              gap: 16,
              transform: `translateY(${interpolate(
                rightCardPop,
                [0, 1],
                [28, 0]
              )}px)`,
              opacity: interpolate(rightCardPop, [0, 0.4, 1], [0, 1, 1]),
            }}
          >
            <div
              style={{
                padding: "8px 18px",
                borderRadius: 999,
                backgroundColor: EXPLAINER_COLORS.cardMutedBg,
                color: EXPLAINER_COLORS.textMuted,
                fontSize: 20,
                fontWeight: 800,
              }}
            >
              بداية بسيطة
            </div>
            <div
              style={{
                fontFamily: EXPLAINER_FONTS.headline,
                fontSize: 31,
                fontWeight: 900,
                color: EXPLAINER_COLORS.textPrimary,
              }}
            >
              مشروعك لسا بسيط؟
            </div>
            <div
              style={{
                fontSize: 24,
                fontWeight: 700,
                color: EXPLAINER_COLORS.textMuted,
                lineHeight: 1.5,
              }}
            >
              <MixedRtlText text="ملف Excel يكفيك حالياً" />
            </div>
          </div>

          {/* Left Card (second in RTL): Highlighted Odoo investment */}
          <div
            style={{
              padding: "32px 26px",
              borderRadius: 28,
              backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
              border: `2.5px solid ${EXPLAINER_COLORS.odooPurple}`,
              boxShadow: "0 22px 48px rgba(113, 75, 103, 0.20)",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              textAlign: "center",
              gap: 16,
              transform: `translateY(${interpolate(
                leftCardPop,
                [0, 1],
                [28, 0]
              )}px) scale(${interpolate(leftCardPop, [0, 0.5, 1], [0.95, 1.03, 1])})`,
              opacity: interpolate(leftCardPop, [0, 0.4, 1], [0, 1, 1]),
            }}
          >
            <div
              style={{
                padding: "8px 18px",
                borderRadius: 999,
                backgroundColor: EXPLAINER_COLORS.odooPurple,
                color: "#FFFFFF",
                fontSize: 20,
                fontWeight: 800,
              }}
            >
              وقت التوسع والنمو
            </div>
            <div
              style={{
                fontFamily: EXPLAINER_FONTS.headline,
                fontSize: 31,
                fontWeight: 900,
                color: EXPLAINER_COLORS.textPrimary,
              }}
            >
              بياناتك تشتتت؟
            </div>
            <div
              style={{
                display: "inline-flex",
                alignItems: "center",
                gap: 8,
                fontSize: 25,
                fontWeight: 800,
                color: EXPLAINER_COLORS.odooPurple,
                lineHeight: 1.5,
              }}
            >
              <MixedRtlText text="Odoo استثمارك الصح" />
              <SvgIcon name="check_circle" size={24} />
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
