import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { Rocket, Sparkles } from "lucide-react";
import { z } from "zod";
import { BRAND_IDENTITIES } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import demoNarrationJson from "./demoNarrationData.json";
import { NarrationData, RtlCaptions } from "./RtlCaptions";
import { StrikethroughCardScene } from "./scenes/StrikethroughCardScene";
import { InterviewChatScene } from "./scenes/InterviewChatScene";
import { DashboardPillsScene } from "./scenes/DashboardPillsScene";

loadArabicFonts();
const demoNarration = demoNarrationJson as NarrationData;

export const demoShowcaseSchema = z.object({
  brand: z
    .enum([
      "younis_editorial",
      "satr_teal_gold",
      "espresso_luxury",
      "odoo_enterprise",
    ])
    .describe("الهوية البصرية"),
  textureOverlay: z
    .enum(["none", "paper-grain", "film-grain", "warm-leak"])
    .describe("خامة التأثير"),
  enableNarration: z.boolean().describe("صوت يونس v3"),
  showCaptions: z.boolean().describe("الترجمة المتزامنة"),
  enableMusic: z.boolean().describe("موسيقى خلفية"),
  enableSfx: z.boolean().describe("المؤثرات الصوتية"),
});

export type DemoShowcaseProps = z.infer<typeof demoShowcaseSchema>;

const SPRING_SNAPPY = { damping: 16, stiffness: 210, mass: 0.75 };

