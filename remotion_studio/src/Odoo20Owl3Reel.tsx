import React from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { slide } from "@remotion/transitions/slide";
import { fade } from "@remotion/transitions/fade";
import {
  BadgeCheck,
  Blocks,
  CheckCircle2,
  Layers,
  Plug,
  ShieldCheck,
  XCircle,
  Zap,
} from "lucide-react";
import { z } from "zod";
import { BRAND_IDENTITIES, BrandPalette } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import odoo20NarrationJson from "./odoo20NarrationData.json";
import { NarrationData, RtlCaptions } from "./RtlCaptions";

loadArabicFonts();
const odoo20Narration = odoo20NarrationJson as NarrationData;

export const odoo20Owl3Schema = z.object({
  brand: z
    .enum([
      "odoo_enterprise",
      "younis_editorial",
      "satr_teal_gold",
      "espresso_luxury",
    ])
    .describe("الهوية البصرية"),
  textureOverlay: z
    .enum(["none", "paper-grain", "film-grain", "warm-leak"])
    .describe("خامة التأثير"),
  enableNarration: z.boolean().describe("صوت يونس v3"),
  showCaptions: z.boolean().describe("الترجمة المتزامنة"),
  enableMusic: z.boolean().describe("موسيقى خلفية"),
  enableSfx: z.boolean().describe("المؤثرات الصوتية"),
  handle: z.string().describe("حساب الإنستغرام"),
});

export type Odoo20Owl3Props = z.infer<typeof odoo20Owl3Schema>;

const SPRING_SNAPPY = { damping: 18, stiffness: 210, mass: 0.78 };
const TRANSITION_FRAMES = 12;

const getCardColors = (palette: BrandPalette) => {
  const isDark =
    palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  return {
    isDark,
    cardBg: isDark ? palette.surface : "#FFFFFF",
    cardBorder: palette.border,
    cardText:
      palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary,
    cardMuted: palette.name === "satr_teal_gold" ? "#4B5563" : palette.textMuted,
    softBg: isDark ? palette.surfaceMuted : "#F3F0F7",
  };
};

