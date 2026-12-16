import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { AnimatedCursor } from "../../odoo-series/components/AnimatedCursor";
import { OdooMockupWindow } from "../../odoo-series/components/OdooMockupWindow";
import { SPRING_SNAPPY } from "../../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  ExplainerIconName,
  MixedRtlText,
  SvgIcon,
} from "../components/ExplainerHelpers";
import { ExplainerHeadline } from "../components/ExplainerHeadline";

export interface Scene2AppStoreProps {
  durationInFrames: number;
}

interface AppTile {
  id: string;
  label: string;
  icon: ExplainerIconName;
  clickFrame?: number;
  cursorX: number;
  cursorY: number;
}

const APP_TILES: AppTile[] = [
  {
    id: "sales",
    label: "المبيعات & POS",
    icon: "trending_up",
    clickFrame: 120,
    cursorX: 730,
    cursorY: 575,
  },
  {
    id: "inventory",
    label: "المخازن",
    icon: "layers",
    clickFrame: 195,
    cursorX: 350,
    cursorY: 575,
  },
  {
    id: "accounting",
    label: "المحاسبة",
    icon: "database",
    clickFrame: 270,
    cursorX: 730,
    cursorY: 790,
  },
  {
    id: "purchase",
    label: "المشتريات",
    icon: "workflow",
    cursorX: 350,
    cursorY: 790,
  },
  {
    id: "hr",
    label: "الموظفين HR",
    icon: "shield_check",
    cursorX: 730,
    cursorY: 1005,
  },
  {
    id: "ecommerce",
    label: "المتجر الإلكتروني",
    icon: "rocket",
    cursorX: 350,
    cursorY: 1005,
  },
];

export const Scene2AppStore: React.FC<Scene2AppStoreProps> = ({
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Cursor glides sequentially across 3 tiles: sales (120) -> inventory (195) -> accounting (270)
  const activeCursorSegment =
    frame < 160
      ? { fromX: 540, fromY: 960, toX: 730, toY: 575, moveStart: 85, click: 120 }
      : frame < 235
      ? { fromX: 730, fromY: 575, toX: 350, toY: 575, moveStart: 160, click: 195 }
      : { fromX: 350, fromY: 575, toX: 730, toY: 790, moveStart: 235, click: 270 };

  return (
    <AbsoluteFill>
      <ExplainerHeadline
        text="مثل [App Store].. لشركتك!"
        fontSize={52}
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
          headerTag="Odoo Apps"
          headerRightTag="ابدأ بما تحتاجه اليوم"
          width={880}
          enterDelay={6}
        >
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 20,
            }}
          >
            {APP_TILES.map((tile, idx) => {
              const enter = spring({
                frame: Math.max(0, frame - (12 + idx * 6)),
                fps,
                config: SPRING_SNAPPY,
              });
              const isActivated =
                tile.clickFrame !== undefined && frame >= tile.clickFrame;
              const activatePop =
                tile.clickFrame !== undefined
                  ? spring({
                      frame: Math.max(0, frame - tile.clickFrame),
                      fps,
                      config: SPRING_SNAPPY,
                    })
                  : 0;

              return (
                <div
                  key={tile.id}
                  style={{
                    padding: "24px 22px",
                    borderRadius: 22,
                    backgroundColor: isActivated
                      ? EXPLAINER_COLORS.odooPurpleSoft
                      : EXPLAINER_COLORS.cardMutedBg,
                    border: `2px solid ${
                      isActivated
                        ? EXPLAINER_COLORS.odooPurple
                        : EXPLAINER_COLORS.cardBorder
                    }`,
                    boxShadow: isActivated
                      ? "0 14px 30px rgba(113, 75, 103, 0.14)"
                      : "none",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 14,
                    transform: `translateY(${interpolate(
                      enter,
                      [0, 1],
                      [20, 0]
                    )}px) scale(${
                      isActivated
                        ? interpolate(activatePop, [0, 0.4, 1], [0.96, 1.03, 1])
                        : 1
                    })`,
                    opacity: interpolate(enter, [0, 0.4, 1], [0, 1, 1]),
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                    <div
                      style={{
                        width: 54,
                        height: 54,
                        borderRadius: 16,
                        backgroundColor: EXPLAINER_COLORS.cardBg,
                        border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
                        display: "flex",
                        alignItems: "center",
                        justifyContent: "center",
                      }}
                    >
                      <SvgIcon name={tile.icon} size={30} />
                    </div>
                    <div
                      style={{
                        fontFamily: EXPLAINER_FONTS.headline,
                        fontSize: 25,
                        fontWeight: 800,
                        color: EXPLAINER_COLORS.textPrimary,
                      }}
                    >
                      <MixedRtlText text={tile.label} />
                    </div>
                  </div>

                  {isActivated ? (
                    <div
                      style={{
                        display: "inline-flex",
                        alignItems: "center",
                        gap: 6,
                        padding: "6px 14px",
                        borderRadius: 999,
                        backgroundColor: EXPLAINER_COLORS.odooPurple,
                        color: "#FFFFFF",
                        fontSize: 18,
                        fontWeight: 800,
                        flexShrink: 0,
                      }}
                    >
                      <SvgIcon
                        name="check_circle"
                        size={18}
                        style={{ filter: "brightness(0) invert(1)" }}
                      />
                      <span>مُفعّل</span>
                    </div>
                  ) : (
                    <div
                      style={{
                        padding: "6px 14px",
                        borderRadius: 999,
                        backgroundColor: EXPLAINER_COLORS.cardBg,
                        border: `1px solid ${EXPLAINER_COLORS.cardBorder}`,
                        color: EXPLAINER_COLORS.textMuted,
                        fontSize: 18,
                        fontWeight: 700,
                        flexShrink: 0,
                      }}
                    >
                      تثبيت
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </OdooMockupWindow>
      </div>

      {/* Animated Mouse Cursor */}
      <AnimatedCursor
        fromX={activeCursorSegment.fromX}
        fromY={activeCursorSegment.fromY}
        toX={activeCursorSegment.toX}
        toY={activeCursorSegment.toY}
        moveStartFrame={activeCursorSegment.moveStart}
        clickFrame={activeCursorSegment.click}
        enterFrame={70}
        exitFrame={340}
        moduleKey="sales"
        rippleColor={EXPLAINER_COLORS.odooPurple}
      />
    </AbsoluteFill>
  );
};