const HookPaperHighlighterScene: React.FC<{
  palette: (typeof BRAND_IDENTITIES)["younis_editorial"];
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const badgeEnter = spring({ frame, fps, config: SPRING_SNAPPY });
  const titleEnter = spring({
    frame: Math.max(0, frame - 8),
    fps,
    config: SPRING_SNAPPY,
  });
  const highlightWidth = interpolate(frame, [20, 44], [0, 100], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 54px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          display: "inline-flex",
          alignItems: "center",
          gap: 12,
          backgroundColor: palette.accentSoft,
          color: palette.accentPrimary,
          padding: "12px 28px",
          borderRadius: 999,
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: 28,
          marginBottom: 36,
          opacity: badgeEnter,
          transform: `scale(${interpolate(badgeEnter, [0, 1], [0.8, 1])})`,
        }}
      >
        <Sparkles size={26} color={palette.accentPrimary} />
        <span>أتمتة ذكية 2026</span>
      </div>

      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 800,
          fontSize: isPortrait ? 78 : 88,
          color: palette.textPrimary,
          textAlign: "center",
          lineHeight: 1.32,
          opacity: titleEnter,
          transform: `translateY(${interpolate(titleEnter, [0, 1], [35, 0])}px)`,
        }}
      >
        <div>اختصر 4 ساعات شغل يدوي</div>
        <div style={{ marginTop: 14 }}>
          <span>في </span>
          <span style={{ position: "relative", display: "inline-block", padding: "0 16px" }}>
            <span
              style={{
                position: "absolute",
                right: 0,
                bottom: 6,
                height: "82%",
                width: `${highlightWidth}%`,
                backgroundColor: palette.accentPrimary,
                borderRadius: 14,
                zIndex: 0,
              }}
            />
            <span style={{ position: "relative", color: "#FFFFFF", zIndex: 1 }}>
              10 ثواني بس!
            </span>
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const DemoCtaScene: React.FC<{
  palette: (typeof BRAND_IDENTITIES)["younis_editorial"];
  isPortrait: boolean;
}> = ({ palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: SPRING_SNAPPY });
  const pillEnter = spring({
    frame: Math.max(0, frame - 14),
    fps,
    config: SPRING_SNAPPY,
  });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 54px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 860 : 1080,
          backgroundColor: palette.accentPrimary,
          borderRadius: palette.cornerRadius + 10,
          boxShadow: `0 28px 70px ${palette.accentPrimary}44`,
          padding: isPortrait ? "60px 44px" : "56px 72px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          gap: 24,
          opacity: enter,
          transform: `scale(${interpolate(enter, [0, 1], [0.9, 1])})`,
        }}
      >
        <div
          style={{
            width: 88,
            height: 88,
            borderRadius: 24,
            backgroundColor: "rgba(255,255,255,0.2)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <Rocket size={44} color="#FFFFFF" />
        </div>
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 54 : 60,
            color: "#FFFFFF",
            lineHeight: 1.3,
          }}
        >
          اكتب كلمة <span style={{ textDecoration: "underline" }}>أتمتة</span> في التعليقات
        </div>
        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 30 : 32,
            color: "rgba(255,255,255,0.9)",
          }}
        >
          عشان أرسل لك الطريقة كاملة فوراً
        </div>
        <div
          style={{
            backgroundColor: "#FFFFFF",
            color: palette.accentPrimary,
            padding: "14px 36px",
            borderRadius: 999,
            fontFamily: "IBMPlexSansArabic, sans-serif",
            fontWeight: 800,
            fontSize: 28,
            opacity: pillEnter,
            transform: `scale(${interpolate(pillEnter, [0, 1], [0.75, 1])})`,
          }}
        >
          {palette.watermark}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const DemoShowcaseReel: React.FC<DemoShowcaseProps> = ({
  brand,
  textureOverlay,
  enableNarration,
  showCaptions,
  enableMusic,
  enableSfx,
}) => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[brand];

  const driftX = (frame * 0.6) % 48;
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
    [0.07, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: palette.bgPrimary, overflow: "hidden" }}>
      {/* Animated Dot Grid */}
      <div
        style={{
          position: "absolute",
          inset: -48,
          backgroundImage: `radial-gradient(${palette.dotGrid} 2.2px, transparent 2.2px)`,
          backgroundSize: "48px 48px",
          transform: `translateX(${driftX}px)`,
          opacity: 0.75,
        }}
      />

      {/* Voice + Music Tracks */}
      {enableNarration && (
        <Audio src={staticFile(demoNarration.audioFile)} volume={1} />
      )}
      {enableMusic && (
        <Audio src={staticFile("audio/tech_beat.wav")} volume={musicVol} />
      )}

      {/* Cinematic TransitionSeries */}
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={135}>
          {enableSfx && (
            <Audio src={staticFile("sfx/highlighter_1.wav")} volume={0.45} />
          )}
          <HookPaperHighlighterScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: 15 })}
        />

        <TransitionSeries.Sequence durationInFrames={135}>
          {enableSfx && (
            <Audio src={staticFile("sfx/whoosh_velocity.mp3")} volume={0.45} />
          )}
          <StrikethroughCardScene
            palette={palette}
            springConfig={SPRING_SNAPPY}
            oldLabel="نسخ ومراجعة يدوية"
            newPill="أتمتة ذكية بالثانية"
            headline="وداعاً للأخطاء والتكرار"
            subline="البيانات تتحرك وتُراجع تلقائياً"
            isPortrait={isPortrait}
          />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={wipe({ direction: "from-right" })}
          timing={linearTiming({ durationInFrames: 15 })}
        />

        <TransitionSeries.Sequence durationInFrames={165}>
          {enableSfx && (
            <Audio src={staticFile("sfx/typewriter_fast.wav")} volume={0.3} />
          )}
          <InterviewChatScene
            palette={palette}
            springConfig={SPRING_SNAPPY}
            headlinePrefix="النظام ينفّذ"
            headlineHighlight="تلقائياً"
            toolName="Automation Engine"
            questions={[
              "تجهيز الفاتورة والضريبة فوراً",
              "تحديث المخزون في كل الفروع",
              "إرسال إشعار للعميل باللحظة",
            ]}
            ideaLabel="النتيجة النهائية"
            ideaResult="عملية متكاملة في 10 ثواني فقط"
            isPortrait={isPortrait}
          />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-bottom" })}
          timing={linearTiming({ durationInFrames: 15 })}
        />

        <TransitionSeries.Sequence durationInFrames={165}>
          {enableSfx && (
            <Audio src={staticFile("sfx/shutter_1.wav")} volume={0.45} />
          )}
          <DashboardPillsScene
            palette={palette}
            springConfig={SPRING_SNAPPY}
            title="أرقام تتكلم عن نفسها"
            sidePills={["توفير الوقت", "دقة محاسبية", "سرعة فائقة"]}
            gauges={[
              { label: "توفير الوقت", percent: 95 },
              { label: "دقة البيانات", percent: 100 },
              { label: "سرعة التنفيذ", percent: 92 },
            ]}
            isPortrait={isPortrait}
          />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={wipe({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: 15 })}
        />

        <TransitionSeries.Sequence durationInFrames={180}>
          {enableSfx && (
            <Audio src={staticFile("sfx/code_success_chime.wav")} volume={0.5} />
          )}
          <DemoCtaScene palette={palette} isPortrait={isPortrait} />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {/* Word-by-word RTL Captions */}
      {showCaptions && (
        <RtlCaptions
          beats={demoNarration.beats}
          palette={palette}
          isPortrait={isPortrait}
        />
      )}

      {/* Editorial Paper Texture */}
      {textureFile && (
        <Img
          src={staticFile(textureFile)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: textureOverlay === "paper-grain" ? 0.2 : 0.4,
            mixBlendMode: textureOverlay === "warm-leak" ? "screen" : "multiply",
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