/* Custom Animated SVG Owl Mascot for OWL 3 (Odoo Purple & Teal) */
const OwlMascotSvg: React.FC<{
  frame: number;
  size?: number;
  accent?: string;
  secondary?: string;
}> = ({ frame, size = 120, accent = "#714B67", secondary = "#017E84" }) => {
  const bob = Math.sin(frame * 0.1) * 5;
  const blinkCycle = frame % 95;
  const eyeScaleY = blinkCycle >= 88 && blinkCycle <= 92 ? 0.12 : 1;

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 120 120"
      style={{
        transform: `translateY(${bob}px)`,
        filter: `drop-shadow(0 12px 24px ${accent}40)`,
      }}
    >
      <defs>
        <linearGradient id="owlBodyGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stopColor={accent} />
          <stop offset="100%" stopColor={secondary} />
        </linearGradient>
      </defs>
      {/* Ear Tufts */}
      <path d="M28 36 L18 16 L44 26 Z" fill="url(#owlBodyGrad)" />
      <path d="M92 36 L102 16 L76 26 Z" fill="url(#owlBodyGrad)" />
      {/* Main Body */}
      <rect x="22" y="24" width="76" height="80" rx="38" fill="url(#owlBodyGrad)" />
      {/* Belly */}
      <ellipse cx="60" cy="80" rx="22" ry="18" fill="rgba(255,255,255,0.22)" />
      {/* Eyes */}
      <g transform={`translate(43, 52) scale(1, ${eyeScaleY})`}>
        <circle cx="0" cy="0" r="13" fill="#FFFFFF" />
        <circle cx="2" cy="0" r="6.5" fill="#1F2937" />
        <circle cx="4" cy="-2" r="2.2" fill="#FFFFFF" />
      </g>
      <g transform={`translate(77, 52) scale(1, ${eyeScaleY})`}>
        <circle cx="0" cy="0" r="13" fill="#FFFFFF" />
        <circle cx="-2" cy="0" r="6.5" fill="#1F2937" />
        <circle cx="0" cy="-2" r="2.2" fill="#FFFFFF" />
      </g>
      {/* Beak */}
      <path d="M54 61 L66 61 L60 72 Z" fill="#F59E0B" />
      {/* Wings */}
      <path d="M22 56 C10 66, 12 88, 26 92" fill="none" stroke={secondary} strokeWidth="6" strokeLinecap="round" />
      <path d="M98 56 C110 66, 108 88, 94 92" fill="none" stroke={accent} strokeWidth="6" strokeLinecap="round" />
    </svg>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 1: Hook - Odoo 20 & OWL 3 officially removed this.env                */
/* -------------------------------------------------------------------------- */
const HookScene: React.FC<{
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { cardBg, cardBorder, cardText, cardMuted } = getCardColors(palette);

  const badgeEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const titleEnter = spring({
    frame: Math.max(0, frame - 10),
    fps,
    config: SPRING_SNAPPY,
  });
  const codeEnter = spring({
    frame: Math.max(0, frame - 24),
    fps,
    config: SPRING_SNAPPY,
  });
  const strikeProgress = interpolate(frame, [95, 118], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const stampEnter = spring({
    frame: Math.max(0, frame - 110),
    fps,
    config: { damping: 14, stiffness: 260, mass: 0.7 },
  });
  const envPulse = interpolate(
    frame,
    [200, 220, 240],
    [1, 1.05, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 56px 120px" : "80px 140px 80px",
        direction: "rtl",
      }}
    >
      {/* Animated Owl Mascot + Odoo 20 × OWL 3 Header */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 14,
          marginBottom: 24,
          opacity: badgeEnter,
          transform: `translateY(${interpolate(badgeEnter, [0, 1], [18, 0])}px)`,
        }}
      >
        <OwlMascotSvg
          frame={frame}
          size={isPortrait ? 118 : 104}
          accent={palette.accentPrimary}
          secondary={palette.accentSecondary}
        />
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            backgroundColor: palette.accentSoft,
            border: `1.5px solid ${palette.accentPrimary}55`,
            padding: "9px 24px",
            borderRadius: 999,
          }}
        >
          <span
            style={{
              fontFamily: "monospace",
              fontWeight: 800,
              fontSize: 22,
              color: palette.accentPrimary,
              direction: "ltr",
            }}
          >
            ODOO 20 × OWL 3
          </span>
        </div>
      </div>

      {/* Main Arabic Headline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 56 : 62,
          color: palette.textPrimary,
          textAlign: "center",
          lineHeight: 1.35,
          marginBottom: 36,
          overflow: "visible",
          opacity: titleEnter,
          transform: `translateY(${interpolate(titleEnter, [0, 1], [24, 0])}px)`,
        }}
      >
        أودو حذفت رسمياً
        <br />
        <span style={{ color: palette.accentPrimary }}>
          أهم ميزة للمطورين
        </span>
      </div>

      {/* Hero Card: this.env */}
      <div
        style={{
          position: "relative",
          width: "100%",
          maxWidth: isPortrait ? 820 : 940,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius + 4,
          border: `2px solid ${
            strikeProgress > 50 ? "#EF444488" : cardBorder
          }`,
          boxShadow: "0 24px 60px rgba(113, 75, 103, 0.14)",
          padding: isPortrait ? "44px 36px" : "42px 56px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
          opacity: codeEnter,
          transform: `scale(${
            interpolate(codeEnter, [0, 1], [0.92, 1]) * envPulse
          })`,
        }}
      >
        <div
          style={{
            position: "relative",
            display: "inline-flex",
            alignItems: "center",
            justifyContent: "center",
            padding: "12px 32px",
            borderRadius: 18,
            backgroundColor: "#161B22",
            direction: "ltr",
          }}
        >
          <span
            style={{
              fontFamily: "monospace",
              fontWeight: 800,
              fontSize: isPortrait ? 64 : 70,
              color: "#F8FAFC",
              opacity: interpolate(strikeProgress, [0, 100], [1, 0.5]),
            }}
          >
            this.env
          </span>
          <div
            style={{
              position: "absolute",
              left: 14,
              top: "52%",
              height: 7,
              borderRadius: 99,
              width: `calc(${strikeProgress}% - 28px)`,
              backgroundColor: "#EF4444",
            }}
          />
        </div>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            opacity: stampEnter,
            transform: `scale(${interpolate(stampEnter, [0, 1], [0.8, 1])})`,
          }}
        >
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 8,
              backgroundColor: "#FEE2E2",
              color: "#DC2626",
              padding: "8px 20px",
              borderRadius: 999,
              fontFamily: "monospace",
              fontWeight: 800,
              fontSize: 22,
              direction: "ltr",
            }}
          >
            <XCircle size={22} color="#DC2626" />
            REMOVED IN OWL 3
          </span>
        </div>

        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 28 : 30,
            color: cardMuted,
            textAlign: "center",
            lineHeight: 1.4,
          }}
        >
          وداعاً للاعتماد الضمني على{" "}
          <span
            style={{
              fontFamily: "monospace",
              fontWeight: 700,
              color: cardText,
              direction: "ltr",
              display: "inline-block",
            }}
          >
            this.env
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 2: Legacy OWL 2 - useSubEnv & this.env                               */
/* -------------------------------------------------------------------------- */
const LegacyOwl2Scene: React.FC<{
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const winEnter = spring({
    frame,
    fps,
    config: { damping: 22, stiffness: 280, mass: 0.65 },
  });

  // Highlight line 2 ("useSubEnv") around frame 105, then line 5 ("this.env") around frame 168
  const activeStep = frame < 160 ? 1 : 4;

  const lines = [
    { num: "01", text: "setup() {" },
    { num: "02", text: "  useSubEnv({ dashboardState });" },
    { num: "03", text: "}" },
    { num: "04", text: "// In Child Component:" },
    { num: "05", text: "const state = this.env.dashboardState;" },
  ];

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 48px 120px" : "80px 120px 80px",
        direction: "rtl",
      }}
    >
      {/* Section Header */}
      <div
        style={{
          textAlign: "center",
          marginBottom: 28,
          opacity: winEnter,
          transform: `translateY(${interpolate(winEnter, [0, 1], [18, 0])}px)`,
        }}
      >
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 46 : 52,
            color: palette.textPrimary,
            lineHeight: 1.35,
          }}
        >
          زمان في <span dir="ltr" style={{ color: palette.accentPrimary }}>OWL 2</span>
        </div>
        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 28 : 30,
            color: palette.textMuted,
          }}
        >
          كيف كنا نتشارك البيانات بين المكونات؟
        </div>
      </div>

      {/* Code Editor Window */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 920 : 1140,
          backgroundColor: "#161B22",
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.accentPrimary}55`,
          boxShadow: "0 24px 60px rgba(0,0,0,0.22)",
          overflow: "hidden",
          opacity: winEnter,
          transform: `translateY(${interpolate(winEnter, [0, 1], [32, 0])}px)`,
        }}
      >
        <div
          style={{
            height: 52,
            backgroundColor: "#0D1117",
            padding: "0 22px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            borderBottom: "1px solid #30363D",
          }}
        >
          <div style={{ display: "flex", gap: 9 }}>
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#FF5F56" }} />
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#FFBD2E" }} />
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#27C93F" }} />
          </div>
          <span style={{ color: "#8B949E", fontFamily: "monospace", fontSize: 20 }}>
            DashboardParent.js (OWL 2)
          </span>
          <div style={{ width: 48 }} />
        </div>

        <div style={{ padding: isPortrait ? "28px 24px" : "30px 36px", direction: "ltr" }}>
          {lines.map((line, idx) => {
            const isHighlighted = idx === activeStep;
            const isComment = idx === 3;
            return (
              <div
                key={line.num}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 18,
                  padding: "11px 16px",
                  borderRadius: 12,
                  backgroundColor: isHighlighted
                    ? `${palette.accentPrimary}33`
                    : "transparent",
                  borderLeft: isHighlighted
                    ? `4px solid ${palette.accentPrimary}`
                    : "4px solid transparent",
                  marginBottom: 6,
                }}
              >
                <span style={{ color: "#6E7681", fontFamily: "monospace", fontSize: 20, width: 28 }}>
                  {line.num}
                </span>
                <span
                  style={{
                    color: isComment
                      ? "#8B949E"
                      : isHighlighted
                      ? "#FFFFFF"
                      : "#C9D1D9",
                    fontFamily: "monospace",
                    fontWeight: isHighlighted ? 700 : 400,
                    fontSize: isPortrait ? 24 : 26,
                  }}
                >
                  {line.text}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 3: Shift to OWL 3 Plugins System                                     */
/* -------------------------------------------------------------------------- */
const PluginsShiftScene: React.FC<{
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { cardBg, cardBorder, cardText, cardMuted, softBg } = getCardColors(palette);

  const enter = spring({ frame, fps, config: SPRING_SNAPPY });
  const hubEnter = spring({
    frame: Math.max(0, frame - 22),
    fps,
    config: SPRING_SNAPPY,
  });

  const plugins = [
    { name: "StatePlugin", desc: "إدارة الحالة", icon: Layers, color: palette.accentPrimary },
    { name: "ServicePlugin", desc: "الخدمات العامة", icon: Plug, color: palette.accentSecondary },
    { name: "ActionPlugin", desc: "الاعتماديات", icon: Blocks, color: "#2563EB" },
  ];

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 52px 120px" : "80px 140px 80px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 52 : 58,
          color: palette.textPrimary,
          textAlign: "center",
          lineHeight: 1.35,
          marginBottom: 28,
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [20, 0])}px)`,
        }}
      >
        اليوم في <span dir="ltr" style={{ color: palette.accentPrimary }}>OWL 3</span>
        <br />
        <span style={{ color: palette.accentSecondary }}>
          التحول الكامل إلى الـ Plugins
        </span>
      </div>

      {/* Architecture Transition Container */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 880 : 1080,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius + 6,
          border: `2px solid ${cardBorder}`,
          boxShadow: "0 24px 60px rgba(113, 75, 103, 0.12)",
          padding: isPortrait ? "36px 32px" : "38px 52px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 24,
          opacity: enter,
        }}
      >
        {/* Top Deprecated Bar */}
        <div
          style={{
            width: "100%",
            padding: "14px 24px",
            borderRadius: 18,
            backgroundColor: softBg,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
          }}
        >
          <span
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: 24,
              color: cardMuted,
            }}
          >
            البنية السابقة
          </span>
          <span
            style={{
              fontFamily: "monospace",
              fontWeight: 700,
              fontSize: 24,
              color: "#DC2626",
              textDecoration: "line-through",
              direction: "ltr",
            }}
          >
            this.env Tree
          </span>
        </div>

        {/* Animated Owl Hub Badge */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            transform: `scale(${interpolate(hubEnter, [0, 1], [0.75, 1])})`,
          }}
        >
          <OwlMascotSvg frame={frame} size={74} accent={palette.accentPrimary} secondary={palette.accentSecondary} />
          <div
            style={{
              width: 48,
              height: 48,
              borderRadius: 999,
              backgroundColor: palette.accentSecondary,
              color: "#FFFFFF",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              boxShadow: `0 8px 20px ${palette.accentSecondary}44`,
            }}
          >
            <Zap size={24} color="#FFFFFF" />
          </div>
        </div>

        {/* New OWL 3 Plugin Hub */}
        <div
          style={{
            width: "100%",
            display: "grid",
            gridTemplateColumns: isPortrait ? "1fr" : "1fr 1fr 1fr",
            gap: 16,
            opacity: hubEnter,
            transform: `translateY(${interpolate(hubEnter, [0, 1], [20, 0])}px)`,
          }}
        >
          {plugins.map((p, idx) => {
            const pSpring = spring({
              frame: Math.max(0, frame - (28 + idx * 10)),
              fps,
              config: SPRING_SNAPPY,
            });
            const IconComp = p.icon;
            return (
              <div
                key={p.name}
                style={{
                  backgroundColor: `${p.color}12`,
                  border: `2px solid ${p.color}44`,
                  borderRadius: 20,
                  padding: isPortrait ? "18px 24px" : "24px 20px",
                  display: "flex",
                  flexDirection: isPortrait ? "row" : "column",
                  alignItems: "center",
                  justifyContent: isPortrait ? "space-between" : "center",
                  gap: 14,
                  opacity: pSpring,
                  transform: `scale(${interpolate(pSpring, [0, 1], [0.9, 1])})`,
                }}
              >
                <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                  <div
                    style={{
                      width: 48,
                      height: 48,
                      borderRadius: 14,
                      backgroundColor: p.color,
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <IconComp size={24} color="#FFFFFF" />
                  </div>
                  <span
                    style={{
                      fontFamily: "monospace",
                      fontWeight: 800,
                      fontSize: 24,
                      color: cardText,
                      direction: "ltr",
                    }}
                  >
                    {p.name}
                  </span>
                </div>
                <span
                  style={{
                    fontFamily: "CairoArabic, sans-serif",
                    fontWeight: 700,
                    fontSize: 22,
                    color: p.color,
                  }}
                >
                  {p.desc}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 4: The Clear Rule - Live IDE Refactoring (useSubEnv -> providePlugins) */
/* -------------------------------------------------------------------------- */
const MigrationRulesScene: React.FC<{
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const editorEnter = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: SPRING_SNAPPY,
  });

  // Block 1: useSubEnv -> providePlugins (slower, natural typing speed)
  const strike1 = interpolate(frame, [22, 40], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const newLine1Text = "providePlugins([StatePlugin]);";
  const type1Progress = interpolate(frame, [44, 122], [0, newLine1Text.length], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const typed1 = newLine1Text.slice(0, Math.floor(type1Progress));
  const showLine1 = frame >= 42;
  const cursor1On = frame >= 42 && frame < 132 && Math.floor(frame / 8) % 2 === 0;

  // Block 2: this.env.state -> usePlugin
  const block2Enter = spring({
    frame: Math.max(0, frame - 132),
    fps,
    config: SPRING_SNAPPY,
  });
  const strike2 = interpolate(frame, [144, 162], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const newLine2Text = "const state = usePlugin(StatePlugin);";
  const type2Progress = interpolate(frame, [166, 248], [0, newLine2Text.length], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const typed2 = newLine2Text.slice(0, Math.floor(type2Progress));
  const showLine2 = frame >= 164;
  const cursor2On = frame >= 164 && frame < 258 && Math.floor(frame / 8) % 2 === 0;

  // Bottom pill ("لا متغيرات خفية بعد اليوم")
  const footerEnter = spring({
    frame: Math.max(0, frame - 254),
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 44px 120px" : "80px 120px 80px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 50 : 56,
          color: palette.textPrimary,
          textAlign: "center",
          marginBottom: 28,
          opacity: headerEnter,
          transform: `translateY(${interpolate(headerEnter, [0, 1], [18, 0])}px)`,
        }}
      >
        القاعدة <span style={{ color: palette.accentPrimary }}>واضحة</span>
      </div>

      {/* Live IDE Diff / Refactoring Window */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 940 : 1140,
          backgroundColor: "#161B22",
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.accentPrimary}66`,
          boxShadow: "0 26px 64px rgba(0,0,0,0.24)",
          overflow: "hidden",
          opacity: editorEnter,
          transform: `translateY(${interpolate(editorEnter, [0, 1], [24, 0])}px)`,
        }}
      >
        {/* Mac IDE Header */}
        <div
          style={{
            height: 52,
            backgroundColor: "#0D1117",
            padding: "0 22px",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            borderBottom: "1px solid #30363D",
          }}
        >
          <div style={{ display: "flex", gap: 9 }}>
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#FF5F56" }} />
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#FFBD2E" }} />
            <div style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#27C93F" }} />
          </div>
          <span style={{ color: "#8B949E", fontFamily: "monospace", fontSize: 19 }}>
            Migration.js • OWL 2 → OWL 3
          </span>
          <span
            style={{
              backgroundColor: `${palette.success}22`,
              color: palette.success,
              fontFamily: "monospace",
              fontWeight: 700,
              fontSize: 14,
              padding: "3px 10px",
              borderRadius: 999,
            }}
          >
            REFACTOR
          </span>
        </div>

        {/* Code Body */}
        <div
          style={{
            padding: isPortrait ? "28px 24px" : "30px 36px",
            direction: "ltr",
            display: "flex",
            flexDirection: "column",
            gap: 10,
          }}
        >
          {/* Section 1 Label */}
          <div
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: 22,
              color: "#8B949E",
              direction: "rtl",
              textAlign: "right",
              marginBottom: 4,
            }}
          >
            // 1. توفير البيانات من المكون الأب
          </div>

          {/* Old Line 1 */}
          <div
            style={{
              position: "relative",
              display: "flex",
              alignItems: "center",
              gap: 14,
              padding: "12px 16px",
              borderRadius: 12,
              backgroundColor: strike1 > 10 ? "rgba(239, 68, 68, 0.14)" : "rgba(255,255,255,0.03)",
              borderLeft: `4px solid ${strike1 > 10 ? "#EF4444" : "#30363D"}`,
            }}
          >
            <span style={{ color: "#EF4444", fontFamily: "monospace", fontWeight: 800, fontSize: 22 }}>
              -
            </span>
            <div style={{ position: "relative", display: "inline-block" }}>
              <span
                style={{
                  fontFamily: "monospace",
                  fontWeight: 600,
                  fontSize: isPortrait ? 25 : 27,
                  color: strike1 > 20 ? "#FCA5A5" : "#E5E7EB",
                  opacity: interpolate(strike1, [0, 100], [1, 0.55]),
                }}
              >
                useSubEnv({"{ state }"});
              </span>
              <div
                style={{
                  position: "absolute",
                  left: 0,
                  top: "52%",
                  height: 3.5,
                  width: `${strike1}%`,
                  backgroundColor: "#EF4444",
                  borderRadius: 99,
                }}
              />
            </div>
          </div>

          {/* New Line 1 (Live Typed) */}
          {showLine1 && (
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 14,
                padding: "14px 16px",
                borderRadius: 12,
                backgroundColor: "rgba(16, 185, 129, 0.16)",
                borderLeft: `4px solid ${palette.success}`,
              }}
            >
              <span style={{ color: palette.success, fontFamily: "monospace", fontWeight: 800, fontSize: 22 }}>
                +
              </span>
              <span
                style={{
                  fontFamily: "monospace",
                  fontWeight: 700,
                  fontSize: isPortrait ? 25 : 27,
                  color: "#FFFFFF",
                }}
              >
                {typed1}
                {cursor1On && (
                  <span style={{ color: palette.accentSecondary, fontWeight: 900 }}>|</span>
                )}
              </span>
            </div>
          )}

          {/* Divider */}
          <div style={{ height: 1, backgroundColor: "#30363D", margin: "12px 0" }} />

          {/* Section 2 */}
          <div style={{ opacity: block2Enter, transform: `translateY(${interpolate(block2Enter, [0, 1], [16, 0])}px)` }}>
            <div
              style={{
                fontFamily: "CairoArabic, sans-serif",
                fontWeight: 700,
                fontSize: 22,
                color: "#8B949E",
                direction: "rtl",
                textAlign: "right",
                marginBottom: 10,
              }}
            >
              // 2. الوصول الصريح من المكونات الفرعية
            </div>

            {/* Old Line 2 */}
            <div
              style={{
                position: "relative",
                display: "flex",
                alignItems: "center",
                gap: 14,
                padding: "12px 16px",
                borderRadius: 12,
                backgroundColor: strike2 > 10 ? "rgba(239, 68, 68, 0.14)" : "rgba(255,255,255,0.03)",
                borderLeft: `4px solid ${strike2 > 10 ? "#EF4444" : "#30363D"}`,
                marginBottom: 10,
              }}
            >
              <span style={{ color: "#EF4444", fontFamily: "monospace", fontWeight: 800, fontSize: 22 }}>
                -
              </span>
              <div style={{ position: "relative", display: "inline-block" }}>
                <span
                  style={{
                    fontFamily: "monospace",
                    fontWeight: 600,
                    fontSize: isPortrait ? 24 : 26,
                    color: strike2 > 20 ? "#FCA5A5" : "#E5E7EB",
                    opacity: interpolate(strike2, [0, 100], [1, 0.55]),
                  }}
                >
                  const state = this.env.state;
                </span>
                <div
                  style={{
                    position: "absolute",
                    left: 0,
                    top: "52%",
                    height: 3.5,
                    width: `${strike2}%`,
                    backgroundColor: "#EF4444",
                    borderRadius: 99,
                  }}
                />
              </div>
            </div>

            {/* New Line 2 (Live Typed) */}
            {showLine2 && (
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 14,
                  padding: "14px 16px",
                  borderRadius: 12,
                  backgroundColor: "rgba(16, 185, 129, 0.16)",
                  borderLeft: `4px solid ${palette.success}`,
                }}
              >
                <span style={{ color: palette.success, fontFamily: "monospace", fontWeight: 800, fontSize: 22 }}>
                  +
                </span>
                <span
                  style={{
                    fontFamily: "monospace",
                    fontWeight: 700,
                    fontSize: isPortrait ? 23 : 26,
                    color: "#FFFFFF",
                  }}
                >
                  {typed2}
                  {cursor2On && (
                    <span style={{ color: palette.accentSecondary, fontWeight: 900 }}>|</span>
                  )}
                </span>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Bottom Guarantee Pill */}
      <div
        style={{
          marginTop: 26,
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          padding: "14px 32px",
          borderRadius: 999,
          backgroundColor: `${palette.success}18`,
          border: `2px solid ${palette.success}`,
          opacity: footerEnter,
          transform: `scale(${interpolate(footerEnter, [0, 1], [0.88, 1])})`,
        }}
      >
        <CheckCircle2 size={26} color={palette.success} />
        <span
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: 28,
            color: palette.textPrimary,
          }}
        >
          لا متغيرات خفية بعد اليوم
        </span>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 5: Architectural Impact - Global Plugins (Modular, Fast, Safe)       */
/* -------------------------------------------------------------------------- */
const GlobalPluginsImpactScene: React.FC<{
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { cardBg, cardBorder, cardText, cardMuted, softBg } = getCardColors(palette);

  const headerEnter = spring({ frame, fps, config: SPRING_SNAPPY });

  const step1Services = spring({
    frame: Math.max(0, frame - 100),
    fps,
    config: SPRING_SNAPPY,
  });
  const step2Strike = interpolate(frame, [124, 138], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const step3Arrow = spring({
    frame: Math.max(0, frame - 138),
    fps,
    config: SPRING_SNAPPY,
  });
  const step4Plugins = spring({
    frame: Math.max(0, frame - 152),
    fps,
    config: { damping: 14, stiffness: 240, mass: 0.72 },
  });

  const pillars = [
    {
      delay: 245,
      title: "بنية برمجية محكمة",
      desc: "عزل تام لكل خدمة في Plugin مستقل ومنظم",
      icon: Layers,
      color: palette.accentPrimary,
    },
    {
      delay: 275,
      title: "أداء أسرع",
      desc: "تحميل ذكي وتمرير مباشر بدون تتبع شجرة معقد",
      icon: Zap,
      color: palette.accentSecondary,
    },
    {
      delay: 305,
      title: "آمنة تماماً",
      desc: "اعتماديات صريحة Type-Safe تمنع الأخطاء الخفية",
      icon: ShieldCheck,
      color: palette.success,
    },
  ];

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 48px 120px" : "80px 120px 80px",
        direction: "rtl",
      }}
    >
      {/* Headline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 48 : 54,
          color: palette.textPrimary,
          textAlign: "center",
          lineHeight: 1.35,
          marginBottom: 24,
          opacity: headerEnter,
          transform: `translateY(${interpolate(headerEnter, [0, 1], [18, 0])}px)`,
        }}
      >
        تحول جذري في <span style={{ color: palette.accentPrimary }}>بنية أودو</span>
      </div>

      {/* Step-by-Step Transformation */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1080,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius,
          border: `2px solid ${cardBorder}`,
          boxShadow: "0 16px 40px rgba(113, 75, 103, 0.1)",
          padding: "24px 30px",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 20,
          marginBottom: 24,
          direction: "ltr",
          opacity: step1Services,
          transform: `translateY(${interpolate(step1Services, [0, 1], [16, 0])}px)`,
        }}
      >
        {/* 1. Odoo Services + 2. Animated Strikethrough */}
        <div
          style={{
            position: "relative",
            padding: "10px 20px",
            borderRadius: 14,
            backgroundColor: softBg,
            opacity: step1Services,
            transform: `scale(${interpolate(step1Services, [0, 1], [0.85, 1])})`,
          }}
        >
          <span
            style={{
              fontFamily: "monospace",
              fontWeight: 700,
              fontSize: isPortrait ? 24 : 28,
              color: step2Strike > 20 ? "#DC2626" : cardMuted,
              opacity: interpolate(step2Strike, [0, 100], [1, 0.6]),
            }}
          >
            Odoo Services
          </span>
          <div
            style={{
              position: "absolute",
              left: 12,
              top: "52%",
              height: 3.5,
              borderRadius: 99,
              width: `calc(${step2Strike}% - 24px)`,
              backgroundColor: "#EF4444",
            }}
          />
        </div>

        {/* 3. Animated Arrow */}
        <span
          style={{
            color: palette.accentSecondary,
            fontSize: 32,
            fontWeight: 900,
            opacity: step3Arrow,
            transform: `translateX(${interpolate(step3Arrow, [0, 1], [-14, 0])}px) scale(${interpolate(step3Arrow, [0, 1], [0.6, 1])})`,
          }}
        >
          →
        </span>

        {/* 4. Global Plugins Widget */}
        <div
          style={{
            fontFamily: "monospace",
            fontWeight: 800,
            fontSize: isPortrait ? 26 : 30,
            color: "#FFFFFF",
            backgroundColor: palette.accentSecondary,
            padding: "12px 24px",
            borderRadius: 14,
            boxShadow: `0 12px 28px ${palette.accentSecondary}44`,
            opacity: step4Plugins,
            transform: `scale(${interpolate(step4Plugins, [0, 1], [0.78, 1])})`,
          }}
        >
          Global Plugins
        </div>
      </div>

      {/* 3 Pillar Cards */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1080,
          display: "grid",
          gridTemplateColumns: isPortrait ? "1fr" : "1fr 1fr 1fr",
          gap: 18,
        }}
      >
        {pillars.map((p, idx) => {
          const itemEnter = spring({
            frame: Math.max(0, frame - p.delay),
            fps,
            config: SPRING_SNAPPY,
          });
          const IconComp = p.icon;
          return (
            <div
              key={idx}
              style={{
                backgroundColor: cardBg,
                borderRadius: palette.cornerRadius - 2,
                border: `2px solid ${cardBorder}`,
                borderRight: isPortrait ? `8px solid ${p.color}` : `2px solid ${cardBorder}`,
                borderTop: !isPortrait ? `8px solid ${p.color}` : undefined,
                boxShadow: "0 14px 36px rgba(113, 75, 103, 0.08)",
                padding: isPortrait ? "22px 26px" : "28px 24px",
                display: "flex",
                flexDirection: isPortrait ? "row" : "column",
                alignItems: isPortrait ? "center" : "flex-start",
                gap: 18,
                opacity: itemEnter,
                transform: `translateY(${interpolate(itemEnter, [0, 1], [24, 0])}px)`,
              }}
            >
              <div
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: 16,
                  backgroundColor: `${p.color}18`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  flexShrink: 0,
                }}
              >
                <IconComp size={28} color={p.color} />
              </div>
              <div>
                <div
                  style={{
                    fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                    fontWeight: 800,
                    fontSize: isPortrait ? 30 : 28,
                    color: cardText,
                    marginBottom: 4,
                  }}
                >
                  {p.title}
                </div>
                <div
                  style={{
                    fontFamily: "CairoArabic, sans-serif",
                    fontWeight: 600,
                    fontSize: isPortrait ? 22 : 21,
                    color: cardMuted,
                    lineHeight: 1.4,
                  }}
                >
                  {p.desc}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 6: Instagram Follow CTA (Easymotion Style)                           */
/* -------------------------------------------------------------------------- */
const Odoo20CtaScene: React.FC<{
  palette: BrandPalette;
  handle: string;
  isPortrait: boolean;
}> = ({ palette, handle, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const titleEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const cardEnter = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: SPRING_SNAPPY,
  });
  const btnEnter = spring({
    frame: Math.max(0, frame - 22),
    fps,
    config: SPRING_SNAPPY,
  });

  // Cursor glides in (frames 46..78), clicks at frame 84, button switches to Following at frame 88
  const cursorX = interpolate(frame, [46, 78], [160, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cursorY = interpolate(frame, [46, 78], [140, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cursorOpacity = interpolate(
    frame,
    [44, 54, 118, 134],
    [0, 1, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Click press bounce around frame 84
  const clickScale = interpolate(
    frame,
    [80, 84, 90],
    [1, 0.9, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const isFollowing = frame >= 86;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "100px 48px 120px" : "80px 140px 80px",
        direction: "rtl",
      }}
    >
      {/* Arabic CTA Headline */}
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 48 : 54,
          color: palette.textPrimary,
          textAlign: "center",
          lineHeight: 1.4,
          marginBottom: 42,
          opacity: titleEnter,
          transform: `translateY(${interpolate(titleEnter, [0, 1], [20, 0])}px)`,
        }}
      >
        تابعنا لمعرفة المزيد عن{" "}
        <span dir="ltr" style={{ color: palette.accentPrimary, display: "inline-block" }}>
          Odoo
        </span>{" "}
        ومميزاتها
      </div>

      {/* Easymotion-Style Instagram Follow Pill Card */}
      <div
        style={{
          position: "relative",
          width: "100%",
          maxWidth: isPortrait ? 920 : 980,
          backgroundColor: "#FFFFFF",
          borderRadius: 38,
          border: `1.5px solid ${palette.border}`,
          boxShadow: "0 28px 70px rgba(0, 0, 0, 0.12)",
          padding: isPortrait ? "30px 32px" : "34px 44px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: isPortrait ? 20 : 28,
          direction: "ltr",
          opacity: cardEnter,
          transform: `scale(${interpolate(cardEnter, [0, 1], [0.9, 1])}) translateY(${interpolate(cardEnter, [0, 1], [24, 0])}px)`,
        }}
      >
        {/* Left: Avatar with Instagram Gradient Story Ring + Account Info */}
        <div style={{ display: "flex", alignItems: "center", gap: isPortrait ? 20 : 26, minWidth: 0 }}>
          <div
            style={{
              width: isPortrait ? 104 : 112,
              height: isPortrait ? 104 : 112,
              borderRadius: 999,
              padding: 5,
              background:
                "linear-gradient(45deg, #f09433 0%, #e6683c 25%, #dc2743 50%, #cc2366 75%, #bc1888 100%)",
              flexShrink: 0,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <div
              style={{
                width: "100%",
                height: "100%",
                borderRadius: 999,
                backgroundColor: "#FFFFFF",
                padding: 4,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                overflow: "hidden",
              }}
            >
              <Img
                src={staticFile("images/younis_avatar.jpg")}
                style={{
                  width: "100%",
                  height: "100%",
                  borderRadius: 999,
                  objectFit: "cover",
                  objectPosition: "center 18%",
                }}
              />
            </div>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 4, minWidth: 0 }}>
            <div
              style={{
                fontFamily: "Georgia, 'Times New Roman', serif",
                fontStyle: "italic",
                fontWeight: 800,
                fontSize: isPortrait ? 38 : 42,
                color: "#18181B",
                lineHeight: 1.15,
              }}
            >
              Instagram
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <span
                style={{
                  fontFamily: "system-ui, -apple-system, sans-serif",
                  fontWeight: 600,
                  fontSize: isPortrait ? 26 : 28,
                  color: "#6B7280",
                }}
              >
                {handle.replace(/^@/, "")}
              </span>
              <BadgeCheck size={26} color="#FFFFFF" fill="#3897F0" />
            </div>
          </div>
        </div>

        {/* Right: Follow -> Following Button + Animated Cursor */}
        <div
          style={{
            position: "relative",
            flexShrink: 0,
            opacity: btnEnter,
            transform: `scale(${interpolate(btnEnter, [0, 1], [0.75, 1]) * clickScale})`,
          }}
        >
          <div
            style={{
              backgroundColor: isFollowing ? "#EFEFEF" : "#3897F0",
              color: isFollowing ? "#18181B" : "#FFFFFF",
              padding: isPortrait ? "16px 34px" : "18px 42px",
              borderRadius: 18,
              fontFamily: "system-ui, -apple-system, sans-serif",
              fontWeight: 700,
              fontSize: isPortrait ? 28 : 30,
              minWidth: isPortrait ? 175 : 195,
              textAlign: "center",
              boxShadow: isFollowing ? "none" : "0 10px 24px rgba(56, 151, 240, 0.35)",
            }}
          >
            {isFollowing ? "Following" : "Follow"}
          </div>

          {/* Animated Mouse Pointer */}
          <svg
            width="48"
            height="48"
            viewBox="0 0 24 24"
            style={{
              position: "absolute",
              right: 26,
              bottom: -20,
              opacity: cursorOpacity,
              transform: `translate(${cursorX}px, ${cursorY}px) scale(${clickScale})`,
              filter: "drop-shadow(0 4px 8px rgba(0,0,0,0.28))",
              pointerEvents: "none",
            }}
          >
            <path
              d="M5 3l14 9-6.5 1.8L9 20z"
              fill="#FFFFFF"
              stroke="#18181B"
              strokeWidth="1.8"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Main Composition                                                           */
/* -------------------------------------------------------------------------- */
export const Odoo20Owl3Reel: React.FC<Odoo20Owl3Props> = ({
  brand,
  textureOverlay,
  enableNarration,
  showCaptions,
  enableMusic,
  enableSfx,
  handle,
}) => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[brand];

  const driftX = (frame * 0.45) % 48;
  const progressPct = Math.min(100, (frame / durationInFrames) * 100);

  const textureFile =
    textureOverlay === "paper-grain"
      ? "textures/paper_grain.png"
      : textureOverlay === "film-grain"
      ? "textures/film_grain.png"
      : textureOverlay === "warm-leak"
      ? "textures/warm_leak.png"
      : null;

  const musicVol = interpolate(
    frame,
    [durationInFrames - 30, durationInFrames],
    [0.06, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(160deg, ${palette.bgPrimary} 0%, #EFEAF4 55%, #E8F3F4 100%)`,
        overflow: "hidden",
      }}
    >
      {/* Animated Odoo-Branded Dot Grid */}
      <div
        style={{
          position: "absolute",
          inset: -48,
          backgroundImage: `radial-gradient(${palette.dotGrid} 2.2px, transparent 2.2px)`,
          backgroundSize: "48px 48px",
          transform: `translateX(${driftX}px)`,
          opacity: 0.72,
        }}
      />

      {/* Soft Animated Odoo Purple & Teal Ambient Washes */}
      <div
        style={{
          position: "absolute",
          top: -180 + Math.sin(frame * 0.025) * 28,
          right: -140 + Math.cos(frame * 0.02) * 28,
          width: 680,
          height: 680,
          borderRadius: 999,
          background: `radial-gradient(circle, ${palette.accentPrimary}22 0%, transparent 68%)`,
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "absolute",
          bottom: -180 + Math.cos(frame * 0.022) * 32,
          left: -160 + Math.sin(frame * 0.02) * 32,
          width: 660,
          height: 660,
          borderRadius: 999,
          background: `radial-gradient(circle, ${palette.accentSecondary}1E 0%, transparent 68%)`,
          pointerEvents: "none",
        }}
      />

      {/* Voice + Music */}
      {enableNarration && (
        <Audio src={staticFile(odoo20Narration.audioFile)} volume={1} />
      )}
      {enableMusic && (
        <Audio src={staticFile("audio/tech_beat.wav")} volume={musicVol} />
      )}

      {/* Synchronized Scenes (Total = 310+287+196+346+386+175 - 5*12 = 1640 frames) */}
      <TransitionSeries>
        {/* 1. Hook: 0.00s - 9.93s (frames 0..310) */}
        <TransitionSeries.Sequence durationInFrames={310}>
          {enableSfx && (
            <>
              <Sequence from={105} durationInFrames={18}>
                <Audio src={staticFile("sfx/sfx_slash_sharp.wav")} volume={0.42} />
              </Sequence>
              <Sequence from={118} durationInFrames={18}>
                <Audio src={staticFile("sfx/sfx_stamp_thud.wav")} volume={0.48} />
              </Sequence>
            </>
          )}
          <HookScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        {/* 2. Legacy OWL 2: 9.93s - 19.10s (frames 298..585) */}
        <TransitionSeries.Sequence durationInFrames={287}>
          {enableSfx && (
            <>
              <Sequence from={0} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_swish_clean.wav")} volume={0.38} />
              </Sequence>
              <Sequence from={110} durationInFrames={15}>
                <Audio src={staticFile("sfx/sfx_click_1.wav")} volume={0.45} />
              </Sequence>
              <Sequence from={190} durationInFrames={15}>
                <Audio src={staticFile("sfx/sfx_click_2.wav")} volume={0.45} />
              </Sequence>
            </>
          )}
          <LegacyOwl2Scene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        {/* 3. OWL 3 Plugins Shift: 19.10s - 25.24s (frames 573..769) */}
        <TransitionSeries.Sequence durationInFrames={196}>
          {enableSfx && (
            <>
              <Sequence from={0} durationInFrames={28}>
                <Audio src={staticFile("sfx/sfx_whoosh_short.mp3")} volume={0.35} />
              </Sequence>
              <Sequence from={28} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pop_new_1.wav")} volume={0.5} />
              </Sequence>
              <Sequence from={38} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pop_new_2.wav")} volume={0.5} />
              </Sequence>
              <Sequence from={48} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pop_new_3.wav")} volume={0.5} />
              </Sequence>
            </>
          )}
          <PluginsShiftScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-bottom" })}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        {/* 4. Clear Migration Rules: 25.24s - 36.38s (frames 757..1103) */}
        <TransitionSeries.Sequence durationInFrames={346}>
          {enableSfx && (
            <>
              <Sequence from={22} durationInFrames={18}>
                <Audio src={staticFile("sfx/sfx_swoosh_cut.wav")} volume={0.38} />
              </Sequence>
              <Sequence from={44} durationInFrames={78}>
                <Audio src={staticFile("sfx/keyboard_typing.wav")} volume={0.48} />
              </Sequence>
              <Sequence from={144} durationInFrames={18}>
                <Audio src={staticFile("sfx/sfx_swoosh_cut.wav")} volume={0.38} />
              </Sequence>
              <Sequence from={166} durationInFrames={82}>
                <Audio src={staticFile("sfx/keyboard_typing.wav")} volume={0.48} />
              </Sequence>
              <Sequence from={254} durationInFrames={36}>
                <Audio src={staticFile("sfx/sfx_success_pill.wav")} volume={0.45} />
              </Sequence>
            </>
          )}
          <MigrationRulesScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        {/* 5. Global Plugins Architectural Impact: 36.38s - 48.83s (frames 1091..1477) */}
        <TransitionSeries.Sequence durationInFrames={386}>
          {enableSfx && (
            <>
              <Sequence from={0} durationInFrames={28}>
                <Audio src={staticFile("sfx/sfx_whoosh_short.mp3")} volume={0.3} />
              </Sequence>
              <Sequence from={100} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_blob.wav")} volume={0.45} />
              </Sequence>
              <Sequence from={124} durationInFrames={18}>
                <Audio src={staticFile("sfx/sfx_slash_sharp.wav")} volume={0.4} />
              </Sequence>
              <Sequence from={138} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_switch.wav")} volume={0.45} />
              </Sequence>
              <Sequence from={152} durationInFrames={24}>
                <Audio src={staticFile("sfx/sfx_ping_clean.wav")} volume={0.48} />
              </Sequence>
              <Sequence from={255} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pillar_1.wav")} volume={0.42} />
              </Sequence>
              <Sequence from={285} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pillar_2.wav")} volume={0.42} />
              </Sequence>
              <Sequence from={315} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pillar_3.wav")} volume={0.42} />
              </Sequence>
            </>
          )}
          <GlobalPluginsImpactScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        {/* 6. Instagram Follow CTA: 48.83s - 54.67s (frames 1465..1640) */}
        <TransitionSeries.Sequence durationInFrames={175}>
          {enableSfx && (
            <>
              <Sequence from={8} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_pop_new_1.wav")} volume={0.42} />
              </Sequence>
              <Sequence from={84} durationInFrames={15}>
                <Audio src={staticFile("sfx/sfx_click_1.wav")} volume={0.5} />
              </Sequence>
              <Sequence from={88} durationInFrames={40}>
                <Audio src={staticFile("sfx/sfx_cta_alert.wav")} volume={0.42} />
              </Sequence>
            </>
          )}
          <Odoo20CtaScene
            palette={palette}
            handle={handle}
            isPortrait={isPortrait}
          />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {/* Top Progress Bar */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          backgroundColor: `${palette.border}66`,
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progressPct}%`,
            background: `linear-gradient(90deg, ${palette.accentPrimary}, ${palette.accentSecondary})`,
          }}
        />
      </div>

      {/* Word-by-word RTL Captions (toggled off by default) */}
      {showCaptions && (
        <RtlCaptions
          beats={odoo20Narration.beats}
          palette={palette}
          isPortrait={isPortrait}
        />
      )}

      {/* Editorial Texture */}
      {textureFile && (
        <Img
          src={staticFile(textureFile)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: textureOverlay === "paper-grain" ? 0.16 : 0.35,
            mixBlendMode: textureOverlay === "warm-leak" ? "screen" : "multiply",
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
