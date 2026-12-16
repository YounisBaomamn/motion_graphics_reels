import React from "react";
import { AbsoluteFill } from "remotion";
import { loadFont } from "@remotion/google-fonts/IBMPlexSansArabic";

const { fontFamily } = loadFont("normal", {
  weights: ["400", "600", "700"],
  subsets: ["arabic", "latin"],
});

export const FONT_FAMILY = fontFamily;

export const ODOO_PALETTE = {
  purple: "#714B67",
  purpleDark: "#5A3A52",
  teal: "#00A09D",
  tealDark: "#008280",
  danger: "#EF4444",
  dangerBg: "#FEF2F2",
  dangerBorder: "#FECACA",
  success: "#10B981",
  successBg: "#ECFDF5",
  successBorder: "#A7F3D0",
  textDark: "#1F2937",
  textMuted: "#6B7280",
  lightBg: "#F8F9FA",
  lightGridDot: "#D1D5DB",
  darkBgStart: "#1E1324",
  darkBgEnd: "#2E1A36",
  white: "#FFFFFF",
  borderLight: "#E5E7EB",
} as const;

export const SPRING_SNAPPY = {
  damping: 18,
  stiffness: 210,
  mass: 0.78,
} as const;

export const SPRING_SMOOTH = {
  damping: 22,
  stiffness: 160,
  mass: 0.9,
} as const;

export type SceneTheme = "light" | "dark";

export const SceneBackground: React.FC<{ variant: SceneTheme }> = ({
  variant,
}) => {
  if (variant === "dark") {
    return (
      <AbsoluteFill
        style={{
          background: `linear-gradient(155deg, ${ODOO_PALETTE.darkBgStart} 0%, ${ODOO_PALETTE.darkBgEnd} 100%)`,
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              "radial-gradient(circle at 50% 25%, rgba(113, 75, 103, 0.28) 0%, transparent 60%)",
            pointerEvents: "none",
          }}
        />
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        backgroundColor: ODOO_PALETTE.lightBg,
        backgroundImage: `radial-gradient(${ODOO_PALETTE.lightGridDot} 1.75px, transparent 1.75px)`,
        backgroundSize: "36px 36px",
      }}
    />
  );
};
