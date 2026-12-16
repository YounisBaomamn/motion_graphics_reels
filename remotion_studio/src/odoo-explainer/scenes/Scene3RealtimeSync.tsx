import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AnimatedCursor } from "../../odoo-series/components/AnimatedCursor";
import { OdooMockupWindow } from "../../odoo-series/components/OdooMockupWindow";
import { SPRING_SMOOTH, SPRING_SNAPPY } from "../../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  MixedRtlText,
  SvgIcon,
} from "../components/ExplainerHelpers";
import { ExplainerHeadline } from "../components/ExplainerHeadline";

export interface Scene3RealtimeSyncProps {
  durationInFrames: number;
}

export const Scene3RealtimeSync: React.FC<Scene3RealtimeSyncProps> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const clickFrame = 135;
  const isSynced = frame >= clickFrame;

  const syncProgress = interpolate(
    frame,
    [clickFrame, clickFrame + 40],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Rolling counters
  const stockCount = Math.round(
    interpolate(frame, [clickFrame + 10, clickFrame + 32], [15, 14], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  const profitValue = Math.round(
    interpolate(frame, [clickFrame + 18, clickFrame + 48], [0, 150], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  // Connector pulse sweeping right-to-left (in RTL: 0% -> 100%)
  const pulsePos = interpolate(
    frame,
    [clickFrame + 2, clickFrame + 55],
    [0, 100],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const tealPillPop = spring({
    frame: Math.max(0, frame - (clickFrame + 45)),
    fps,
    config: SPRING_SNAPPY,
  });

  const cards = [
    {
      id: "sales",
      title: "المبيعات",
      icon: "trending_up" as const,
      mainValue: isSynced ? "فاتورة #1042" : "مسودة بيع",
      badgeText: isSynced ? "+1 بيع" : "جاهز",
      activeColor: EXPLAINER_COLORS.odooPurple,
      activeSoft: EXPLAINER_COLORS.odooPurpleSoft,
      highlightStart: clickFrame + 2,
    },
    {
      id: "inventory",
      title: "المخزون",
      icon: "layers" as const,
      mainValue: `${stockCount} قطعة`,
      badgeText: isSynced ? "-1 قطعة" : "متوفر",
      activeColor: EXPLAINER_COLORS.warning,
      activeSoft: EXPLAINER_COLORS.warningSoft,
      highlightStart: clickFrame + 14,
    },
    {
      id: "accounting",
      title: "المحاسبة",
      icon: "database" as const,
      mainValue: isSynced ? `+${profitValue} $` : "0 $",
      badgeText: isSynced ? "صافي الربح" : "بانتظار القيد",
      activeColor: EXPLAINER_COLORS.odooTeal,
      activeSoft: EXPLAINER_COLORS.odooTealSoft,
      highlightStart: clickFrame + 26,
    },
  ];

  return (
    <AbsoluteFill>
      <ExplainerHeadline
        text="بيعة واحدة.. تحرّك [الشركة كلها]!"
        fontSize={50}
        top={158}
        sceneDuration={durationInFrames}
      />

      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 375,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <OdooMockupWindow
          headerTag="Odoo • Live Sync"
          headerRightTag="ترابط لحظي"
          width={880}
          enterDelay={6}
        >
          <div style={{ display: "flex", flexDirection: "column", gap: 26 }}>
            {/* 3 Side-by-Side Metric Cards */}
            <div style={{ position: "relative" }}>
              {/* Glowing Connector Line behind cards */}
              <div
                style={{
                  position: "absolute",
                  top: "50%",
                  left: 40,
                  right: 40,
                  height: 6,
                  borderRadius: 999,
                  backgroundColor: EXPLAINER_COLORS.cardBorder,
                  transform: "translateY(-50%)",
                  overflow: "hidden",
                  zIndex: 0,
                }}
              >
                {isSynced && (
                  <div
                    style={{
                      position: "absolute",
                      top: 0,
                      bottom: 0,
                      right: 0,
                      width: `${pulsePos}%`,
                      background: `linear-gradient(270deg, ${EXPLAINER_COLORS.odooPurple}, ${EXPLAINER_COLORS.odooTeal})`,
                    }}
                  />
                )}
              </div>

              <div
                style={{
                  position: "relative",
                  zIndex: 1,
                  display: "grid",
                  gridTemplateColumns: "1fr 1fr 1fr",
                  gap: 18,
                }}
              >
                {cards.map((card, i) => {
                  const cardEnter = spring({
                    frame: Math.max(0, frame - (12 + i * 7)),
                    fps,
                    config: SPRING_SMOOTH,
                  });
                  const lit = frame >= card.highlightStart;
                  const litPop = spring({
                    frame: Math.max(0, frame - card.highlightStart),
                    fps,
                    config: SPRING_SNAPPY,
                  });

                  return (
                    <div
                      key={card.id}
                      style={{
                        padding: "24px 18px",
                        borderRadius: 22,
                        backgroundColor: EXPLAINER_COLORS.cardBg,
                        border: `2px solid ${
                          lit ? card.activeColor : EXPLAINER_COLORS.cardBorder
                        }`,
                        boxShadow: lit
                          ? `0 16px 36px ${card.activeColor}22`
                          : "0 8px 20px rgba(15, 23, 42, 0.04)",
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                        textAlign: "center",
                        gap: 14,
                        transform: `translateY(${interpolate(
                          cardEnter,
                          [0, 1],
                          [24, 0]
                        )}px) scale(${
                          lit
                            ? interpolate(litPop, [0, 0.4, 1], [0.97, 1.04, 1])
                            : 1
                        })`,
                        opacity: interpolate(cardEnter, [0, 0.4, 1], [0, 1, 1]),
                      }}
                    >
                      <div
                        style={{
                          width: 56,
                          height: 56,
                          borderRadius: 16,
                          backgroundColor: lit
                            ? card.activeSoft
                            : EXPLAINER_COLORS.cardMutedBg,
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                        }}
                      >
                        <SvgIcon name={card.icon} size={30} />
                      </div>

                      <div
                        style={{
                          fontSize: 22,
                          fontWeight: 700,
                          color: EXPLAINER_COLORS.textMuted,
                        }}
                      >
                        {card.title}
                      </div>

                      <div
                        style={{
                          fontFamily: EXPLAINER_FONTS.headline,
                          fontSize: 30,
                          fontWeight: 900,
                          color: lit
                            ? card.activeColor
                            : EXPLAINER_COLORS.textPrimary,
                        }}
                      >
                        <MixedRtlText text={card.mainValue} />
                      </div>

                      <div
                        style={{
                          padding: "6px 14px",
                          borderRadius: 999,
                          backgroundColor: lit
                            ? card.activeSoft
                            : EXPLAINER_COLORS.cardMutedBg,
                          color: lit
                            ? card.activeColor
                            : EXPLAINER_COLORS.textMuted,
                          fontSize: 19,
                          fontWeight: 800,
                        }}
                      >
                        <MixedRtlText text={card.badgeText} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Bottom CTA Button: تأكيد البيع */}
            <div style={{ display: "flex", justifyContent: "center" }}>
              <div
                style={{
                  padding: "16px 46px",
                  borderRadius: 18,
                  backgroundColor: isSynced
                    ? EXPLAINER_COLORS.odooTeal
                    : EXPLAINER_COLORS.odooPurple,
                  color: "#FFFFFF",
                  fontFamily: EXPLAINER_FONTS.headline,
                  fontSize: 27,
                  fontWeight: 800,
                  boxShadow: "0 14px 28px rgba(113, 75, 103, 0.22)",
                  transform: `scale(${
                    frame >= clickFrame - 3 && frame <= clickFrame + 6
                      ? 0.94
                      : 1
                  })`,
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 10,
                }}
              >
                {isSynced && (
                  <SvgIcon
                    name="check_circle"
                    size={24}
                    style={{ filter: "brightness(0) invert(1)" }}
                  />
                )}
                <span>{isSynced ? "تم التأكيد والترحيل" : "تأكيد البيع"}</span>
              </div>
            </div>

            {/* Bottom Teal Pill: تحديث لحظي في قاعدة بيانات واحدة */}
            <div style={{ display: "flex", justifyContent: "center", minHeight: 54 }}>
              {syncProgress > 0.5 && (
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "center",
                    gap: 10,
                    padding: "12px 26px",
                    borderRadius: 999,
                    backgroundColor: EXPLAINER_COLORS.odooTealSoft,
                    border: `1.5px solid ${EXPLAINER_COLORS.odooTeal}44`,
                    transform: `scale(${interpolate(tealPillPop, [0, 1], [0.88, 1])})`,
                    opacity: interpolate(tealPillPop, [0, 0.4, 1], [0, 1, 1]),
                  }}
                >
                  <SvgIcon name="check_circle" size={24} />
                  <span
                    style={{
                      fontSize: 24,
                      fontWeight: 800,
                      color: EXPLAINER_COLORS.odooTeal,
                    }}
                  >
                    تحديث لحظي في قاعدة بيانات واحدة
                  </span>
                </div>
              )}
            </div>
          </div>
        </OdooMockupWindow>
      </div>

      {/* Animated Cursor clicking "تأكيد البيع" */}
      <AnimatedCursor
        fromX={760}
        fromY={1040}
        toX={540}
        toY={868}
        moveStartFrame={85}
        clickFrame={clickFrame}
        enterFrame={65}
        exitFrame={210}
        moduleKey="sales"
        rippleColor={EXPLAINER_COLORS.odooTeal}
      />
    </AbsoluteFill>
  );
};
