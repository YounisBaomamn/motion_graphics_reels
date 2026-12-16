export type BrandId =
  | "younis_editorial"
  | "satr_teal_gold"
  | "espresso_luxury"
  | "odoo_enterprise";

export interface BrandPalette {
  name: BrandId;
  displayName: string;
  watermark: string;
  bgPrimary: string;
  bgSecondary: string;
  dotGrid: string;
  surface: string;
  surfaceMuted: string;
  border: string;
  textPrimary: string;
  textMuted: string;
  accentPrimary: string;
  accentSecondary: string;
  accentSoft: string;
  success: string;
  cornerRadius: number;
}

export const BRAND_IDENTITIES: Record<BrandId, BrandPalette> = {
  younis_editorial: {
    name: "younis_editorial",
    displayName: "Younis Editorial (Warm Minimalist)",
    watermark: "يونس | YOUNIS",
    bgPrimary: "#F7F4EE",
    bgSecondary: "#EEE8DE",
    dotGrid: "#DCD6CC",
    surface: "#FFFFFF",
    surfaceMuted: "#F4F0EA",
    border: "#E4DED6",
    textPrimary: "#1E232A",
    textMuted: "#6B7280",
    accentPrimary: "#C84B31",
    accentSecondary: "#2563EB",
    accentSoft: "#FEE2DB",
    success: "#10B981",
    cornerRadius: 28,
  },
  satr_teal_gold: {
    name: "satr_teal_gold",
    displayName: "Editorial Teal & Warm Cream",
    watermark: "يونس | YOUNIS",
    bgPrimary: "#0B3B3C",
    bgSecondary: "#082B2C",
    dotGrid: "#165254",
    surface: "#FFFFFF",
    surfaceMuted: "#F1ECDC",
    border: "#DAD4C2",
    textPrimary: "#FAF6E8",
    textMuted: "#CBD5E1",
    accentPrimary: "#F59E0B",
    accentSecondary: "#0D9488",
    accentSoft: "#FEF3C7",
    success: "#10B981",
    cornerRadius: 28,
  },
  espresso_luxury: {
    name: "espresso_luxury",
    displayName: "Dark Espresso & Warm Gold",
    watermark: "يونس | YOUNIS",
    bgPrimary: "#120B07",
    bgSecondary: "#1C120C",
    dotGrid: "#302218",
    surface: "#201610",
    surfaceMuted: "#2D1F16",
    border: "#4E3828",
    textPrimary: "#F5EFE6",
    textMuted: "#BAA894",
    accentPrimary: "#E5A95E",
    accentSecondary: "#D4A373",
    accentSoft: "#422E1C",
    success: "#22C55E",
    cornerRadius: 28,
  },
  odoo_enterprise: {
    name: "odoo_enterprise",
    displayName: "Odoo Enterprise Purple & Teal",
    watermark: "يونس | YOUNIS",
    bgPrimary: "#F8F7FA",
    bgSecondary: "#EEEAF2",
    dotGrid: "#E0DAE6",
    surface: "#FFFFFF",
    surfaceMuted: "#F3F0F7",
    border: "#E2DBE8",
    textPrimary: "#1F2937",
    textMuted: "#6B7280",
    accentPrimary: "#714B67",
    accentSecondary: "#017E84",
    accentSoft: "#F3E8F0",
    success: "#10B981",
    cornerRadius: 26,
  },
};
