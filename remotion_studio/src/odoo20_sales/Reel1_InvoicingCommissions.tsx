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
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { z } from "zod";
import { AnimatedCursor } from "./AnimatedCursor";
import { CaptionBar, CaptionCue } from "./CaptionBar";
import {
  FONT_FAMILY,
  ODOO_PALETTE,
  SPRING_SMOOTH,
  SPRING_SNAPPY,
  SceneBackground,
  SceneTheme,
} from "./theme";

export const reel1InvoicingSchema = z.object({
  enableAudio: z.boolean().describe("تفعيل التعليق الصوتي"),
  enableSfx: z.boolean().describe("تفعيل المؤثرات الصوتية"),
  enableMusic: z.boolean().describe("موسيقى خلفية خفيفة"),
  paymentPercentTarget: z
    .number()
    .min(10)
    .max(70)
    .describe("نسبة الدفعة الأولى (%)"),
  orderReference: z.string().describe("مرجع أمر البيع"),
  instagramHandle: z.string().describe("حساب الإنستغرام"),
});

export type Reel1InvoicingProps = z.infer<typeof reel1InvoicingSchema>;

const TRANSITION_FRAMES = 12;

export const TIMELINE = {
  fps: 30,
  totalFrames: 1820,
  transitionFrames: TRANSITION_FRAMES,
  scenes: {
    hook: { from: 0, duration: 300, theme: "light" as SceneTheme },
    comparison: { from: 300, duration: 690, theme: "light" as SceneTheme },
    commissions: { from: 990, duration: 560, theme: "light" as SceneTheme },
    outro: { from: 1550, duration: 270, theme: "light" as SceneTheme },
  },
  cues: {
    scene1Click: 72,
    scene1Alert: 78,
    scene2AfterCardEnter: 285,
    scene2ReopenMoveStart: 510,
    scene2ReopenClick: 555,
    scene3Phase1Start: 50,
    scene3Phase1End: 180,
    scene3Phase2Start: 285,
    scene3Phase2End: 430,
    scene3BadgePop: 340,
    scene4SaveMoveStart: 120,
    scene4SaveClick: 160,
  },
  captions: [
    { startFrame: 6, endFrame: 110, text: "كم مرة موظف فوتر أمر بيع بالغلط؟" },
    {
      startFrame: 115,
      endFrame: 205,
      text: "أو اضطريت تقفل الأمر كامل عشان ما أحد يفوتره؟",
    },
    { startFrame: 210, endFrame: 290, text: "طب ليش ما تقفل الفوترة بس؟" },
    { startFrame: 312, endFrame: 405, text: "في أودو 20 صار معك فرق واضح" },
    {
      startFrame: 410,
      endFrame: 585,
      text: "زمان Lock Orders كانت تجمّد الأمر كامل",
    },
    {
      startFrame: 590,
      endFrame: 795,
      text: "ذلحين Close Invoicing تخفي الفوترة مع مرونة التعديل",
    },
    {
      startFrame: 800,
      endFrame: 975,
      text: "ومتى ما احتجت تفوتر.. تضغط Reopen Invoicing!",
    },
    {
      startFrame: 1002,
      endFrame: 1130,
      text: "وبنفس الذكاء في العمولات داخل أودو 20",
    },
    {
      startFrame: 1135,
      endFrame: 1285,
      text: "لا انتظار للتحصيل الكامل.. ولا عمولة قبل الدفع!",
    },
    {
      startFrame: 1290,
      endFrame: 1535,
      text: "كل دفعة تتحصّل تنحسب نسبتها للمندوب تلقائياً!",
    },
    {
      startFrame: 1562,
      endFrame: 1680,
      text: "مرونة في الشغل.. وحماية في الحسابات",
    },
    {
      startFrame: 1685,
      endFrame: 1805,
      text: "احفظ المقطع عندك.. وتابع حسابي للجزء الثاني!",
    },
  ] satisfies readonly CaptionCue[],
} as const;

