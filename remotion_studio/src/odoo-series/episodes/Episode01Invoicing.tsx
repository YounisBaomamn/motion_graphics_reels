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
import { slide } from "@remotion/transitions/slide";
import { z } from "zod";
import { ODOO_SERIES_ASSETS } from "../assetRegistry";
import { OdooSeriesLayout, SeriesCaptionCue } from "../OdooSeriesLayout";
import { AmbientShapes } from "../components/AmbientShapes";
import { AnimatedCursor } from "../components/AnimatedCursor";
import { KineticHeadline } from "../components/KineticHeadline";
import { LivingCard } from "../components/LivingCard";
import { SeriesOutroScene } from "../components/SeriesOutroScene";
import {
  GLOBAL_TOKENS,
  MODULE_THEMES,
  SPRING_SMOOTH,
  SPRING_SNAPPY,
} from "../moduleThemes";

export const episode01InvoicingSchema = z.object({
  brandHandle: z.string().describe("حساب الإنستغرام"),
  brandTitle: z.string().describe("الوصف المهني"),
  enableAudio: z.boolean().describe("تفعيل التعليق الصوتي"),
  enableSfx: z.boolean().describe("تفعيل المؤثرات الصوتية"),
  enableMusic: z.boolean().describe("موسيقى خلفية خفيفة"),
  paymentPercentTarget: z
    .number()
    .min(10)
    .max(70)
    .describe("نسبة الدفعة الأولى (%)"),
  orderReference: z.string().describe("مرجع أمر البيع"),
});

export type Episode01InvoicingProps = z.infer<typeof episode01InvoicingSchema>;

const TRANSITION_FRAMES = 10;

export const TIMELINE = {
  fps: 30,
  totalFrames: 1820,
  transitionFrames: TRANSITION_FRAMES,
  scenes: {
    hook: { from: 0, duration: 300 },
    comparison: { from: 300, duration: 690 },
    commissions: { from: 990, duration: 560 },
    outro: { from: 1550, duration: 270 },
  },
  cues: {
    scene1CardEnter: 18,
    scene1KeywordPop: 32,
    scene1Click: 72,
    scene1Alert: 78,
    scene2BeforeEnter: 90,
    scene2AfterCardEnter: 285,
    scene2ReopenMoveStart: 510,
    scene2ReopenClick: 555,
    scene3Phase1Start: 50,
    scene3Phase1End: 180,
    scene3Phase2Start: 285,
    scene3Phase2End: 430,
    scene3BadgePop: 340,
    scene4FollowClick: 160,
  },
  captions: [
    {
      start: 6,
      end: 110,
      text: "كم مرة موظف فوتر أمر بيع بالغلط؟",
      highlight: "بالغلط؟",
    },
    {
      start: 115,
      end: 205,
      text: "أو اضطريت تقفل الأمر كامل عشان ما أحد يفوتره؟",
      highlight: "الأمر كامل",
    },
    {
      start: 210,
      end: 290,
      text: "طب ليش ما تقفل الفوترة بس من البداية؟",
      highlight: "الفوترة",
    },
    {
      start: 312,
      end: 405,
      text: "في أودو 20 صار معك فرق واضح",
      highlight: "أودو 20",
    },
    {
      start: 410,
      end: 585,
      text: "زمان Lock Orders كانت تجمّد الأمر كامل",
      highlight: "Lock Orders",
    },
    {
      start: 590,
      end: 795,
      text: "الآن Close Invoicing تخفي الفوترة مع مرونة التعديل",
      highlight: "Close Invoicing",
    },
    {
      start: 800,
      end: 975,
      text: "ومتى ما احتجت تفوتر.. تضغط Reopen Invoicing!",
      highlight: "Reopen Invoicing!",
    },
    {
      start: 1002,
      end: 1130,
      text: "وبنفس الذكاء في العمولات داخل أودو 20",
      highlight: "العمولات",
    },
    {
      start: 1135,
      end: 1285,
      text: "لا انتظار للتحصيل الكامل.. ولا عمولة قبل الدفع!",
      highlight: "قبل الدفع!",
    },
    {
      start: 1290,
      end: 1535,
      text: "كل دفعة تتحصّل من العميل تنحسب نسبتها للمندوب",
      highlight: "نسبتها للمندوب",
    },
    {
      start: 1562,
      end: 1680,
      text: "مرونة في الشغل.. وحماية في الحسابات",
      highlight: "حماية في الحسابات",
    },
    {
      start: 1685,
      end: 1805,
      text: "احفظ المقطع لوقت الترقية.. وتابع للحلقة الثانية!",
      highlight: "للحلقة الثانية!",
    },
  ] satisfies SeriesCaptionCue[],
} as const;

