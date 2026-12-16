import { loadFont } from "@remotion/google-fonts/IBMPlexSansArabic";

const { fontFamily } = loadFont("normal", {
  weights: ["400", "600", "700"],
  subsets: ["arabic", "latin"],
});

export type ModuleKey = "sales" | "accounting" | "inventory" | "hr";

export interface ModuleTheme {
  key: ModuleKey;
  label: string;
  accent: string;
  secondary: string;
  softBg: string;
  secondarySoftBg: string;
  glow: string;
}

export const GLOBAL_TOKENS = {
  canvasBg: "#F9F9FB",
  gridDotColor: "rgba(15, 23, 42, 0.055)",
  gridSize: 32,
  cardBg: "#FFFFFF",
  cardBorder: "#E5E7EB",
  cardShadow: "0 24px 60px rgba(15, 23, 42, 0.07)",
  textPrimary: "#0F172A",
  textMuted: "#64748B",
  odooPurple: "#714B67",
  odooTeal: "#017E84",
  success: "#10B981",
  successBg: "#ECFDF5",
  danger: "#EF4444",
  dangerBg: "#FEF2F2",
  warning: "#D97706",
  warningBg: "#FFFBEB",
  fontFamily: `${fontFamily}, "IBMPlexSansArabic", sans-serif`,
} as const;

export const MODULE_THEMES: Record<ModuleKey, ModuleTheme> = {
  sales: {
    key: "sales",
    label: "أودو 20 • المبيعات",
    accent: "#714B67",
    secondary: "#017E84",
    softBg: "#F4EEF2",
    secondarySoftBg: "#E6F4F5",
    glow: "rgba(113, 75, 103, 0.11)",
  },
  accounting: {
    key: "accounting",
    label: "أودو 20 • المحاسبة",
    accent: "#017E84",
    secondary: "#714B67",
    softBg: "#E6F4F5",
    secondarySoftBg: "#F4EEF2",
    glow: "rgba(1, 126, 132, 0.11)",
  },
  inventory: {
    key: "inventory",
    label: "أودو 20 • المخزون",
    accent: "#D97706",
    secondary: "#714B67",
    softBg: "#FEF3C7",
    secondarySoftBg: "#F4EEF2",
    glow: "rgba(217, 119, 6, 0.10)",
  },
  hr: {
    key: "hr",
    label: "أودو 20 • الموارد البشرية",
    accent: "#7C3AED",
    secondary: "#017E84",
    softBg: "#F3E8FF",
    secondarySoftBg: "#E6F4F5",
    glow: "rgba(124, 58, 237, 0.10)",
  },
};

export const SPRING_CURSOR = {
  damping: 16,
  stiffness: 100,
  mass: 0.9,
} as const;

export const SPRING_SNAPPY = {
  damping: 18,
  stiffness: 200,
  mass: 0.8,
} as const;

export const SPRING_SMOOTH = {
  damping: 22,
  stiffness: 150,
  mass: 0.9,
} as const;
