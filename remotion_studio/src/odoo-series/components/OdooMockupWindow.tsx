import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GLOBAL_TOKENS, SPRING_SMOOTH } from "../moduleThemes";

export interface OdooMockupWindowProps {
  headerTag?: string;
  headerRightTag?: string;
  width?: number;
  enterDelay?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}

export const OdooMockupWindow: React.FC<OdooMockupWindowProps> = ({
  headerTag = "Odoo 20 • Sales",
  headerRightTag,
  width = 940,
  enterDelay = 0,
  children,
  style,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = spring({
    frame: Math.max(0, frame - enterDelay),
    fps,
    config: SPRING_SMOOTH,
  });

  const translateY = interpolate(progress, [0, 1], [34, 0]);
  const scale = interpolate(progress, [0, 1], [0.96, 1]);
  const opacity = interpolate(progress, [0, 0.4, 1], [0, 1, 1]);

  return (
    <div
      style={{
        width,
        backgroundColor: GLOBAL_TOKENS.cardBg,
        border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
        borderRadius: 32,
        boxShadow: GLOBAL_TOKENS.cardShadow,
        overflow: "hidden",
        transform: `translateY(${translateY}px) scale(${scale})`,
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
          borderBottom: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
          backgroundColor: "#FCFCFD",
        }}
      >
        {/* 3 crisp macOS dots */}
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

        {/* Center/right subtle Odoo tag */}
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
            style={{
              padding: "6px 16px",
              borderRadius: 999,
              backgroundColor: "rgba(113, 75, 103, 0.10)",
              color: GLOBAL_TOKENS.odooPurple,
              fontSize: 20,
              fontWeight: 700,
              letterSpacing: 0.2,
            }}
          >
            {headerTag}
          </span>
        </div>
      </div>

      {/* Spacious body */}
      <div style={{ padding: "36px 34px" }}>{children}</div>
    </div>
  );
};
