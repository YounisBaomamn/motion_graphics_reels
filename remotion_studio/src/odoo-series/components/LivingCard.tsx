import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GLOBAL_TOKENS, SPRING_SMOOTH } from "../moduleThemes";

export interface LivingCardProps {
  headerTag?: string;
  headerRightTag?: string;
  width?: number;
  enterDelay?: number;
  disableFloat?: boolean;
  children: React.ReactNode;
  style?: React.CSSProperties;
}

export const LivingCard: React.FC<LivingCardProps> = ({
  headerTag = "Odoo 20 • Sales",
  headerRightTag,
  width = 940,
  enterDelay = 0,
  disableFloat = false,
  children,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const localFrame = Math.max(0, frame - enterDelay);
  const progress = spring({
    frame: localFrame,
    fps,
    config: SPRING_SMOOTH,
  });

  const translateY = interpolate(progress, [0, 1], [70, 0]);
  const scale = interpolate(progress, [0, 1], [0.94, 1]);
  const blur = interpolate(localFrame, [0, 10], [4, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const opacity = interpolate(progress, [0, 0.35, 1], [0, 1, 1]);

  const idleFloat = disableFloat ? 0 : Math.sin(frame / 28) * 3.5;

  return (
    <div
      style={{
        width,
        backgroundColor: GLOBAL_TOKENS.cardBg,
        border: `1px solid ${GLOBAL_TOKENS.cardBorder}`,
        borderRadius: 32,
        boxShadow: GLOBAL_TOKENS.cardShadow,
        overflow: "hidden",
        transform: `translateY(${translateY + idleFloat}px) scale(${scale})`,
        filter: blur > 0.05 ? `blur(${blur}px)` : undefined,
        opacity,
        fontFamily: GLOBAL_TOKENS.fontFamily,
        ...style,
      }}
    >
      {/* Clean macOS + Odoo header bar */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          padding: "20px 28px",
          borderBottom: `1px solid ${GLOBAL_TOKENS.cardBorder}`,
          backgroundColor: "#FCFCFD",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 9 }}>
          <span
            style={{
              width: 13,
              height: 13,
              borderRadius: "50%",
              backgroundColor: "#FF5F56",
            }}
          />
          <span
            style={{
              width: 13,
              height: 13,
              borderRadius: "50%",
              backgroundColor: "#FFBD2E",
            }}
          />
          <span
            style={{
              width: 13,
              height: 13,
              borderRadius: "50%",
              backgroundColor: "#27C93F",
            }}
          />
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
          {headerRightTag && (
            <span
              style={{
                fontSize: 20,
                fontWeight: 600,
                color: GLOBAL_TOKENS.textMuted,
              }}
            >
              {headerRightTag}
            </span>
          )}
          <span
            dir="ltr"
            style={{
              fontSize: 20,
              fontWeight: 700,
              color: GLOBAL_TOKENS.odooPurple,
              backgroundColor: "#F4EEF2",
              padding: "5px 14px",
              borderRadius: 999,
            }}
          >
            {headerTag}
          </span>
        </div>
      </div>

      {children}
    </div>
  );
};
