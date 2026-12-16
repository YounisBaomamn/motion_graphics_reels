import React from "react";
import { Img, staticFile } from "remotion";
import { loadFont as loadCairo } from "@remotion/google-fonts/Cairo";
import { loadFont as loadIBMPlex } from "@remotion/google-fonts/IBMPlexSansArabic";
import { loadFont as loadInter } from "@remotion/google-fonts/Inter";

const { fontFamily: cairoFamily } = loadCairo("normal", {
  weights: ["700", "800", "900"],
  subsets: ["arabic", "latin"],
});

const { fontFamily: ibmPlexFamily } = loadIBMPlex("normal", {
  weights: ["400", "500", "600", "700"],
  subsets: ["arabic", "latin"],
});

const { fontFamily: interFamily } = loadInter("normal", {
  weights: ["500", "600", "700", "800"],
  subsets: ["latin"],
});

export const EXPLAINER_FONTS = {
  headline: `${cairoFamily}, "CairoArabic", sans-serif`,
  body: `${ibmPlexFamily}, "IBMPlexSansArabic", sans-serif`,
  latin: `${interFamily}, ${ibmPlexFamily}, sans-serif`,
} as const;

export const EXPLAINER_COLORS = {
  canvasBg: "#F9F9FB",
  gridDot: "rgba(15, 23, 42, 0.055)",
  cardBg: "#FFFFFF",
  cardMutedBg: "#F8FAFC",
  cardBorder: "#E5E7EB",
  cardShadow: "0 24px 60px rgba(15, 23, 42, 0.07)",
  textPrimary: "#0F172A",
  textMuted: "#64748B",
  odooPurple: "#714B67",
  odooPurpleSoft: "#F4EEF2",
  odooTeal: "#017E84",
  odooTealSoft: "#E6F4F5",
  success: "#10B981",
  successSoft: "#ECFDF5",
  danger: "#EF4444",
  dangerSoft: "#FEF2F2",
  warning: "#D97706",
  warningSoft: "#FFFBEB",
} as const;

export type ExplainerIconName =
  | "odoo"
  | "database"
  | "layers"
  | "workflow"
  | "zap"
  | "check_circle"
  | "shield_check"
  | "trending_up"
  | "mouse_pointer"
  | "rocket"
  | "sparkles";

export interface SvgIconProps {
  name: ExplainerIconName;
  size?: number;
  style?: React.CSSProperties;
}

export const SvgIcon: React.FC<SvgIconProps> = ({ name, size = 28, style }) => {
  return (
    <Img
      src={staticFile(`assets/icons/svg/${name}.svg`)}
      style={{
        width: size,
        height: size,
        objectFit: "contain",
        display: "block",
        flexShrink: 0,
        ...style,
      }}
    />
  );
};

const LATIN_TOKEN_REGEX = /([A-Za-z0-9]+(?:[ .&/-][A-Za-z0-9]+)*)/g;

/**
 * Isolates Latin/English terms (Odoo, ERP, SAP, Oracle, Excel, Community, Enterprise)
 * inside <span dir="ltr"> so Arabic RTL punctuation & flow never breaks.
 */
export const MixedRtlText: React.FC<{
  text: string;
  latinStyle?: React.CSSProperties;
}> = ({ text, latinStyle }) => {
  const parts = text.split(LATIN_TOKEN_REGEX);
  return (
    <>
      {parts.map((part, idx) => {
        if (!part) return null;
        const isLatin = /^[A-Za-z0-9]/.test(part);
        if (isLatin) {
          return (
            <span
              key={idx}
              dir="ltr"
              style={{
                display: "inline-block",
                margin: "0 6px",
                fontFamily: EXPLAINER_FONTS.latin,
                unicodeBidi: "isolate",
                ...latinStyle,
              }}
            >
              {part}
            </span>
          );
        }
        return <React.Fragment key={idx}>{part}</React.Fragment>;
      })}
    </>
  );
};
