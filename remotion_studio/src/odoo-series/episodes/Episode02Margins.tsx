import React from "react";
import {
  AbsoluteFill,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { z } from "zod";
import { OdooSeriesLayout, SeriesCaptionCue } from "../OdooSeriesLayout";
import { ODOO_SERIES_ASSETS } from "../assetRegistry";
import { AnimatedCursor } from "../components/AnimatedCursor";
import { KineticHeadline } from "../components/KineticHeadline";
import { OdooMockupWindow } from "../components/OdooMockupWindow";
import { SeriesOutroScene } from "../components/SeriesOutroScene";
import { WhipOverlayTransition } from "../components/WhipOverlayTransition";
import {
  GLOBAL_TOKENS,
  MODULE_THEMES,
  SPRING_SMOOTH,
  SPRING_SNAPPY,
} from "../moduleThemes";

export const episode02MarginsSchema = z.object({
  brandHandle: z.string().describe("حساب الإنستغرام"),
  brandTitle: z.string().describe("الوصف المهني"),
  enableAudio: z.boolean().describe("تفعيل المؤثرات الصوتية والخلفية"),
  enableVoiceover: z.boolean().describe("تفعيل التعليق الصوتي"),
  voiceoverFile: z.string().describe("ملف التعليق الصوتي"),
});

export type Episode02MarginsProps = z.infer<typeof episode02MarginsSchema>;

const TRANSITION_FRAMES = 10;

export const TIMELINE = {
  fps: 30,
  totalFrames: 1115,
  transitionFrames: TRANSITION_FRAMES,
  scenes: {
    hook: { from: 0, duration: 165 },
    fixedMargin: { from: 165, duration: 415 },
    percentMargin: { from: 580, duration: 385 },
    outro: { from: 965, duration: 150 },
  },
  captions: [
    {
      start: 6,
      end: 158,
      text: "لسه تحسب هامش الربح بالآلة الحاسبة؟",
      highlight: "بالآلة الحاسبة؟",
    },
    {
      start: 175,
      end: 315,
      text: "في أودو 20 الموضوع انتهى.. داخل سطر عرض السعر مباشرة",
      highlight: "أودو 20",
    },
    {
      start: 318,
      end: 438,
      text: "اكتب كم تبغى تربح — مثلاً 50 دولار فوق التكلفة",
      highlight: "50 دولار",
    },
    {
      start: 442,
      end: 572,
      text: "والنظام يرفع لك سعر البيع تلقائياً!",
      highlight: "تلقائياً!",
    },
    {
      start: 590,
      end: 685,
      text: "ونفس الشيء لو تشتغل بالنسبة المئوية",
      highlight: "بالنسبة المئوية",
    },
    {
      start: 688,
      end: 785,
      text: "اكتب النسبة والسعر يتحدث بثانية!",
      highlight: "بثانية!",
    },
    {
      start: 788,
      end: 958,
      text: "بس انتبه من إدخال 100% بالضبط في النسخة الأولية",
      highlight: "100%",
    },
    {
      start: 975,
      end: 1105,
      text: "احفظ الفيديو وتابعني للحلقة الثالثة!",
      highlight: "للحلقة الثالثة!",
    },
  ] satisfies SeriesCaptionCue[],
} as const;

const salesTheme = MODULE_THEMES.sales;

/* -------------------------------------------------------------------------- */
/* Scene 1: Hook — Ditch the Calculator (0 - 150f)                            */
/* -------------------------------------------------------------------------- */
const HookScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const slamFrame = 68;
  const slashProgress = interpolate(
    frame,
    [slamFrame - 4, slamFrame + 4],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const slamProgress = spring({
    frame: Math.max(0, frame - slamFrame),
    fps,
    config: { damping: 13, stiffness: 260, mass: 0.72 },
  });

  const isSlammed = frame >= slamFrame;
  const shakeX =
    frame >= slamFrame && frame < slamFrame + 10
      ? Math.sin((frame - slamFrame) * 2.1) *
        interpolate(frame - slamFrame, [0, 10], [4, 0])
      : 0;
  const shakeY =
    frame >= slamFrame && frame < slamFrame + 10
      ? Math.cos((frame - slamFrame) * 2.4) *
        interpolate(frame - slamFrame, [0, 10], [4, 0])
      : 0;

  const floatY = Math.sin(frame * 0.08) * 4;

  return (
    <AbsoluteFill>
      <KineticHeadline
        text="لسه تحسب هامش الربح [بالآلة الحاسبة]؟"
        moduleKey="sales"
        fontSize={52}
        sceneDuration={175}
      />

      <div
        style={{
          position: "absolute",
          top: 430,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          transform: `translate(${shakeX}px, ${shakeY + floatY}px)`,
        }}
      >
        <OdooMockupWindow headerTag="Odoo 20 • Sales" width={880} enterDelay={5}>
          <div
            style={{
              position: "relative",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              padding: "36px 20px",
              minHeight: 460,
            }}
          >
            {/* Sleek Modern Calculator UI Mockup */}
            <div
              style={{
                opacity: isSlammed ? 0.32 : 1,
                transform: `scale(${isSlammed ? 0.94 : 1})`,
                filter: isSlammed ? "grayscale(0.6)" : "none",
              }}
            >
              <svg width="280" height="340" viewBox="0 0 220 270" fill="none">
                <rect
                  x="10"
                  y="10"
                  width="200"
                  height="250"
                  rx="28"
                  fill="#F8FAFC"
                  stroke="#CBD5E1"
                  strokeWidth="4"
                />
                <rect
                  x="28"
                  y="30"
                  width="164"
                  height="56"
                  rx="14"
                  fill="#0F172A"
                />
                <text
                  x="176"
                  y="66"
                  textAnchor="end"
                  fill="#38BDF8"
                  fontSize="24"
                  fontWeight="700"
                  fontFamily="monospace"
                >
                  55 + ???
                </text>
                {[0, 1, 2, 3].map((row) =>
                  [0, 1, 2, 3].map((col) => {
                    const isOp = col === 3;
                    const isEquals = row === 3 && col === 3;
                    return (
                      <rect
                        key={`${row}-${col}`}
                        x={28 + col * 43}
                        y={104 + row * 37}
                        width="35"
                        height="29"
                        rx="8"
                        fill={
                          isEquals
                            ? salesTheme.accent
                            : isOp
                              ? salesTheme.softBg
                              : "#E2E8F0"
                        }
                      />
                    );
                  })
                )}
              </svg>
            </div>

            {/* Diagonal Red Slash Sweep */}
            {frame >= slamFrame - 4 && (
              <svg
                width="360"
                height="360"
                viewBox="0 0 360 360"
                style={{
                  position: "absolute",
                  pointerEvents: "none",
                }}
              >
                <line
                  x1="40"
                  y1="320"
                  x2={interpolate(slashProgress, [0, 1], [40, 320])}
                  y2={interpolate(slashProgress, [0, 1], [320, 40])}
                  stroke={GLOBAL_TOKENS.danger}
                  strokeWidth="18"
                  strokeLinecap="round"
                />
              </svg>
            )}

            {/* Red Stamp Pill */}
            {isSlammed && (
              <div
                dir="rtl"
                style={{
                  position: "absolute",
                  padding: "22px 42px",
                  borderRadius: 999,
                  backgroundColor: GLOBAL_TOKENS.danger,
                  color: "#FFFFFF",
                  fontSize: 38,
                  fontWeight: 800,
                  boxShadow: "0 20px 48px rgba(239, 68, 68, 0.38)",
                  border: "4px solid #FFFFFF",
                  transform: `rotate(-4deg) scale(${interpolate(slamProgress, [0, 1], [1.65, 1])})`,
                  opacity: interpolate(slamProgress, [0, 0.3, 1], [0, 1, 1]),
                }}
              >
                ✕ انتهى زمن الحساب اليدوي
              </div>
            )}
          </div>
        </OdooMockupWindow>
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 2: Fixed Amount Margin — Live Reverse Pricing (165 - 580f)           */
/* -------------------------------------------------------------------------- */
const FixedMarginScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const clickFrame = 148;
  const isFocused = frame >= clickFrame;
  const clickDepress =
    frame >= clickFrame && frame < clickFrame + 8
      ? interpolate(frame, [clickFrame, clickFrame + 3, clickFrame + 8], [1, 0.94, 1])
      : 1;

  // Characters: '5' at frame 172, '0' at frame 182
  const typedText =
    frame >= 182 ? "50 $" : frame >= 172 ? "5 $" : "0 $";

  // Price live-count at frame 260: 55 -> 105
  const priceProgress = interpolate(frame, [260, 286], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const salePrice = Math.round(interpolate(priceProgress, [0, 1], [55, 105]));
  const isPriceUpdated = frame >= 260;

  const priceBump =
    frame >= 260
      ? spring({
          frame: frame - 260,
          fps,
          config: { damping: 12, stiffness: 240, mass: 0.7 },
        })
      : 0;
  const priceScale =
    frame >= 260 && frame < 290
      ? interpolate(priceBump, [0, 0.45, 1], [1, 1.07, 1])
      : 1;

  const badgePop = spring({
    frame: Math.max(0, frame - 295),
    fps,
    config: SPRING_SNAPPY,
  });

  const showCursorCaret =
    frame >= clickFrame && frame < 215 && Math.floor(frame / 8) % 2 === 0;

  // Staggered metric card entrances (+5f each)
  const card1Spring = spring({ frame: Math.max(0, frame - 12), fps, config: SPRING_SNAPPY });
  const card2Spring = spring({ frame: Math.max(0, frame - 17), fps, config: SPRING_SNAPPY });
  const card3Spring = spring({ frame: Math.max(0, frame - 22), fps, config: SPRING_SNAPPY });

  const floatY = Math.sin(frame * 0.06) * 3;

  return (
    <AbsoluteFill>
      <KineticHeadline
        text="اكتب [ربحك].. وأودو يسعّر عنك!"
        moduleKey="sales"
        fontSize={52}
        sceneDuration={425}
      />

      <div
        style={{
          position: "absolute",
          top: 405,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          transform: `translateY(${floatY}px)`,
        }}
      >
        <OdooMockupWindow
          headerTag="Odoo 20 • Quotation Line"
          headerRightTag="SO-2026-018"
          width={940}
          enterDelay={4}
        >
          <div dir="rtl" style={{ display: "flex", flexDirection: "column", gap: 28 }}>
            {/* Product Row */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "18px 24px",
                borderRadius: 20,
                backgroundColor: "#F8FAFC",
                border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
              }}
            >
              <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                <span
                  style={{
                    fontSize: 20,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                  }}
                >
                  المنتج / الخدمة
                </span>
                <span
                  style={{
                    fontSize: 30,
                    fontWeight: 800,
                    color: GLOBAL_TOKENS.textPrimary,
                  }}
                >
                  استشارة تنفيذ ERP
                </span>
              </div>
              <span
                style={{
                  padding: "8px 18px",
                  borderRadius: 999,
                  backgroundColor: salesTheme.softBg,
                  color: salesTheme.accent,
                  fontSize: 20,
                  fontWeight: 700,
                }}
              >
                $ مبلغ ثابت
              </span>
            </div>

            {/* 3 Tactile Metric Cards */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr 1fr",
                gap: 20,
              }}
            >
              {/* 1. Cost */}
              <div
                style={{
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: "#F8FAFC",
                  border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                  transform: `translateY(${interpolate(card1Spring, [0, 1], [24, 0])}px) scale(${interpolate(card1Spring, [0, 1], [0.92, 1])})`,
                  opacity: interpolate(card1Spring, [0, 0.35, 1], [0, 1, 1]),
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                  }}
                >
                  التكلفة (Cost)
                </span>
                <span
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color: GLOBAL_TOKENS.textPrimary,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  55 $
                </span>
              </div>

              {/* 2. Margin Interactive Input */}
              <div
                style={{
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: isFocused ? salesTheme.softBg : "#FFFFFF",
                  border: isFocused
                    ? `2.5px solid ${salesTheme.accent}`
                    : `2px dashed ${GLOBAL_TOKENS.cardBorder}`,
                  boxShadow: isFocused
                    ? "0 0 0 6px rgba(113, 75, 103, 0.14), 0 14px 28px rgba(113, 75, 103, 0.12)"
                    : "none",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                  transform: `translateY(${interpolate(card2Spring, [0, 1], [24, 0])}px) scale(${interpolate(card2Spring, [0, 1], [0.92, 1]) * clickDepress})`,
                  opacity: interpolate(card2Spring, [0, 0.35, 1], [0, 1, 1]),
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 700,
                    color: isFocused ? salesTheme.accent : GLOBAL_TOKENS.textMuted,
                  }}
                >
                  هامش الربح (Margin)
                </span>
                <div
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color: isFocused ? salesTheme.accent : GLOBAL_TOKENS.textMuted,
                    fontVariantNumeric: "tabular-nums",
                    display: "flex",
                    alignItems: "center",
                    gap: 4,
                  }}
                >
                  <span>{typedText}</span>
                  {showCursorCaret && (
                    <span
                      style={{
                        width: 4,
                        height: 44,
                        backgroundColor: salesTheme.accent,
                        borderRadius: 2,
                      }}
                    />
                  )}
                </div>
              </div>

              {/* 3. Unit Price */}
              <div
                style={{
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: isPriceUpdated ? "#E6F4F5" : "#F8FAFC",
                  border: isPriceUpdated
                    ? `2.5px solid ${GLOBAL_TOKENS.odooTeal}`
                    : `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
                  boxShadow: isPriceUpdated
                    ? "0 0 0 6px rgba(1, 126, 132, 0.14), 0 16px 34px rgba(1, 126, 132, 0.18)"
                    : "none",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                  transform: `translateY(${interpolate(card3Spring, [0, 1], [24, 0])}px) scale(${interpolate(card3Spring, [0, 1], [0.92, 1]) * priceScale})`,
                  opacity: interpolate(card3Spring, [0, 0.35, 1], [0, 1, 1]),
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 700,
                    color: isPriceUpdated
                      ? GLOBAL_TOKENS.odooTeal
                      : GLOBAL_TOKENS.textMuted,
                  }}
                >
                  سعر البيع (Unit Price)
                </span>
                <span
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color: isPriceUpdated
                      ? GLOBAL_TOKENS.odooTeal
                      : GLOBAL_TOKENS.textPrimary,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {salePrice} $
                </span>
              </div>
            </div>
          </div>
        </OdooMockupWindow>

        {/* Floating Pill */}
        {frame >= 295 && (
          <div
            dir="rtl"
            style={{
              marginTop: 28,
              padding: "16px 34px",
              borderRadius: 999,
              backgroundColor: "#E6F4F5",
              border: `2px solid ${GLOBAL_TOKENS.odooTeal}`,
              color: GLOBAL_TOKENS.odooTeal,
              fontSize: 28,
              fontWeight: 800,
              boxShadow: "0 14px 32px rgba(1, 126, 132, 0.20)",
              transform: `translateY(${interpolate(badgePop, [0, 1], [18, 0])}px) scale(${interpolate(badgePop, [0, 1], [0.9, 1])})`,
              opacity: interpolate(badgePop, [0, 0.4, 1], [0, 1, 1]),
            }}
          >
            ⚡ تحديث تلقائي لسعر البيع ✓
          </div>
        )}
      </div>

      {/* Animated Cursor */}
      <AnimatedCursor
        fromX={760}
        fromY={1080}
        toX={540}
        toY={720}
        moveStartFrame={120}
        clickFrame={clickFrame}
        enterFrame={112}
        exitFrame={210}
        moduleKey="sales"
      />
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 3: Percentage Mode + Developer Warning (580 - 965f)                  */
/* -------------------------------------------------------------------------- */
const PercentMarginScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const switchClickFrame = 45;
  const devNoteFrame = 210;

  const isPercentMode = frame >= switchClickFrame;
  const switchDepress =
    frame >= switchClickFrame && frame < switchClickFrame + 7
      ? interpolate(frame, [switchClickFrame, switchClickFrame + 3, switchClickFrame + 7], [1, 0.94, 1])
      : 1;

  // Characters: '9' at 110, '0' at 120, '%' at 130
  const typedPctText =
    frame >= 130 ? "90%" : frame >= 120 ? "90" : frame >= 110 ? "9" : "0%";

  // Unit Price live-count at 140: 55 -> 550
  const priceProgress = interpolate(frame, [140, 168], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const salePrice = Math.round(interpolate(priceProgress, [0, 1], [55, 550]));
  const isPriceUpdated = frame >= 140;

  // Circular progress ring 0 -> 90%
  const ringPct = interpolate(frame, [140, 168], [0, 90], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const ringRadius = 24;
  const ringCirc = 2 * Math.PI * ringRadius;
  const ringOffset = ringCirc * (1 - ringPct / 100);

  const devNoteEnter = spring({
    frame: Math.max(0, frame - devNoteFrame),
    fps,
    config: SPRING_SMOOTH,
  });
  const devShakeX =
    frame >= devNoteFrame && frame < devNoteFrame + 12
      ? Math.sin((frame - devNoteFrame) * 2.2) *
        interpolate(frame - devNoteFrame, [0, 12], [5, 0])
      : 0;

  return (
    <AbsoluteFill>
      <KineticHeadline
        text="بالمبلغ الثابت.. أو [بالنسبة المئوية]"
        moduleKey="sales"
        fontSize={52}
        sceneDuration={395}
      />

      <div
        style={{
          position: "absolute",
          top: 400,
          left: 0,
          right: 0,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
        }}
      >
        <OdooMockupWindow
          headerTag="Odoo 20 • Quotation Line"
          headerRightTag="SO-2026-018"
          width={940}
          enterDelay={0}
        >
          <div dir="rtl" style={{ display: "flex", flexDirection: "column", gap: 26 }}>
            {/* Top Segmented Pill Toggle */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "14px 22px",
                borderRadius: 20,
                backgroundColor: "#F8FAFC",
                border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
              }}
            >
              <span
                style={{
                  fontSize: 26,
                  fontWeight: 800,
                  color: GLOBAL_TOKENS.textPrimary,
                }}
              >
                استشارة تنفيذ ERP
              </span>

              <div
                style={{
                  display: "flex",
                  backgroundColor: "#E2E8F0",
                  borderRadius: 16,
                  padding: 5,
                  gap: 6,
                  transform: `scale(${switchDepress})`,
                }}
              >
                <div
                  style={{
                    padding: "10px 20px",
                    borderRadius: 12,
                    fontSize: 21,
                    fontWeight: 700,
                    backgroundColor: !isPercentMode ? "#FFFFFF" : "transparent",
                    color: !isPercentMode
                      ? GLOBAL_TOKENS.textPrimary
                      : GLOBAL_TOKENS.textMuted,
                    boxShadow: !isPercentMode
                      ? "0 4px 12px rgba(15, 23, 42, 0.08)"
                      : "none",
                  }}
                >
                  $ مبلغ ثابت
                </div>
                <div
                  style={{
                    padding: "10px 20px",
                    borderRadius: 12,
                    fontSize: 21,
                    fontWeight: 700,
                    backgroundColor: isPercentMode ? salesTheme.accent : "transparent",
                    color: isPercentMode ? "#FFFFFF" : GLOBAL_TOKENS.textMuted,
                    boxShadow: isPercentMode
                      ? `0 6px 16px ${salesTheme.glow}`
                      : "none",
                  }}
                >
                  % نسبة مئوية
                </div>
              </div>
            </div>

            {/* 3 Metric Cards */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr 1fr",
                gap: 20,
              }}
            >
              {/* Cost */}
              <div
                style={{
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: "#F8FAFC",
                  border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                  }}
                >
                  التكلفة (Cost)
                </span>
                <span
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color: GLOBAL_TOKENS.textPrimary,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  55 $
                </span>
              </div>

              {/* Margin % */}
              <div
                style={{
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: frame >= 110 ? salesTheme.softBg : "#FFFFFF",
                  border:
                    frame >= 110
                      ? `2.5px solid ${salesTheme.accent}`
                      : `2px dashed ${GLOBAL_TOKENS.cardBorder}`,
                  boxShadow:
                    frame >= 110
                      ? "0 0 0 6px rgba(113, 75, 103, 0.12)"
                      : "none",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 700,
                    color:
                      frame >= 110 ? salesTheme.accent : GLOBAL_TOKENS.textMuted,
                  }}
                >
                  الهامش (%)
                </span>
                <span
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color:
                      frame >= 110 ? salesTheme.accent : GLOBAL_TOKENS.textMuted,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {typedPctText}
                </span>
              </div>

              {/* Unit Price + Circular Progress Ring */}
              <div
                style={{
                  position: "relative",
                  padding: "26px 18px",
                  borderRadius: 24,
                  backgroundColor: isPriceUpdated ? "#E6F4F5" : "#F8FAFC",
                  border: isPriceUpdated
                    ? `2.5px solid ${GLOBAL_TOKENS.odooTeal}`
                    : `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
                  boxShadow: isPriceUpdated
                    ? "0 0 0 6px rgba(1, 126, 132, 0.14), 0 16px 34px rgba(1, 126, 132, 0.18)"
                    : "none",
                  display: "flex",
                  flexDirection: "column",
                  alignItems: "center",
                  gap: 12,
                }}
              >
                {isPriceUpdated && (
                  <div
                    style={{
                      position: "absolute",
                      top: -22,
                      left: -14,
                      width: 62,
                      height: 62,
                      borderRadius: "50%",
                      backgroundColor: "#FFFFFF",
                      boxShadow: "0 8px 20px rgba(1, 126, 132, 0.22)",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                    }}
                  >
                    <svg width="56" height="56" viewBox="0 0 60 60">
                      <circle
                        cx="30"
                        cy="30"
                        r={ringRadius}
                        fill="none"
                        stroke="#E2E8F0"
                        strokeWidth="5"
                      />
                      <circle
                        cx="30"
                        cy="30"
                        r={ringRadius}
                        fill="none"
                        stroke={GLOBAL_TOKENS.odooTeal}
                        strokeWidth="5"
                        strokeLinecap="round"
                        strokeDasharray={ringCirc}
                        strokeDashoffset={ringOffset}
                        transform="rotate(-90 30 30)"
                      />
                      <text
                        x="30"
                        y="35"
                        textAnchor="middle"
                        fontSize="13"
                        fontWeight="800"
                        fill={GLOBAL_TOKENS.odooTeal}
                      >
                        {Math.round(ringPct)}%
                      </text>
                    </svg>
                  </div>
                )}

                <span
                  style={{
                    fontSize: 21,
                    fontWeight: 700,
                    color: isPriceUpdated
                      ? GLOBAL_TOKENS.odooTeal
                      : GLOBAL_TOKENS.textMuted,
                  }}
                >
                  سعر البيع
                </span>
                <span
                  dir="ltr"
                  style={{
                    fontSize: 48,
                    fontWeight: 800,
                    color: isPriceUpdated
                      ? GLOBAL_TOKENS.odooTeal
                      : GLOBAL_TOKENS.textPrimary,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {salePrice} $
                </span>
              </div>
            </div>
          </div>
        </OdooMockupWindow>

        {/* Amber/Red Developer Tip Bar */}
        {frame >= devNoteFrame && (
          <div
            dir="rtl"
            style={{
              width: 940,
              marginTop: 26,
              padding: "20px 26px",
              borderRadius: 22,
              backgroundColor: "#FFFBEB",
              border: `2px solid ${GLOBAL_TOKENS.warning}`,
              color: GLOBAL_TOKENS.textPrimary,
              fontSize: 25,
              fontWeight: 700,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 10,
              boxShadow: "0 14px 32px rgba(217, 119, 6, 0.15)",
              transform: `translate(${devShakeX}px, ${interpolate(devNoteEnter, [0, 1], [24, 0])}px)`,
              opacity: interpolate(devNoteEnter, [0, 0.35, 1], [0, 1, 1]),
            }}
          >
            <span>⚠️ ملاحظة تقنية: تجنّب إدخال 100% بالضبط في النسخة الأولية</span>
          </div>
        )}
      </div>

      {/* Animated Cursor flipping segmented toggle */}
      <AnimatedCursor
        fromX={430}
        fromY={760}
        toX={215}
        toY={545}
        moveStartFrame={18}
        clickFrame={switchClickFrame}
        enterFrame={10}
        exitFrame={80}
        moduleKey="sales"
      />
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Main Composition: Odoo20-Sales-Ep02-Margins                                */
/* -------------------------------------------------------------------------- */
export const Episode02Margins: React.FC<Episode02MarginsProps> = ({
  brandHandle,
  brandTitle,
  enableAudio,
  enableVoiceover,
}) => {
  return (
    <OdooSeriesLayout
      moduleKey="sales"
      episodeNumber="02"
      totalEpisodes={8}
      captions={TIMELINE.captions}
    >
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={175}>
          <HookScene />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={425}>
          <FixedMarginScene />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={395}>
          <PercentMarginScene />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={150}>
          <SeriesOutroScene
            moduleKey="sales"
            episodeNumber="02"
            totalEpisodes={8}
            brandHandle={brandHandle}
            brandTitle={brandTitle}
            avatarSrc={ODOO_SERIES_ASSETS.images.avatar}
            teaserText="الحلقة 03: البيع بالوصف فقط بدون منتج!"
          />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {/* Real Layered Video Transition Overlays at Scene Cuts */}
      <Sequence from={159} durationInFrames={14}>
        <WhipOverlayTransition
          overlaySrc={ODOO_SERIES_ASSETS.overlays.whipTransition1}
          durationInFrames={14}
          direction="left"
        />
      </Sequence>
      <Sequence from={574} durationInFrames={14}>
        <WhipOverlayTransition
          overlaySrc={ODOO_SERIES_ASSETS.overlays.whipTransition2}
          durationInFrames={14}
          direction="right"
        />
      </Sequence>
      <Sequence from={959} durationInFrames={14}>
        <WhipOverlayTransition
          overlaySrc={ODOO_SERIES_ASSETS.overlays.whipTransition1}
          durationInFrames={14}
          direction="left"
        />
      </Sequence>

      {/* Layered Subtle UI Micro-SFX + Synced Voiceover */}
      {enableAudio && (
        <>
          {/* Subtle Ambient Bed */}
          <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.ambientBed)} volume={0.07} />

          {/* Synced 4-Scene Voiceover Recordings */}
          {enableVoiceover && (
            <>
              <Sequence from={6} durationInFrames={155}>
                <Audio src={staticFile(ODOO_SERIES_ASSETS.audio.ep02.scene1)} volume={1} />
              </Sequence>
              <Sequence from={175} durationInFrames={400}>
                <Audio src={staticFile(ODOO_SERIES_ASSETS.audio.ep02.scene2)} volume={1} />
              </Sequence>
              <Sequence from={590} durationInFrames={370}>
                <Audio src={staticFile(ODOO_SERIES_ASSETS.audio.ep02.scene3)} volume={1} />
              </Sequence>
              <Sequence from={975} durationInFrames={100}>
                <Audio src={staticFile(ODOO_SERIES_ASSETS.audio.ep02.scene4)} volume={1} />
              </Sequence>
            </>
          )}

          {/* Scene 1: Hook SFX (clean, dry, zero bells) */}
          <Sequence from={0} durationInFrames={30}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.whooshSoft)} volume={0.26} />
          </Sequence>
          <Sequence from={20} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPop)} volume={0.28} />
          </Sequence>
          <Sequence from={64} durationInFrames={20}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.whipLoud)} volume={0.35} />
          </Sequence>
          <Sequence from={68} durationInFrames={20}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.softThud)} volume={0.40} />
          </Sequence>

          {/* Transition 1 */}
          <Sequence from={161} durationInFrames={22}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.swooshFast)} volume={0.32} />
          </Sequence>
          <Sequence from={165} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.softThud)} volume={0.22} />
          </Sequence>

          {/* Scene 2: Fixed Margin SFX (165 - 580f) */}
          <Sequence from={171} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPop)} volume={0.26} />
          </Sequence>
          <Sequence from={177} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPopSoft)} volume={0.22} />
          </Sequence>
          <Sequence from={182} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPopSoft)} volume={0.22} />
          </Sequence>
          <Sequence from={187} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPopSoft)} volume={0.22} />
          </Sequence>
          {/* Cursor click on Margin (165 + 148 = 313) */}
          <Sequence from={313} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiTap)} volume={0.36} />
          </Sequence>
          {/* Typing '5' and '0' (165 + 172 = 337, 165 + 182 = 347) */}
          <Sequence from={337} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.keyType1)} volume={0.30} />
          </Sequence>
          <Sequence from={347} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.keyType2)} volume={0.30} />
          </Sequence>
          {/* Price count ticks + clean UI confirm bloop (165 + 260 = 425) */}
          <Sequence from={425} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={433} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={441} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={450} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiConfirm)} volume={0.35} />
          </Sequence>
          <Sequence from={460} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPop)} volume={0.30} />
          </Sequence>

          {/* Transition 2 */}
          <Sequence from={576} durationInFrames={22}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.swooshFast)} volume={0.32} />
          </Sequence>
          <Sequence from={580} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.softThud)} volume={0.22} />
          </Sequence>

          {/* Scene 3: Percentage Mode + Dev Note SFX (580 - 965f) */}
          <Sequence from={592} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPop)} volume={0.26} />
          </Sequence>
          {/* Segmented toggle click + switch (580 + 45 = 625) */}
          <Sequence from={625} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiTap)} volume={0.34} />
          </Sequence>
          <Sequence from={626} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.switchToggle)} volume={0.36} />
          </Sequence>
          {/* Typing '9', '0', '%' (580 + 110/120/130) */}
          <Sequence from={690} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.keyType1)} volume={0.30} />
          </Sequence>
          <Sequence from={700} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.keyType2)} volume={0.30} />
          </Sequence>
          <Sequence from={710} durationInFrames={12}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.keyType3)} volume={0.30} />
          </Sequence>
          {/* Price count ticks + clean UI confirm bloop (580 + 140 = 720) */}
          <Sequence from={720} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={728} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={736} durationInFrames={10}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tickCounter)} volume={0.24} />
          </Sequence>
          <Sequence from={746} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiConfirm)} volume={0.35} />
          </Sequence>
          {/* Developer Warning Bar (580 + 210 = 790) */}
          <Sequence from={790} durationInFrames={18}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.softThud)} volume={0.34} />
          </Sequence>

          {/* Transition 3 */}
          <Sequence from={961} durationInFrames={22}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.swooshFast)} volume={0.32} />
          </Sequence>

          {/* Scene 4: Outro Instagram Card Reveal + Handle Pop (965 + 12/30) */}
          <Sequence from={977} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiPop)} volume={0.28} />
          </Sequence>
          <Sequence from={995} durationInFrames={15}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.uiConfirm)} volume={0.32} />
          </Sequence>
        </>
      )}
    </OdooSeriesLayout>
  );
};
