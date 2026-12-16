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

export interface Scene4HistoryCompareProps {
  durationInFrames: number;
}

const TIMELINE_MILESTONES = [
  { year: "2005", label: "بلجيكا" },
  { year: "2014", label: "Odoo" },
  { year: "اليوم", label: "عالمياً" },
];

const ADVANTAGE_BARS = [
  { label: "التكلفة الأقل", odooPct: 92, rivalPct: 34 },
  { label: "سهولة الاستخدام", odooPct: 95, rivalPct: 40 },
  { label: "المرونة والتوسع", odooPct: 90, rivalPct: 55 },
];

export const Scene4HistoryCompare: React.FC<Scene4HistoryCompareProps> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Beat A: Timeline (0 -> 170f)
  // Beat B: Comparison + Editions (150f -> end)
  const timelineFill = interpolate(frame, [24, 120], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const beatBStart = 155;
  const editionPop = spring({
    frame: Math.max(0, frame - 310),
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill>
      <ExplainerHeadline
        text="ليش [Odoo] تنافس العمالقة؟"
        fontSize={52}
        top={158}
        sceneDuration={durationInFrames}
      />

      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 370,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
        }}
      >
        <OdooMockupWindow
          headerTag="Odoo • Advantage"
          headerRightTag="تطور مستمر منذ 2005"
          width={880}
          enterDelay={6}
        >
          <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
            {/* Beat A: Horizontal Timeline */}
            <div
              style={{
                padding: "20px 26px",
                borderRadius: 22,
                backgroundColor: EXPLAINER_COLORS.cardMutedBg,
                border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
              }}
            >
              <div
                style={{
                  position: "relative",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                {/* Connecting line */}
                <div
                  style={{
                    position: "absolute",
                    top: 24,
                    left: 50,
                    right: 50,
                    height: 6,
                    borderRadius: 999,
                    backgroundColor: EXPLAINER_COLORS.cardBorder,
                    overflow: "hidden",
                    zIndex: 0,
                  }}
                >
                  <div
                    style={{
                      position: "absolute",
                      top: 0,
                      bottom: 0,
                      right: 0,
                      width: `${timelineFill}%`,
                      backgroundColor: EXPLAINER_COLORS.odooPurple,
                    }}
                  />
                </div>

                {TIMELINE_MILESTONES.map((m, idx) => {
                  const mPop = spring({
                    frame: Math.max(0, frame - (20 + idx * 32)),
                    fps,
                    config: SPRING_SNAPPY,
                  });
                  return (
                    <div
                      key={m.year}
                      style={{
                        position: "relative",
                        zIndex: 1,
                        display: "flex",
                        flexDirection: "column",
                        alignItems: "center",
                        gap: 8,
                        transform: `scale(${interpolate(mPop, [0, 1], [0.8, 1])})`,
                        opacity: interpolate(mPop, [0, 0.4, 1], [0, 1, 1]),
                      }}
                    >
                      <div
                        style={{
                          width: 50,
                          height: 50,
                          borderRadius: "50%",
                          backgroundColor: EXPLAINER_COLORS.odooPurple,
                          color: "#FFFFFF",
                          display: "flex",
                          alignItems: "center",
                          justifyContent: "center",
                          boxShadow: "0 8px 18px rgba(113, 75, 103, 0.24)",
                        }}
                      >
                        <SvgIcon
                          name={idx === 2 ? "sparkles" : "zap"}
                          size={24}
                          style={{ filter: "brightness(0) invert(1)" }}
                        />
                      </div>
                      <div
                        style={{
                          fontFamily: EXPLAINER_FONTS.headline,
                          fontSize: 24,
                          fontWeight: 900,
                          color: EXPLAINER_COLORS.textPrimary,
                        }}
                      >
                        <MixedRtlText text={m.year} />
                      </div>
                      <div
                        style={{
                          fontSize: 20,
                          fontWeight: 700,
                          color: EXPLAINER_COLORS.odooPurple,
                        }}
                      >
                        <MixedRtlText text={m.label} />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Beat B: Compact 3-Row Advantage Bars vs Dimmed SAP / Oracle */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  padding: "0 4px",
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 800,
                    color: EXPLAINER_COLORS.odooPurple,
                  }}
                >
                  Odoo
                </span>
                <span
                  style={{
                    fontSize: 19,
                    fontWeight: 700,
                    color: EXPLAINER_COLORS.textMuted,
                    opacity: 0.75,
                  }}
                >
                  <MixedRtlText text="مقارنةً بـ SAP / Oracle" />
                </span>
              </div>

              {ADVANTAGE_BARS.map((row, idx) => {
                const rowStart = beatBStart + idx * 18;
                const barProg = spring({
                  frame: Math.max(0, frame - rowStart),
                  fps,
                  config: SPRING_SMOOTH,
                });
                const odooWidth = interpolate(barProg, [0, 1], [0, row.odooPct]);
                const rivalWidth = interpolate(
                  barProg,
                  [0, 1],
                  [0, row.rivalPct]
                );

                return (
                  <div
                    key={row.label}
                    style={{
                      display: "flex",
                      flexDirection: "column",
                      gap: 7,
                    }}
                  >
                    <div
                      style={{
                        fontSize: 22,
                        fontWeight: 800,
                        color: EXPLAINER_COLORS.textPrimary,
                      }}
                    >
                      {row.label}
                    </div>
                    <div
                      style={{
                        height: 16,
                        borderRadius: 999,
                        backgroundColor: "#EEF2F6",
                        overflow: "hidden",
                        position: "relative",
                      }}
                    >
                      <div
                        style={{
                          position: "absolute",
                          top: 0,
                          bottom: 0,
                          right: 0,
                          width: `${odooWidth}%`,
                          borderRadius: 999,
                          backgroundColor: EXPLAINER_COLORS.odooPurple,
                        }}
                      />
                    </div>
                    <div
                      style={{
                        height: 10,
                        borderRadius: 999,
                        backgroundColor: "#F1F5F9",
                        overflow: "hidden",
                        position: "relative",
                      }}
                    >
                      <div
                        style={{
                          position: "absolute",
                          top: 0,
                          bottom: 0,
                          right: 0,
                          width: `${rivalWidth}%`,
                          borderRadius: 999,
                          backgroundColor: "#94A3B8",
                          opacity: 0.6,
                        }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>

            {/* 2 Bottom Edition Chips */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: 16,
                transform: `translateY(${interpolate(
                  editionPop,
                  [0, 1],
                  [18, 0]
                )}px)`,
                opacity: interpolate(editionPop, [0, 0.4, 1], [0, 1, 1]),
              }}
            >
              <div
                style={{
                  padding: "16px 18px",
                  borderRadius: 18,
                  backgroundColor: EXPLAINER_COLORS.cardMutedBg,
                  border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
                  textAlign: "center",
                }}
              >
                <div
                  style={{
                    fontFamily: EXPLAINER_FONTS.latin,
                    fontSize: 22,
                    fontWeight: 800,
                    color: EXPLAINER_COLORS.textPrimary,
                  }}
                >
                  Community
                </div>
                <div
                  style={{
                    fontSize: 19,
                    fontWeight: 700,
                    color: EXPLAINER_COLORS.textMuted,
                    marginTop: 4,
                  }}
                >
                  مجانية • مفتوحة المصدر
                </div>
              </div>

              <div
                style={{
                  padding: "16px 18px",
                  borderRadius: 18,
                  backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
                  border: `2px solid ${EXPLAINER_COLORS.odooPurple}`,
                  textAlign: "center",
                }}
              >
                <div
                  style={{
                    fontFamily: EXPLAINER_FONTS.latin,
                    fontSize: 22,
                    fontWeight: 800,
                    color: EXPLAINER_COLORS.odooPurple,
                  }}
                >
                  Enterprise
                </div>
                <div
                  style={{
                    fontSize: 19,
                    fontWeight: 700,
                    color: EXPLAINER_COLORS.odooPurple,
                    marginTop: 4,
                  }}
                >
                  متكاملة • دعم رسمي
                </div>
              </div>
            </div>
          </div>
        </OdooMockupWindow>
      </div>
    </AbsoluteFill>
  );
};