const Scene1Hook: React.FC<{ orderReference: string }> = ({
  orderReference,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const badgeEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const cardEnter = spring({
    frame: frame - 6,
    fps,
    config: SPRING_SNAPPY,
  });

  const isError = frame >= TIMELINE.cues.scene1Alert;
  const errorFrames = Math.max(0, frame - TIMELINE.cues.scene1Alert);
  const shakeX = isError
    ? Math.sin(errorFrames * 1.45) * 15 * Math.exp(-errorFrames * 0.12)
    : 0;

  const alertPop = spring({
    frame: frame - TIMELINE.cues.scene1Alert,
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
    [1, 0.93, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: FONT_FAMILY }}>
      <SceneBackground variant="light" />

      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingTop: 190,
          gap: 44,
        }}
      >
        {/* Top Pill Badge */}
        <div
          style={{
            height: 62,
            padding: "0 32px",
            borderRadius: 9999,
            backgroundColor: ODOO_PALETTE.white,
            border: `2px solid ${ODOO_PALETTE.purple}33`,
            boxShadow: "0 10px 28px rgba(113, 75, 103, 0.12)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 28,
            fontWeight: 700,
            color: ODOO_PALETTE.purple,
            opacity: badgeEnter,
            transform: `translateY(${interpolate(badgeEnter, [0, 1], [-18, 0])}px)`,
          }}
        >
          تحديثات أودو 20 | المبيعات 01
        </div>

        {/* Sales Order Mockup Card */}
        <div
          style={{
            width: 920,
            borderRadius: 32,
            padding: 44,
            backgroundColor: ODOO_PALETTE.white,
            border: isError
              ? `3px solid ${ODOO_PALETTE.danger}`
              : `2px solid ${ODOO_PALETTE.borderLight}`,
            boxShadow: isError
              ? "0 24px 60px rgba(239, 68, 68, 0.22)"
              : "0 24px 60px rgba(17, 24, 39, 0.10)",
            opacity: cardEnter,
            transform: `perspective(1200px) rotateX(${interpolate(
              cardEnter,
              [0, 1],
              [14, 0]
            )}deg) rotateY(${interpolate(
              cardEnter,
              [0, 1],
              [-8, 0]
            )}deg) translateX(${shakeX}px) translateY(${interpolate(
              cardEnter,
              [0, 1],
              [36, 0]
            )}px) scale(${interpolate(cardEnter, [0, 1], [0.95, 1])})`,
          }}
        >
          {/* Card Header */}
          <div
            style={{
              height: 88,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              <div
                style={{
                  fontSize: 38,
                  fontWeight: 700,
                  color: ODOO_PALETTE.textDark,
                }}
              >
                أمر بيع مؤكد
              </div>
              <div
                dir="ltr"
                style={{
                  fontSize: 26,
                  fontWeight: 600,
                  color: ODOO_PALETTE.textMuted,
                  textAlign: "right",
                }}
              >
                {orderReference}
              </div>
            </div>

            <div
              dir="ltr"
              style={{
                padding: "12px 24px",
                borderRadius: 9999,
                backgroundColor: ODOO_PALETTE.successBg,
                border: `1.5px solid ${ODOO_PALETTE.successBorder}`,
                color: ODOO_PALETTE.success,
                fontSize: 24,
                fontWeight: 700,
              }}
            >
              Sales Order
            </div>
          </div>

          {/* Action Buttons */}
          <div
            style={{
              marginTop: 28,
              display: "flex",
              alignItems: "center",
              gap: 20,
            }}
          >
            <div
              style={{
                width: 260,
                height: 76,
                borderRadius: 18,
                backgroundColor: ODOO_PALETTE.purple,
                color: ODOO_PALETTE.white,
                fontSize: 28,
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
                width: 240,
                height: 76,
                borderRadius: 18,
                backgroundColor: ODOO_PALETTE.lightBg,
                border: `2px solid ${ODOO_PALETTE.borderLight}`,
                color: ODOO_PALETTE.textDark,
                fontSize: 26,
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
              marginTop: 32,
              backgroundColor: ODOO_PALETTE.lightBg,
              borderRadius: 20,
              padding: "26px 30px",
              border: `1.5px solid ${ODOO_PALETTE.borderLight}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <div
              style={{
                fontSize: 30,
                fontWeight: 600,
                color: ODOO_PALETTE.textDark,
              }}
            >
              باقة تنفيذ ERP السنوية
            </div>
            <div
              style={{
                fontSize: 32,
                fontWeight: 700,
                color: ODOO_PALETTE.purple,
              }}
            >
              12,500 ر.س
            </div>
          </div>

          {/* Error Alert Banner */}
          {isError && (
            <div
              style={{
                marginTop: 28,
                padding: "22px 28px",
                borderRadius: 20,
                backgroundColor: ODOO_PALETTE.dangerBg,
                border: `2px solid ${ODOO_PALETTE.dangerBorder}`,
                color: ODOO_PALETTE.danger,
                fontSize: 28,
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
      </div>

      {/* Cursor lands directly on "إنشاء فاتورة" center (826, 494) */}
      <AnimatedCursor
        fromX={260}
        fromY={900}
        toX={826}
        toY={494}
        moveStartFrame={28}
        clickFrame={TIMELINE.cues.scene1Click}
        exitFrame={140}
        rippleColor={ODOO_PALETTE.danger}
      />
    </AbsoluteFill>
  );
};

const Scene2Comparison: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const beforeEnter = spring({
    frame: frame - 90,
    fps,
    config: SPRING_SNAPPY,
  });
  const afterEnter = spring({
    frame: frame - TIMELINE.cues.scene2AfterCardEnter,
    fps,
    config: SPRING_SNAPPY,
  });
  const actionBarEnter = spring({
    frame: frame - (TIMELINE.cues.scene2AfterCardEnter + 22),
    fps,
    config: SPRING_SNAPPY,
  });

  const isReopened = frame >= TIMELINE.cues.scene2ReopenClick;
  const reopenPop = spring({
    frame: frame - TIMELINE.cues.scene2ReopenClick,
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
    <AbsoluteFill dir="rtl" style={{ fontFamily: FONT_FAMILY }}>
      <SceneBackground variant="light" />

      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingTop: 140,
          gap: 32,
        }}
      >
        {/* Header */}
        <div
          style={{
            height: 150,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            gap: 12,
            opacity: headerEnter,
            transform: `translateY(${interpolate(headerEnter, [0, 1], [-20, 0])}px)`,
          }}
        >
          <div
            style={{
              fontSize: 30,
              fontWeight: 700,
              color: ODOO_PALETTE.purple,
            }}
          >
            الفرق الجوهري في أودو 20
          </div>
          <div
            style={{
              fontSize: 48,
              fontWeight: 700,
              color: ODOO_PALETTE.textDark,
              textAlign: "center",
            }}
          >
            Lock Orders أم Close Invoicing؟
          </div>
        </div>

        {/* Top Card: Before (Lock Orders) */}
        <div
          style={{
            width: 920,
            height: 290,
            borderRadius: 28,
            padding: 36,
            backgroundColor: ODOO_PALETTE.white,
            border: `2.5px solid ${ODOO_PALETTE.dangerBorder}`,
            boxShadow: "0 20px 50px rgba(239, 68, 68, 0.10)",
            display: "flex",
            flexDirection: "column",
            justifyContent: "space-between",
            opacity: beforeEnter,
            transform: `perspective(1200px) rotateX(${interpolate(
              beforeEnter,
              [0, 1],
              [12, 0]
            )}deg) translateY(${interpolate(beforeEnter, [0, 1], [32, 0])}px)`,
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
                fontSize: 34,
                fontWeight: 700,
                color: ODOO_PALETTE.textDark,
              }}
            >
              🔒 قبل: Lock Orders
            </div>
            <div
              style={{
                padding: "10px 22px",
                borderRadius: 9999,
                backgroundColor: ODOO_PALETTE.dangerBg,
                border: `1.5px solid ${ODOO_PALETTE.dangerBorder}`,
                color: ODOO_PALETTE.danger,
                fontSize: 24,
                fontWeight: 700,
              }}
            >
              تجميد كامل
            </div>
          </div>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 16 }}>
            {blockedChips.map((chip, idx) => {
              const chipEnter = spring({
                frame: frame - (140 + idx * 35),
                fps,
                config: SPRING_SNAPPY,
              });
              return (
                <div
                  key={chip}
                  style={{
                    padding: "14px 22px",
                    borderRadius: 16,
                    backgroundColor: ODOO_PALETTE.dangerBg,
                    border: `1.5px solid ${ODOO_PALETTE.dangerBorder}`,
                    color: ODOO_PALETTE.danger,
                    fontSize: 25,
                    fontWeight: 600,
                    opacity: chipEnter,
                    transform: `translateY(${interpolate(
                      chipEnter,
                      [0, 1],
                      [16, 0]
                    )}px) scale(${interpolate(chipEnter, [0, 1], [0.9, 1])})`,
                  }}
                >
                  {chip}
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom Card: After (Close Invoicing) */}
        <div
          style={{
            width: 920,
            borderRadius: 28,
            padding: 36,
            backgroundColor: ODOO_PALETTE.white,
            border: `3px solid ${ODOO_PALETTE.teal}`,
            boxShadow: "0 24px 60px rgba(0, 160, 157, 0.16)",
            opacity: afterEnter,
            transform: `perspective(1200px) rotateX(${interpolate(
              afterEnter,
              [0, 1],
              [14, 0]
            )}deg) translateY(${interpolate(
              afterEnter,
              [0, 1],
              [40, 0]
            )}px) scale(${interpolate(afterEnter, [0, 1], [0.95, 1])})`,
          }}
        >
          {/* Card Header */}
          <div
            style={{
              height: 60,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
            }}
          >
            <div
              style={{
                fontSize: 34,
                fontWeight: 700,
                color: ODOO_PALETTE.textDark,
              }}
            >
              ✨ الجديد: Close Invoicing
            </div>
            <div
              style={{
                padding: "10px 22px",
                borderRadius: 9999,
                backgroundColor: isReopened
                  ? ODOO_PALETTE.successBg
                  : "#F1F5F9",
                border: isReopened
                  ? `1.5px solid ${ODOO_PALETTE.successBorder}`
                  : "1.5px solid #CBD5E1",
                color: isReopened
                  ? ODOO_PALETTE.success
                  : ODOO_PALETTE.textMuted,
                fontSize: 24,
                fontWeight: 700,
              }}
            >
              {isReopened ? "الفوترة مفتوحة" : "الفوترة مغلقة"}
            </div>
          </div>

          {/* Action Bar */}
          <div
            style={{
              marginTop: 24,
              height: 76,
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 18,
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
                  height: 68,
                  borderRadius: 16,
                  backgroundColor: ODOO_PALETTE.purple,
                  color: ODOO_PALETTE.white,
                  fontSize: 27,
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
                  height: 68,
                  borderRadius: 16,
                  border: "2.5px dashed #CBD5E1",
                  backgroundColor: ODOO_PALETTE.lightBg,
                  color: ODOO_PALETTE.textMuted,
                  fontSize: 24,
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
                width: 280,
                height: 68,
                borderRadius: 16,
                backgroundColor: ODOO_PALETTE.teal,
                color: ODOO_PALETTE.white,
                fontSize: 24,
                fontWeight: 700,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                boxShadow: "0 10px 24px rgba(0, 160, 157, 0.28)",
              }}
            >
              Reopen Invoicing
            </div>
          </div>

          {/* Allowed Chips */}
          <div
            style={{
              marginTop: 28,
              display: "flex",
              flexWrap: "wrap",
              gap: 14,
            }}
          >
            {allowedChips.map((chip, idx) => {
              const chipEnter = spring({
                frame:
                  frame -
                  (TIMELINE.cues.scene2AfterCardEnter + 48 + idx * 18),
                fps,
                config: SPRING_SNAPPY,
              });
              return (
                <div
                  key={chip}
                  style={{
                    padding: "14px 20px",
                    borderRadius: 16,
                    backgroundColor: ODOO_PALETTE.successBg,
                    border: `1.5px solid ${ODOO_PALETTE.successBorder}`,
                    color: ODOO_PALETTE.success,
                    fontSize: 24,
                    fontWeight: 700,
                    opacity: chipEnter,
                    transform: `translateY(${interpolate(
                      chipEnter,
                      [0, 1],
                      [16, 0]
                    )}px) scale(${interpolate(chipEnter, [0, 1], [0.9, 1])})`,
                  }}
                >
                  {chip}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {/* Cursor lands directly on "Reopen Invoicing" center (256, 802) */}
      <AnimatedCursor
        fromX={760}
        fromY={1180}
        toX={256}
        toY={802}
        moveStartFrame={TIMELINE.cues.scene2ReopenMoveStart}
        clickFrame={TIMELINE.cues.scene2ReopenClick}
        exitFrame={645}
        rippleColor={ODOO_PALETTE.teal}
      />
    </AbsoluteFill>
  );
};

const Scene3Commissions: React.FC<{ paymentPercentTarget: number }> = ({
  paymentPercentTarget,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const cardEnter = spring({
    frame: frame - 10,
    fps,
    config: SPRING_SMOOTH,
  });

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
    frame: frame - scene3BadgePop,
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: FONT_FAMILY }}>
      <SceneBackground variant="light" />

      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingTop: 175,
          gap: 36,
        }}
      >
        {/* Header */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 14,
            opacity: headerEnter,
            transform: `translateY(${interpolate(headerEnter, [0, 1], [-18, 0])}px)`,
          }}
        >
          <div
            style={{
              padding: "12px 34px",
              borderRadius: 9999,
              backgroundColor: ODOO_PALETTE.purple,
              color: ODOO_PALETTE.white,
              fontSize: 30,
              fontWeight: 700,
              boxShadow: "0 10px 26px rgba(113, 75, 103, 0.28)",
            }}
          >
            الميزة الثانية
          </div>
          <div
            style={{
              fontSize: 50,
              fontWeight: 700,
              color: ODOO_PALETTE.textDark,
              textAlign: "center",
            }}
          >
            العمولات حسب المحصّل فعلياً
          </div>
        </div>

        {/* Dual Progress Card */}
        <div
          style={{
            width: 920,
            borderRadius: 32,
            padding: 44,
            backgroundColor: ODOO_PALETTE.white,
            border: `2px solid ${ODOO_PALETTE.borderLight}`,
            boxShadow: "0 24px 60px rgba(17, 24, 39, 0.09)",
            display: "flex",
            flexDirection: "column",
            gap: 44,
            opacity: cardEnter,
            transform: `perspective(1200px) rotateX(${interpolate(
              cardEnter,
              [0, 1],
              [12, 0]
            )}deg) translateY(${interpolate(cardEnter, [0, 1], [32, 0])}px)`,
          }}
        >
          {/* Section A: Paid Amount */}
          <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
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
                  color: ODOO_PALETTE.textDark,
                }}
              >
                💳 المبلغ المحصّل من العميل
              </div>
              <div
                style={{
                  fontSize: 36,
                  fontWeight: 700,
                  color: ODOO_PALETTE.purple,
                }}
              >
                {displayPercent}%
              </div>
            </div>

            <div
              style={{
                height: 28,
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
                  background: `linear-gradient(90deg, ${ODOO_PALETTE.purple} 0%, ${ODOO_PALETTE.teal} 100%)`,
                }}
              />
            </div>

            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                fontSize: 27,
                fontWeight: 600,
                color: ODOO_PALETTE.textMuted,
              }}
            >
              <span style={{ color: ODOO_PALETTE.textDark, fontWeight: 700 }}>
                {paidAmount.toLocaleString("en-US")} ر.س
              </span>
              <span>من أصل 10,000 ر.س</span>
            </div>
          </div>

          <div
            style={{
              height: 2,
              width: "100%",
              backgroundColor: ODOO_PALETTE.borderLight,
            }}
          />

          {/* Section B: Commission */}
          <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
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
                  color: ODOO_PALETTE.textDark,
                }}
              >
                💰 عمولة المندوب المستحقة الآن
              </div>
              <div
                style={{
                  padding: "6px 18px",
                  borderRadius: 9999,
                  backgroundColor: ODOO_PALETTE.successBg,
                  color: ODOO_PALETTE.success,
                  fontSize: 24,
                  fontWeight: 700,
                }}
              >
                10% نسبة العمولة
              </div>
            </div>

            <div
              style={{
                height: 28,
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
                  backgroundColor: ODOO_PALETTE.success,
                }}
              />
            </div>

            <div
              style={{
                display: "flex",
                alignItems: "baseline",
                justifyContent: "space-between",
              }}
            >
              <div
                style={{
                  fontSize: 48,
                  fontWeight: 700,
                  color: ODOO_PALETTE.success,
                }}
              >
                {commissionAmount.toLocaleString("en-US")} ر.س
              </div>
              <div
                style={{
                  fontSize: 26,
                  fontWeight: 600,
                  color: ODOO_PALETTE.textMuted,
                }}
              >
                الحد الأقصى: 1,000 ر.س
              </div>
            </div>
          </div>
        </div>

        {/* Partial Settlement Feature Callout Card */}
        {frame >= scene3BadgePop && (
          <div
            style={{
              width: 920,
              padding: "22px 30px",
              borderRadius: 24,
              backgroundColor: ODOO_PALETTE.white,
              border: `2px solid ${ODOO_PALETTE.successBorder}`,
              boxShadow: "0 18px 44px rgba(16, 185, 129, 0.14)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              gap: 20,
              opacity: badgePop,
              transform: `perspective(1000px) rotateX(${interpolate(
                badgePop,
                [0, 1],
                [14, 0]
              )}deg) scale(${interpolate(
                badgePop,
                [0, 1],
                [0.92, 1]
              )}) translateY(${interpolate(badgePop, [0, 1], [18, 0])}px)`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
              <div
                style={{
                  width: 56,
                  height: 56,
                  borderRadius: 16,
                  backgroundColor: ODOO_PALETTE.successBg,
                  border: `1.5px solid ${ODOO_PALETTE.successBorder}`,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 28,
                  flexShrink: 0,
                }}
              >
                ⚡
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
                <div
                  style={{
                    fontSize: 28,
                    fontWeight: 700,
                    color: ODOO_PALETTE.textDark,
                  }}
                >
                  تسوية جزئية تلقائية مع كل دفعة
                </div>
                <div
                  style={{
                    fontSize: 22,
                    fontWeight: 600,
                    color: ODOO_PALETTE.tealDark,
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
                backgroundColor: ODOO_PALETTE.successBg,
                border: `1.5px solid ${ODOO_PALETTE.successBorder}`,
                color: ODOO_PALETTE.success,
                fontSize: 22,
                fontWeight: 700,
                display: "flex",
                alignItems: "center",
                gap: 8,
                flexShrink: 0,
              }}
            >
              <span
                style={{
                  width: 10,
                  height: 10,
                  borderRadius: "9999px",
                  backgroundColor: ODOO_PALETTE.success,
                }}
              />
              تلقائي
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

const Scene4Outro: React.FC<{ instagramHandle: string }> = ({
  instagramHandle,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const cardEnter = spring({
    frame: frame - 10,
    fps,
    config: SPRING_SNAPPY,
  });
  const avatarPop = spring({
    frame: frame - 18,
    fps,
    config: SPRING_SNAPPY,
  });
  const pillEnter = spring({
    frame: frame - 26,
    fps,
    config: SPRING_SNAPPY,
  });

  const isSaved = frame >= TIMELINE.cues.scene4SaveClick;
  const savePop = spring({
    frame: frame - TIMELINE.cues.scene4SaveClick,
    fps,
    config: SPRING_SNAPPY,
  });
  const pulse = isSaved ? 1 : 1 + Math.sin(frame * 0.14) * 0.025;

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: FONT_FAMILY }}>
      <SceneBackground variant="light" />

      <div
        style={{
          position: "relative",
          width: "100%",
          height: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          paddingTop: 260,
        }}
      >
        {/* Label */}
        <div
          dir="ltr"
          style={{
            height: 44,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 26,
            fontWeight: 700,
            letterSpacing: 4,
            color: ODOO_PALETTE.purple,
            opacity: headerEnter,
            transform: `translateY(${interpolate(headerEnter, [0, 1], [-16, 0])}px)`,
          }}
        >
          ODOO 20 SALES
        </div>

        {/* Headline */}
        <div
          style={{
            marginTop: 20,
            height: 80,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontSize: 54,
            fontWeight: 700,
            color: ODOO_PALETTE.textDark,
            textAlign: "center",
            opacity: headerEnter,
            transform: `translateY(${interpolate(headerEnter, [0, 1], [16, 0])}px)`,
          }}
        >
          احفظ المقطع وتابع حسابي
        </div>

        {/* Instagram Follow Card (matching Easymotion_Instagram_Follow_Card_v1) */}
        <div
          style={{
            marginTop: 150,
            width: 680,
            borderRadius: 48,
            backgroundColor: ODOO_PALETTE.white,
            border: `2px solid ${ODOO_PALETTE.borderLight}`,
            boxShadow: "0 28px 70px rgba(17, 24, 39, 0.12)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            paddingBottom: 52,
            opacity: cardEnter,
            transform: `perspective(1200px) rotateX(${interpolate(
              cardEnter,
              [0, 1],
              [12, 0]
            )}deg) translateY(${interpolate(cardEnter, [0, 1], [32, 0])}px)`,
          }}
        >
          {/* Overlapping Circular Avatar + Blue Verified Badge */}
          <div
            style={{
              position: "relative",
              width: 220,
              height: 220,
              marginTop: -110,
              transform: `scale(${interpolate(avatarPop, [0, 1], [0.75, 1])})`,
              opacity: avatarPop,
            }}
          >
            <div
              style={{
                width: "100%",
                height: "100%",
                borderRadius: "9999px",
                border: "10px solid #FFFFFF",
                boxShadow: "0 14px 32px rgba(17, 24, 39, 0.14)",
                overflow: "hidden",
                backgroundColor: ODOO_PALETTE.lightBg,
              }}
            >
              <Img
                src={staticFile("images/younis_avatar.jpg")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                }}
              />
            </div>

            {/* Verified Badge */}
            <div
              style={{
                position: "absolute",
                bottom: 6,
                right: 6,
                width: 52,
                height: 52,
                borderRadius: "9999px",
                backgroundColor: "#1D9BF0",
                border: "4px solid #FFFFFF",
                boxShadow: "0 6px 16px rgba(29, 155, 240, 0.35)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <svg width="26" height="26" viewBox="0 0 24 24" fill="none">
                <path
                  d="M5 13l4 4L19 7"
                  stroke="#FFFFFF"
                  strokeWidth="3.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </div>
          </div>

          {/* Subtitle */}
          <div
            style={{
              marginTop: 20,
              height: 40,
              display: "flex",
              alignItems: "center",
              fontSize: 30,
              fontWeight: 600,
              color: ODOO_PALETTE.textMuted,
            }}
          >
            تابعني على
          </div>

          {/* Instagram Wordmark */}
          <div
            dir="ltr"
            style={{
              marginTop: 8,
              height: 68,
              display: "flex",
              alignItems: "center",
              fontSize: 56,
              fontWeight: 700,
              letterSpacing: -1,
              color: "#111827",
            }}
          >
            Instagram
          </div>

          {/* Instagram Gradient Handle Pill */}
          <div
            dir="ltr"
            style={{
              marginTop: 26,
              height: 84,
              padding: "0 36px",
              borderRadius: 9999,
              border: "3.5px solid transparent",
              background: isSaved
                ? "linear-gradient(45deg, #F58529, #DD2A7B, #8134AF, #515BD4)"
                : "linear-gradient(#FFFFFF, #FFFFFF) padding-box, linear-gradient(45deg, #F58529, #DD2A7B, #8134AF, #515BD4) border-box",
              boxShadow: isSaved
                ? "0 16px 38px rgba(221, 42, 123, 0.35)"
                : "0 10px 26px rgba(17, 24, 39, 0.08)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 14,
              opacity: pillEnter,
              transform: isSaved
                ? `scale(${interpolate(savePop, [0, 1], [0.92, 1.04])})`
                : `scale(${pulse})`,
            }}
          >
            {/* Instagram Glyph */}
            <div
              style={{
                width: 44,
                height: 44,
                borderRadius: 12,
                background: isSaved
                  ? "rgba(255, 255, 255, 0.22)"
                  : "linear-gradient(45deg, #F58529, #DD2A7B, #8134AF)",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                flexShrink: 0,
              }}
            >
              <svg width="26" height="26" viewBox="0 0 24 24" fill="none">
                <rect
                  x="3"
                  y="3"
                  width="18"
                  height="18"
                  rx="5"
                  stroke="#FFFFFF"
                  strokeWidth="2.2"
                />
                <circle
                  cx="12"
                  cy="12"
                  r="4"
                  stroke="#FFFFFF"
                  strokeWidth="2.2"
                />
                <circle cx="17.5" cy="6.5" r="1.2" fill="#FFFFFF" />
              </svg>
            </div>

            <span
              style={{
                fontSize: 32,
                fontWeight: 700,
                color: isSaved ? ODOO_PALETTE.white : "#111827",
              }}
            >
              {isSaved ? `✓ ${instagramHandle}` : instagramHandle}
            </span>
          </div>
        </div>
      </div>

      {/* Cursor lands directly on the Instagram Handle Pill center (540, 886) */}
      <AnimatedCursor
        fromX={840}
        fromY={1180}
        toX={540}
        toY={886}
        moveStartFrame={TIMELINE.cues.scene4SaveMoveStart}
        clickFrame={TIMELINE.cues.scene4SaveClick}
        exitFrame={245}
        rippleColor="#DD2A7B"
      />
    </AbsoluteFill>
  );
};

export const Reel1_InvoicingCommissions: React.FC<Reel1InvoicingProps> = ({
  enableAudio,
  enableSfx = true,
  enableMusic = true,
  paymentPercentTarget,
  orderReference,
  instagramHandle = "@younisobed82",
}) => {
  const frame = useCurrentFrame();
  const { scenes, transitionFrames } = TIMELINE;

  const currentTheme: SceneTheme =
    frame < scenes.comparison.from
      ? scenes.hook.theme
      : frame < scenes.commissions.from
        ? scenes.comparison.theme
        : frame < scenes.outro.from
          ? scenes.commissions.theme
          : scenes.outro.theme;

  return (
    <AbsoluteFill dir="rtl" style={{ fontFamily: FONT_FAMILY }}>
      <TransitionSeries>
        <TransitionSeries.Sequence
          durationInFrames={scenes.hook.duration + transitionFrames}
        >
          <Scene1Hook orderReference={orderReference} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence
          durationInFrames={scenes.comparison.duration + transitionFrames}
        >
          <Scene2Comparison />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence
          durationInFrames={scenes.commissions.duration + transitionFrames}
        >
          <Scene3Commissions paymentPercentTarget={paymentPercentTarget} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-bottom" })}
          timing={linearTiming({ durationInFrames: transitionFrames })}
        />

        <TransitionSeries.Sequence durationInFrames={scenes.outro.duration}>
          <Scene4Outro instagramHandle={instagramHandle} />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      <CaptionBar cues={TIMELINE.captions} theme={currentTheme} />

      {enableAudio && (
        <>
          <Sequence from={scenes.hook.from + 6} durationInFrames={280}>
            <Audio src={staticFile("audio/odoo20_sales/reel1_scene1.mp3")} volume={1} />
          </Sequence>
          <Sequence from={scenes.comparison.from + 12} durationInFrames={665}>
            <Audio src={staticFile("audio/odoo20_sales/reel1_scene2.mp3")} volume={1} />
          </Sequence>
          <Sequence from={scenes.commissions.from + 12} durationInFrames={542}>
            <Audio src={staticFile("audio/odoo20_sales/reel1_scene3.mp3")} volume={1} />
          </Sequence>
          <Sequence from={scenes.outro.from + 12} durationInFrames={245}>
            <Audio src={staticFile("audio/odoo20_sales/reel1_scene4.mp3")} volume={1} />
          </Sequence>
        </>
      )}

      {enableMusic && (
        <Audio
          src={staticFile("sfx/lofi_ambient.wav")}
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
          {/* Unified element appear SFX across all scenes */}
          {[
            { frame: 0, volume: 0.42 },
            { frame: 6, volume: 0.5 },
            { frame: scenes.comparison.from, volume: 0.42 },
            { frame: scenes.comparison.from + 90, volume: 0.5 },
            { frame: scenes.comparison.from + 140, volume: 0.34 },
            { frame: scenes.comparison.from + 175, volume: 0.34 },
            { frame: scenes.comparison.from + 210, volume: 0.34 },
            {
              frame: scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter,
              volume: 0.5,
            },
            {
              frame:
                scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 22,
              volume: 0.4,
            },
            {
              frame:
                scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 48,
              volume: 0.34,
            },
            {
              frame:
                scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 66,
              volume: 0.34,
            },
            {
              frame:
                scenes.comparison.from + TIMELINE.cues.scene2AfterCardEnter + 84,
              volume: 0.34,
            },
            { frame: scenes.commissions.from, volume: 0.42 },
            { frame: scenes.commissions.from + 10, volume: 0.5 },
            {
              frame: scenes.commissions.from + TIMELINE.cues.scene3BadgePop,
              volume: 0.5,
            },
            { frame: scenes.outro.from, volume: 0.5 },
          ].map(({ frame, volume }) => (
            <Sequence key={frame} from={frame} durationInFrames={25}>
              <Audio
                src={staticFile("sfx/odoo20_sales/pop_1.mp3")}
                volume={volume}
              />
            </Sequence>
          ))}

          {/* Scene 1: Mouse click then error alert */}
          <Sequence from={TIMELINE.cues.scene1Click} durationInFrames={25}>
            <Audio src={staticFile("sfx/odoo20_sales/mouse_click.mp3")} volume={0.9} />
          </Sequence>
          <Sequence from={TIMELINE.cues.scene1Alert} durationInFrames={45}>
            <Audio src={staticFile("sfx/odoo20_sales/alert_error.wav")} volume={0.75} />
          </Sequence>

          {/* Scene 2: Transition + Reopen mouse click + chime */}
          <Sequence from={scenes.comparison.from - 6} durationInFrames={35}>
            <Audio src={staticFile("sfx/odoo20_sales/short_whoosh.mp3")} volume={0.5} />
          </Sequence>
          <Sequence
            from={scenes.comparison.from + TIMELINE.cues.scene2ReopenClick}
            durationInFrames={25}
          >
            <Audio src={staticFile("sfx/odoo20_sales/mouse_click.mp3")} volume={0.9} />
          </Sequence>
          <Sequence
            from={scenes.comparison.from + TIMELINE.cues.scene2ReopenClick + 5}
            durationInFrames={40}
          >
            <Audio src={staticFile("sfx/odoo20_sales/button_chime.wav")} volume={0.6} />
          </Sequence>

          {/* Scene 3: Transition + Counter ticks (Phase 1 & Phase 2) */}
          <Sequence from={scenes.commissions.from - 6} durationInFrames={35}>
            <Audio src={staticFile("sfx/odoo20_sales/fast_swoosh.mp3")} volume={0.45} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase1Start}
            durationInFrames={
              TIMELINE.cues.scene3Phase1End - TIMELINE.cues.scene3Phase1Start
            }
          >
            <Audio
              src={staticFile("sfx/odoo20_sales/counter_tick.wav")}
              loop
              volume={0.28}
            />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase1End}
            durationInFrames={25}
          >
            <Audio src={staticFile("sfx/odoo20_sales/coin_settle.wav")} volume={0.35} />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase2Start}
            durationInFrames={
              TIMELINE.cues.scene3Phase2End - TIMELINE.cues.scene3Phase2Start
            }
          >
            <Audio
              src={staticFile("sfx/odoo20_sales/counter_tick.wav")}
              loop
              volume={0.28}
            />
          </Sequence>
          <Sequence
            from={scenes.commissions.from + TIMELINE.cues.scene3Phase2End}
            durationInFrames={25}
          >
            <Audio src={staticFile("sfx/odoo20_sales/coin_settle.wav")} volume={0.38} />
          </Sequence>

          {/* Scene 4: Transition + Save mouse click + chime */}
          <Sequence from={scenes.outro.from - 6} durationInFrames={35}>
            <Audio src={staticFile("sfx/odoo20_sales/short_whoosh.mp3")} volume={0.45} />
          </Sequence>
          <Sequence
            from={scenes.outro.from + TIMELINE.cues.scene4SaveClick}
            durationInFrames={25}
          >
            <Audio src={staticFile("sfx/odoo20_sales/mouse_click_2.mp3")} volume={0.9} />
          </Sequence>
        </>
      )}
    </AbsoluteFill>
  );
};
