import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { OdooMockupWindow } from "../../odoo-series/components/OdooMockupWindow";
import { SPRING_SMOOTH, SPRING_SNAPPY } from "../../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  MixedRtlText,
  SvgIcon,
} from "../components/ExplainerHelpers";
import { ExplainerHeadline } from "../components/ExplainerHeadline";

export interface Scene1HookErpProps {
  durationInFrames: number;
}

const CHAOS_CARDS = [
  {
    id: "pos",
    title: "كاشير منفصل",
    sub: "فواتير غير مربوطة",
    xOffset: -230,
    yOffset: -60,
    rotate: -7,
  },
  {
    id: "excel",
    title: "ملف Excel",
    sub: "أرصدة مخزون يدوية",
    xOffset: 220,
    yOffset: -25,
    rotate: 6,
  },
  {
    id: "acc",
    title: "برنامج محاسبة",
    sub: "إدخال مكرر يومياً",
    xOffset: -20,
    yOffset: 145,
    rotate: -3,
  },
] as const;

export const Scene1HookErp: React.FC<Scene1HookErpProps> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Phase 1: Chaos cards appear & shake (0 -> 285f)
  // Phase 2: Spring-pull into Odoo Core macOS window (290f -> end)
  const morphFrame = 290;
  const morphSpring = spring({
    frame: Math.max(0, frame - morphFrame),
    fps,
    config: SPRING_SMOOTH,
  });

  const chaosOpacity = interpolate(frame, [morphFrame - 10, morphFrame + 12], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const shakeAmp =
    frame >= 180 && frame < morphFrame
      ? interpolate(frame, [180, 210, morphFrame], [0, 5, 2], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  const coreOpacity = interpolate(frame, [morphFrame + 6, morphFrame + 22], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const badgePop = spring({
    frame: Math.max(0, frame - (morphFrame + 24)),
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill>
      <ExplainerHeadline
        text="وش هي [Odoo]؟ وش يعني [ERP]؟"
        fontSize={50}
        top={158}
        sceneDuration={durationInFrames}
      />

      {/* Stage Container inside IG Safe Zone */}
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 380,
          left: 56,
          right: 56,
          height: 700,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {/* Phase 1: 3 Floating Tilted Chaos Cards */}
        {chaosOpacity > 0.01 && (
          <div
            style={{
              position: "absolute",
              inset: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              opacity: chaosOpacity,
              pointerEvents: "none",
            }}
          >
            {CHAOS_CARDS.map((card, i) => {
              const enter = spring({
                frame: Math.max(0, frame - (20 + i * 16)),
                fps,
                config: SPRING_SNAPPY,
              });
              const pullFactor = interpolate(morphSpring, [0, 1], [1, 0]);
              const shakeX = Math.sin(frame * 0.45 + i * 2) * shakeAmp;
              const shakeY = Math.cos(frame * 0.52 + i * 1.5) * shakeAmp;
              const curX = card.xOffset * pullFactor + shakeX;
              const curY =
                card.yOffset * pullFactor +
                interpolate(enter, [0, 1], [40, 0]) +
                shakeY;
              const curRot = card.rotate * pullFactor;

              return (
                <div
                  key={card.id}
                  style={{
                    position: "absolute",
                    width: 380,
                    padding: "24px 26px",
                    borderRadius: 24,
                    backgroundColor: EXPLAINER_COLORS.cardBg,
                    border: `2px solid ${EXPLAINER_COLORS.danger}44`,
                    boxShadow: "0 20px 44px rgba(239, 68, 68, 0.10)",
                    transform: `translate(${curX}px, ${curY}px) rotate(${curRot}deg) scale(${interpolate(
                      enter,
                      [0, 1],
                      [0.85, 1]
                    )})`,
                    opacity: interpolate(enter, [0, 0.4, 1], [0, 1, 1]),
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 14,
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontFamily: EXPLAINER_FONTS.headline,
                        fontSize: 30,
                        fontWeight: 800,
                        color: EXPLAINER_COLORS.textPrimary,
                      }}
                    >
                      <MixedRtlText text={card.title} />
                    </div>
                    <div
                      style={{
                        fontSize: 21,
                        fontWeight: 600,
                        color: EXPLAINER_COLORS.textMuted,
                        marginTop: 4,
                      }}
                    >
                      <MixedRtlText text={card.sub} />
                    </div>
                  </div>
                  <div
                    style={{
                      padding: "6px 14px",
                      borderRadius: 999,
                      backgroundColor: EXPLAINER_COLORS.dangerSoft,
                      color: EXPLAINER_COLORS.danger,
                      fontSize: 19,
                      fontWeight: 800,
                      flexShrink: 0,
                    }}
                  >
                    منفصل !
                  </div>
                </div>
              );
            })}
          </div>
        )}

        {/* Phase 2: Unified Odoo ERP Core macOS Window */}
        {coreOpacity > 0.01 && (
          <div
            style={{
              opacity: coreOpacity,
              transform: `scale(${interpolate(morphSpring, [0, 1], [0.9, 1])})`,
            }}
          >
            <OdooMockupWindow
              headerTag="Odoo • ERP Core"
              headerRightTag="قاعدة بيانات موحّدة"
              width={880}
              enterDelay={0}
            >
              <div
                style={{
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  justifyContent: "center",
                  padding: "32px 20px",
                  gap: 28,
                }}
              >
                <div
                  style={{
                    width: 120,
                    height: 120,
                    borderRadius: 32,
                    backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
                    border: `2px solid ${EXPLAINER_COLORS.odooPurple}33`,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    boxShadow: "0 18px 40px rgba(113, 75, 103, 0.16)",
                  }}
                >
                  <SvgIcon name="odoo" size={70} />
                </div>

                <div style={{ textAlign: "center" }}>
                  <div
                    style={{
                      fontFamily: EXPLAINER_FONTS.headline,
                      fontSize: 38,
                      fontWeight: 900,
                      color: EXPLAINER_COLORS.textPrimary,
                    }}
                  >
                    <MixedRtlText text="نظام واحد يجمع كل أقسامك" />
                  </div>
                  <div
                    style={{
                      fontSize: 24,
                      fontWeight: 600,
                      color: EXPLAINER_COLORS.textMuted,
                      marginTop: 8,
                    }}
                  >
                    المبيعات • المخزون • المحاسبة • الموارد البشرية
                  </div>
                </div>

                {/* Teal Success Badge */}
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: 12,
                    padding: "14px 28px",
                    borderRadius: 999,
                    backgroundColor: EXPLAINER_COLORS.odooTealSoft,
                    border: `1.5px solid ${EXPLAINER_COLORS.odooTeal}44`,
                    transform: `scale(${interpolate(badgePop, [0, 1], [0.85, 1])})`,
                    opacity: interpolate(badgePop, [0, 0.4, 1], [0, 1, 1]),
                  }}
                >
                  <SvgIcon name="check_circle" size={26} />
                  <span
                    style={{
                      fontSize: 26,
                      fontWeight: 800,
                      color: EXPLAINER_COLORS.odooTeal,
                    }}
                  >
                    العقل المركزي لشركتك
                  </span>
                </div>
              </div>
            </OdooMockupWindow>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