const salesTheme = MODULE_THEMES.sales;

/* -------------------------------------------------------------------------- */
/* Scene 1: Hook — Accidental Invoicing (0 - 300f)                            */
/* -------------------------------------------------------------------------- */
const HookScene: React.FC<{ orderReference: string }> = ({
  orderReference,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerRowEnter = spring({
    frame: Math.max(0, frame - (TIMELINE.cues.scene1CardEnter + 4)),
    fps,
    config: SPRING_SNAPPY,
  });
  const btnRowEnter = spring({
    frame: Math.max(0, frame - (TIMELINE.cues.scene1CardEnter + 10)),
    fps,
    config: SPRING_SNAPPY,
  });
  const itemRowEnter = spring({
    frame: Math.max(0, frame - (TIMELINE.cues.scene1CardEnter + 16)),
    fps,
    config: SPRING_SNAPPY,
  });

  const isError = frame >= TIMELINE.cues.scene1Alert;
  const errorFrames = Math.max(0, frame - TIMELINE.cues.scene1Alert);
  const shakeX = isError
    ? Math.sin(errorFrames * 1.45) * 15 * Math.exp(-errorFrames * 0.12)
    : 0;

  const alertPop = spring({
    frame: Math.max(0, frame - TIMELINE.cues.scene1Alert),
    fps,
    config: SPRING_SNAPPY,
  });

  const btnPress = interpolate(
    frame,
    [
      TIMELINE.cues.scene1Click - 3,
      TIMELINE.cues.scene1Click,
      TIMELINE.cues.scene1Click + 6,
    ],
    [1, 0.92, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: GLOBAL_TOKENS.fontFamily }}>
      <KineticHeadline
        text="كم مرة موظف فوتر أمر بيع [بالغلط]؟"
        moduleKey="sales"
        emphasisMode="figma"
        fontSize={52}
        top={175}
      />

      <div
        style={{
          position: "absolute",
          top: 410,
          left: 70,
          transform: `translateX(${shakeX}px)`,
        }}
      >
        <LivingCard
          width={940}
          headerTag="Odoo 20 • Sales"
          headerRightTag={orderReference}
          enterDelay={TIMELINE.cues.scene1CardEnter}
          style={{
            border: isError
              ? `2.5px solid ${GLOBAL_TOKENS.danger}`
              : `1px solid ${GLOBAL_TOKENS.cardBorder}`,
            boxShadow: isError
              ? "0 24px 60px rgba(239, 68, 68, 0.20)"
              : GLOBAL_TOKENS.cardShadow,
          }}
        >
          <div style={{ padding: "36px 40px" }}>
            {/* Order Header */}
            <div
              style={{
                height: 82,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                opacity: headerRowEnter,
                transform: `translateY(${interpolate(headerRowEnter, [0, 1], [12, 0])}px)`,
              }}
            >
              <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                <div
                  style={{
                    fontSize: 36,
                    fontWeight: 700,
                    color: GLOBAL_TOKENS.textPrimary,
                  }}
                >
                  أمر بيع مؤكد
                </div>
                <div
                  dir="ltr"
                  style={{
                    fontSize: 24,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                    textAlign: "right",
                  }}
                >
                  {orderReference}
                </div>
              </div>

              <div
                dir="ltr"
                style={{
                  padding: "10px 22px",
                  borderRadius: 9999,
                  backgroundColor: GLOBAL_TOKENS.successBg,
                  border: "1.5px solid #A7F3D0",
                  color: GLOBAL_TOKENS.success,
                  fontSize: 23,
                  fontWeight: 700,
                }}
              >
                Sales Order
              </div>
            </div>

            {/* Action Buttons */}
            <div
              style={{
                marginTop: 26,
                display: "flex",
                alignItems: "center",
                gap: 18,
                opacity: btnRowEnter,
                transform: `translateY(${interpolate(btnRowEnter, [0, 1], [14, 0])}px)`,
              }}
            >
              <div
                style={{
                  width: 260,
                  height: 76,
                  borderRadius: 18,
                  backgroundColor: salesTheme.accent,
                  color: "#FFFFFF",
                  fontSize: 27,
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: "0 10px 24px rgba(113, 75, 103, 0.28)",
                  transform: `scale(${btnPress})`,
                }}
              >
                إنشاء فاتورة
              </div>

              <div
                style={{
                  width: 230,
                  height: 76,
                  borderRadius: 18,
                  backgroundColor: GLOBAL_TOKENS.canvasBg,
                  border: `1px solid ${GLOBAL_TOKENS.cardBorder}`,
                  color: GLOBAL_TOKENS.textPrimary,
                  fontSize: 25,
                  fontWeight: 600,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                إرسال بالبريد
              </div>
            </div>

            {/* Line Item */}
            <div
              style={{
                marginTop: 28,
                backgroundColor: GLOBAL_TOKENS.canvasBg,
                borderRadius: 20,
                padding: "24px 28px",
                border: `1px solid ${GLOBAL_TOKENS.cardBorder}`,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                opacity: itemRowEnter,
                transform: `translateY(${interpolate(itemRowEnter, [0, 1], [14, 0])}px)`,
              }}
            >
              <div
                style={{
                  fontSize: 28,
                  fontWeight: 600,
                  color: GLOBAL_TOKENS.textPrimary,
                }}
              >
                باقة تنفيذ ERP السنوية
              </div>
              <div
                style={{
                  fontSize: 30,
                  fontWeight: 700,
                  color: salesTheme.accent,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                12,500 ر.س
              </div>
            </div>

            {/* Alert Banner */}
            {isError && (
              <div
                style={{
                  marginTop: 24,
                  padding: "20px 26px",
                  borderRadius: 18,
                  backgroundColor: GLOBAL_TOKENS.dangerBg,
                  border: "2px solid #FECACA",
                  color: GLOBAL_TOKENS.danger,
                  fontSize: 27,
                  fontWeight: 700,
                  textAlign: "center",
                  opacity: alertPop,
                  transform: `scale(${interpolate(alertPop, [0, 1], [0.9, 1])})`,
                }}
              >
                ⚠️ تنبيه: تم إصدار فاتورة مكررة بالخطأ!
              </div>
            )}
          </div>
        </LivingCard>
      </div>

      {/* Cursor lands on "إنشاء فاتورة" center (840, 686) */}
      <AnimatedCursor
        fromX={260}
        fromY={1040}
        toX={840}
        toY={686}
        moveStartFrame={34}
        clickFrame={TIMELINE.cues.scene1Click}
        exitFrame={140}
        moduleKey="sales"
        rippleColor={GLOBAL_TOKENS.danger}
      />
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 2: Comparison — Lock Orders vs Close Invoicing (300 - 990f)          */
/* -------------------------------------------------------------------------- */
const ComparisonScene: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beforeEnter = spring({
    frame: Math.max(0, frame - TIMELINE.cues.scene2BeforeEnter),
    fps,
    config: SPRING_SMOOTH,
  });

  const actionBarEnter = spring({
    frame: Math.max(0, frame - (TIMELINE.cues.scene2AfterCardEnter + 20)),
    fps,
    config: SPRING_SNAPPY,
  });

  const isReopened = frame >= TIMELINE.cues.scene2ReopenClick;
  const reopenPop = spring({
    frame: Math.max(0, frame - TIMELINE.cues.scene2ReopenClick),
    fps,
    config: SPRING_SNAPPY,
  });

  const blockedChips = [
    "❌ تعديل الكمية",
    "❌ تعديل السعر",
    "❌ إضافة بند جديد",
  ];
  const allowedChips = ["✅ تعديل الكمية", "✅ تعديل السعر", "✅ إضافة بنود"];

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: GLOBAL_TOKENS.fontFamily }}>
      <KineticHeadline
        text="اقفل [الفوترة].. بدون ما تجمّد الطلب!"
        moduleKey="sales"
        emphasisMode="sweep"
        fontSize={50}
        top={175}
      />

      <div
        style={{
          position: "absolute",
          top: 380,
          left: 70,
          width: 940,
          display: "flex",
          flexDirection: "column",
          gap: 28,
        }}
      >
        {/* Top Card: Before (Lock Orders) */}
        <div
          style={{
            width: 940,
            height: 260,
            borderRadius: 28,
            padding: "30px 36px",
            backgroundColor: GLOBAL_TOKENS.cardBg,
            border: "1px solid #FECACA",
            borderRight: `6px solid ${GLOBAL_TOKENS.danger}`,
            boxShadow: GLOBAL_TOKENS.cardShadow,
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            opacity: beforeEnter,
            transform: `translateY(${interpolate(beforeEnter, [0, 1], [50, 0]) + Math.sin(frame / 30) * 2.5}px) scale(${interpolate(beforeEnter, [0, 1], [0.95, 1])})`,
          }}
        >
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <div
              style={{
                fontSize: 32,
                fontWeight: 700,
                color: GLOBAL_TOKENS.textPrimary,
              }}
            >
              🔒 قبل: Lock Orders
            </div>
            <div
              style={{
                padding: "8px 20px",
                borderRadius: 9999,
                backgroundColor: GLOBAL_TOKENS.dangerBg,
                border: "1px solid #FECACA",
                color: GLOBAL_TOKENS.danger,
                fontSize: 22,
                fontWeight: 700,
              }}
            >
              تجميد كامل
            </div>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 14 }}>
            {blockedChips.map((chip, idx) => {
              const chipEnter = spring({
                frame: Math.max(0, frame - (140 + idx * 35)),
                fps,
                config: SPRING_SNAPPY,
              });
              return (
                <div
                  key={chip}
                  style={{
                    padding: "12px 20px",
                    borderRadius: 14,
                    backgroundColor: GLOBAL_TOKENS.dangerBg,
                    border: "1px solid #FECACA",
                    color: GLOBAL_TOKENS.danger,
                    fontSize: 24,
                    fontWeight: 600,
                    opacity: chipEnter,
                    transform: `translateY(${interpolate(
                      chipEnter,
                      [0, 1],
                      [14, 0]
                    )}px) scale(${interpolate(chipEnter, [0, 1], [0.92, 1])})`,
                  }}
                >
                  {chip}
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom Card: After (Close Invoicing) */}
        <LivingCard
          width={940}
          headerTag="Odoo 20 • Close Invoicing"
          enterDelay={TIMELINE.cues.scene2AfterCardEnter}
          style={{
            border: `2px solid ${salesTheme.secondary}`,
            boxShadow: "0 24px 60px rgba(1, 126, 132, 0.12)",
          }}
        >
          <div style={{ padding: "28px 36px 34px" }}>
            <div
              style={{
                height: 54,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
              }}
            >
              <div
                style={{
                  fontSize: 32,
                  fontWeight: 700,
                  color: GLOBAL_TOKENS.textPrimary,
                }}
              >
                ✨ الجديد: Close Invoicing
              </div>
              <div
                style={{
                  padding: "8px 20px",
                  borderRadius: 9999,
                  backgroundColor: isReopened
                    ? GLOBAL_TOKENS.successBg
                    : "#F1F5F9",
                  border: isReopened
                    ? "1.5px solid #A7F3D0"
                    : "1.5px solid #CBD5E1",
                  color: isReopened
                    ? GLOBAL_TOKENS.success
                    : GLOBAL_TOKENS.textMuted,
                  fontSize: 22,
                  fontWeight: 700,
                }}
              >
                {isReopened ? "الفوترة مفتوحة" : "الفوترة مغلقة"}
              </div>
            </div>

            <div
              style={{
                marginTop: 20,
                height: 72,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 16,
                opacity: actionBarEnter,
                transform: `translateY(${interpolate(
                  actionBarEnter,
                  [0, 1],
                  [14, 0]
                )}px)`,
              }}
            >
              {isReopened ? (
                <div
                  style={{
                    flex: 1,
                    height: 66,
                    borderRadius: 16,
                    backgroundColor: salesTheme.accent,
                    color: "#FFFFFF",
                    fontSize: 26,
                    fontWeight: 700,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    boxShadow: "0 10px 24px rgba(113, 75, 103, 0.28)",
                    transform: `perspective(900px) rotateX(${interpolate(
                      reopenPop,
                      [0, 1],
                      [-75, 0]
                    )}deg) scale(${interpolate(reopenPop, [0, 1], [0.88, 1])})`,
                    opacity: reopenPop,
                  }}
                >
                  إنشاء فاتورة ✓
                </div>
              ) : (
                <div
                  style={{
                    flex: 1,
                    height: 66,
                    borderRadius: 16,
                    border: "2px dashed #CBD5E1",
                    backgroundColor: GLOBAL_TOKENS.canvasBg,
                    color: GLOBAL_TOKENS.textMuted,
                    fontSize: 23,
                    fontWeight: 600,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                  }}
                >
                  زر الفوترة مخفي بأمان
                </div>
              )}

              <div
                dir="ltr"
                style={{
                  width: 270,
                  height: 66,
                  borderRadius: 16,
                  backgroundColor: salesTheme.secondary,
                  color: "#FFFFFF",
                  fontSize: 23,
                  fontWeight: 700,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  boxShadow: "0 10px 24px rgba(1, 126, 132, 0.25)",
                }}
              >
                Reopen Invoicing
              </div>
            </div>

            <div
              style={{
                marginTop: 24,
                display: "flex",
                flexWrap: "wrap",
                gap: 14,
              }}
            >
              {allowedChips.map((chip, idx) => {
                const chipEnter = spring({
                  frame: Math.max(
                    0,
                    frame - (TIMELINE.cues.scene2AfterCardEnter + 48 + idx * 18)
                  ),
                  fps,
                  config: SPRING_SNAPPY,
                });
                return (
                  <div
                    key={chip}
                    style={{
                      padding: "12px 18px",
                      borderRadius: 14,
                      backgroundColor: GLOBAL_TOKENS.successBg,
                      border: "1px solid #A7F3D0",
                      color: GLOBAL_TOKENS.success,
                      fontSize: 23,
                      fontWeight: 700,
                      opacity: chipEnter,
                      transform: `translateY(${interpolate(
                        chipEnter,
                        [0, 1],
                        [14, 0]
                      )}px) scale(${interpolate(chipEnter, [0, 1], [0.92, 1])})`,
                    }}
                  >
                    {chip}
                  </div>
                );
              })}
            </div>
          </div>
        </LivingCard>
      </div>

      {/* Cursor lands on "Reopen Invoicing" center (241, 918) */}
      <AnimatedCursor
        fromX={760}
        fromY={1220}
        toX={241}
        toY={918}
        moveStartFrame={TIMELINE.cues.scene2ReopenMoveStart}
        clickFrame={TIMELINE.cues.scene2ReopenClick}
        exitFrame={645}
        moduleKey="sales"
        rippleColor={salesTheme.secondary}
      />
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 3: Amount Paid Commissions (990 - 1550f)                             */
/* -------------------------------------------------------------------------- */
const CommissionsScene: React.FC<{ paymentPercentTarget: number }> = ({
  paymentPercentTarget,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const {
    scene3Phase1Start,
    scene3Phase1End,
    scene3Phase2Start,
    scene3Phase2End,
    scene3BadgePop,
  } = TIMELINE.cues;

  let paidPercent = 0;
  if (frame >= scene3Phase1Start && frame < scene3Phase2Start) {
    paidPercent = interpolate(
      frame,
      [scene3Phase1Start, scene3Phase1End],
      [0, paymentPercentTarget],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
    );
  } else if (frame >= scene3Phase2Start) {
    paidPercent = interpolate(
      frame,
      [scene3Phase2Start, scene3Phase2End],
      [paymentPercentTarget, 75],
      { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
    );
  }

  const totalInvoice = 10000;
  const paidAmount = Math.round((paidPercent / 100) * totalInvoice);
  const commissionAmount = Math.round(paidAmount * 0.1);
  const displayPercent = Math.round(paidPercent);

  const badgePop = spring({
    frame: Math.max(0, frame - scene3BadgePop),
    fps,
    config: SPRING_SMOOTH,
  });

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: GLOBAL_TOKENS.fontFamily }}>
      <KineticHeadline
        text="العمولة على قدّ [المحصّل] فعلياً"
        moduleKey="sales"
        emphasisMode="figma"
        fontSize={52}
        top={175}
      />

      <div
        style={{
          position: "absolute",
          top: 400,
          left: 70,
          width: 940,
          display: "flex",
          flexDirection: "column",
          gap: 28,
        }}
      >
        <LivingCard
          width={940}
          headerTag="Odoo 20 • Commissions"
          enterDelay={14}
        >
          <div
            style={{
              padding: "36px 40px",
              display: "flex",
              flexDirection: "column",
              gap: 36,
            }}
          >
            {/* Track 1: Paid Amount */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <div
                  style={{
                    fontSize: 30,
                    fontWeight: 700,
                    color: GLOBAL_TOKENS.textPrimary,
                  }}
                >
                  💳 المبلغ المحصّل من العميل
                </div>
                <div
                  style={{
                    fontSize: 36,
                    fontWeight: 800,
                    color: salesTheme.accent,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {displayPercent}%
                </div>
              </div>

              <div
                style={{
                  height: 26,
                  width: "100%",
                  borderRadius: 9999,
                  backgroundColor: "#F1F5F9",
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    height: "100%",
                    width: `${paidPercent}%`,
                    borderRadius: 9999,
                    background: `linear-gradient(90deg, ${salesTheme.accent} 0%, #9A6B8D 100%)`,
                  }}
                />
              </div>

              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  fontSize: 26,
                  fontWeight: 600,
                  color: GLOBAL_TOKENS.textMuted,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                <span
                  style={{
                    color: GLOBAL_TOKENS.textPrimary,
                    fontWeight: 700,
                  }}
                >
                  {paidAmount.toLocaleString("en-US")} ر.س
                </span>
                <span>من أصل 10,000 ر.س</span>
              </div>
            </div>

            <div
              style={{
                height: 1,
                width: "100%",
                backgroundColor: GLOBAL_TOKENS.cardBorder,
              }}
            />

            {/* Track 2: Commission */}
            <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                }}
              >
                <div
                  style={{
                    fontSize: 30,
                    fontWeight: 700,
                    color: GLOBAL_TOKENS.textPrimary,
                  }}
                >
                  💰 عمولة المندوب المستحقة الآن
                </div>
                <div
                  style={{
                    padding: "6px 18px",
                    borderRadius: 9999,
                    backgroundColor: salesTheme.secondarySoftBg,
                    color: salesTheme.secondary,
                    fontSize: 22,
                    fontWeight: 700,
                  }}
                >
                  10% نسبة العمولة
                </div>
              </div>

              <div
                style={{
                  height: 26,
                  width: "100%",
                  borderRadius: 9999,
                  backgroundColor: "#F1F5F9",
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    height: "100%",
                    width: `${paidPercent}%`,
                    borderRadius: 9999,
                    background: `linear-gradient(90deg, ${salesTheme.secondary} 0%, ${GLOBAL_TOKENS.success} 100%)`,
                  }}
                />
              </div>

              <div
                style={{
                  display: "flex",
                  alignItems: "baseline",
                  justifyContent: "space-between",
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                <div
                  style={{
                    fontSize: 46,
                    fontWeight: 800,
                    color: GLOBAL_TOKENS.success,
                  }}
                >
                  {commissionAmount.toLocaleString("en-US")} ر.س
                </div>
                <div
                  style={{
                    fontSize: 24,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                  }}
                >
                  الحد الأقصى: 1,000 ر.س
                </div>
              </div>
            </div>
          </div>
        </LivingCard>

        {/* Partial Settlement Callout Card */}
        {frame >= scene3BadgePop && (
          <div
            style={{
              width: 940,
              padding: "22px 30px",
              borderRadius: 24,
              backgroundColor: GLOBAL_TOKENS.cardBg,
              border: "1.5px solid #A7F3D0",
              boxShadow: "0 18px 44px rgba(16, 185, 129, 0.12)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 18,
              opacity: badgePop,
              transform: `translateY(${interpolate(
                badgePop,
                [0, 1],
                [18, 0]
              )}px) scale(${interpolate(badgePop, [0, 1], [0.94, 1])})`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div
                style={{
                  width: 54,
                  height: 54,
                  borderRadius: 16,
                  backgroundColor: GLOBAL_TOKENS.successBg,
                  border: "1.5px solid #A7F3D0",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 26,
                  flexShrink: 0,
                }}
              >
                ⚡
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                <div
                  style={{
                    fontSize: 27,
                    fontWeight: 700,
                    color: GLOBAL_TOKENS.textPrimary,
                  }}
                >
                  تسوية جزئية تلقائية مع كل دفعة
                </div>
                <div
                  style={{
                    fontSize: 21,
                    fontWeight: 600,
                    color: GLOBAL_TOKENS.textMuted,
                  }}
                >
                  تُحتسب العمولة تلقائياً بنسبة التحصيل الفعلية
                </div>
              </div>
            </div>

            <div
              style={{
                padding: "8px 18px",
                borderRadius: 9999,
                backgroundColor: GLOBAL_TOKENS.successBg,
                border: "1.5px solid #A7F3D0",
                color: GLOBAL_TOKENS.success,
                fontSize: 21,
                fontWeight: 700,
                flexShrink: 0,
              }}
            >
              ● تلقائي
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Main Composition: Episode 01                                               */
/* -------------------------------------------------------------------------- */
export const Episode01Invoicing: React.FC<Episode01InvoicingProps> = ({
  brandHandle,
  brandTitle,
  enableAudio,
  enableSfx = true,
  enableMusic = true,
  paymentPercentTarget,
  orderReference,
}) => {
  const { scenes, transitionFrames } = TIMELINE;

  return (
    <OdooSeriesLayout
      moduleKey="sales"
      episodeNumber="01"
      totalEpisodes={8}
      captions={TIMELINE.captions}
    >
      <AmbientShapes moduleKey="sales" />

      <TransitionSeries>
        <TransitionSeries.Sequence
          durationInFrames={scenes.hook.duration + transitionFrames}
        >
          <HookScene orderReference={orderReference} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence
          durationInFrames={scenes.comparison.duration + transitionFrames}
        >
          <ComparisonScene />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence
          durationInFrames={scenes.commissions.duration + transitionFrames}
        >
          <CommissionsScene paymentPercentTarget={paymentPercentTarget} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-bottom" })}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence durationInFrames={scenes.outro.duration}>
          <SeriesOutroScene
            moduleKey="sales"
            episodeNumber="01"
            totalEpisodes={8}
            brandHandle={brandHandle}
            brandTitle={brandTitle}
            avatarSrc={ODOO_SERIES_ASSETS.images.avatar}
            teaserText="الحلقة 02: اكتب ربحك وأودو يسعّر عنك!"
            followClickFrame={TIMELINE.cues.scene4FollowClick}
          />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {enableAudio && (
        <>
          <Sequence from={scenes.hook.from + 6} durationInFrames={280}>
            <Audio
              src={staticFile(ODOO_SERIES_ASSETS.audio.ep01.scene1)}
              volume={1}
            />
          </Sequence>
          <Sequence from={scenes.comparison.from + 12} durationInFrames={665}>
            <Audio
              src={staticFile(ODOO_SERIES_ASSETS.audio.ep01.scene2)}
              volume={1}
            />
          </Sequence>
          <Sequence from={scenes.commissions.from + 12} durationInFrames={542}>
            <Audio
              src={staticFile(ODOO_SERIES_ASSETS.audio.ep01.scene3)}
              volume={1}
            />
          </Sequence>
          <Sequence from={scenes.outro.from + 12} durationInFrames={245}>
            <Audio
              src={staticFile(ODOO_SERIES_ASSETS.audio.ep01.scene4)}
              volume={1}
            />
          </Sequence>
        </>
      )}

      {enableMusic && (
        <Audio
          src={staticFile(ODOO_SERIES_ASSETS.sfx.ambient)}
          loop
          volume={(f) =>
            interpolate(
              f,
              [0, 15, TIMELINE.totalFrames - 30, TIMELINE.totalFrames],
              [0, 0.14, 0.14, 0],
              { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
            )
          }
        />
      )}

      {enableSfx && (
        <>
          {/* Unified element appear SFX */}
          {[
            { frame: TIMELINE.cues.scene1CardEnter, volume: 0.45 },
            { frame: TIMELINE.cues.scene1KeywordPop, volume: 0.35 },
            { frame: scenes.comparison.from + TIMELINE.cues.scene2BeforeEnter, volume: 0.45 },
            { frame: scenes.comparison.from + 140, volume: 0.32 },
            { frame: scenes.comparison.from + 175, volume: 0.32 },
            { frame: scenes.comparison.from + 210, volume: 0.32 },
            { frame: scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter, volume: 0.48 },
            { frame: scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 48, volume: 0.32 },
            { frame: scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 66, volume: 0.32 },
            { frame: scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 84, volume: 0.32 },
            { frame: scenes.commissions.from + 14, volume: 0.45 },
            { frame: scenes.outro.from + 4, volume: 0.45 },
          ].map(({ frame, volume }) => (
            <Sequence key={frame} from={frame} durationInFrames={25}>
              <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.pop)} volume={volume} />
            </Sequence>
          ))}

          {/* Scene 1: Click then error */}
          <Sequence from={TIMELINE.cues.scene1Click} durationInFrames={25}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.click)} volume={0.9} />
          </Sequence>
          <Sequence from={TIMELINE.cues.scene1Alert} durationInFrames={45}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.error)} volume={0.75} />
          </Sequence>

          {/* Scene 2: Whoosh, Reopen click + chime */}
          <Sequence from={scenes.comparison.from - 6} durationInFrames={35}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.whoosh)} volume={0.5} />
          </Sequence>
          <Sequence
            from={scenes.comparison.from + TIMELINE.cues.scene2ReopenClick}
            durationInFrames={25}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.click)} volume={0.9} />
          </Sequence>
          <Sequence
            from={scenes.comparison.from + TIMELINE.cues.scene2ReopenClick + 5}
            durationInFrames={40}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.chime)} volume={0.6} />
          </Sequence>

          {/* Scene 3: Swoosh, Counter ticks, Coin settles, Chime */}
          <Sequence from={scenes.commissions.from - 6} durationInFrames={35}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.swoosh)} volume={0.45} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase1Start}
            durationInFrames={
              TIMELINE.cues.scene3Phase1End - TIMELINE.cues.scene3Phase1Start
            }
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tick)} loop volume={0.28} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase1End}
            durationInFrames={25}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.coin)} volume={0.35} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase2Start}
            durationInFrames={
              TIMELINE.cues.scene3Phase2End - TIMELINE.cues.scene3Phase2Start
            }
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.tick)} loop volume={0.28} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase2End}
            durationInFrames={25}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.coin)} volume={0.38} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3BadgePop}
            durationInFrames={40}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.chime)} volume={0.55} />
          </Sequence>

          {/* Scene 4: Whoosh, Follow click + chime */}
          <Sequence from={scenes.outro.from - 6} durationInFrames={35}>
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.whoosh)} volume={0.45} />
          </Sequence>
          <Sequence
            from={scenes.outro.from + TIMELINE.cues.scene4FollowClick}
            durationInFrames={25}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.click)} volume={0.9} />
          </Sequence>
          <Sequence
            from={scenes.outro.from + TIMELINE.cues.scene4FollowClick + 4}
            durationInFrames={40}
          >
            <Audio src={staticFile(ODOO_SERIES_ASSETS.sfx.chime)} volume={0.65} />
          </Sequence>
        </>
      )}
    </OdooSeriesLayout>
  );
};
