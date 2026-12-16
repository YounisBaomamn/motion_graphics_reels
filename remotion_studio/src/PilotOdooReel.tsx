import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  Sequence,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { MessageSquareCode } from "lucide-react";
import { z } from "zod";
import { BRAND_IDENTITIES, BrandId } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import narrationJson from "./narrationData.json";
import { NarrationData, RtlCaptions } from "./RtlCaptions";
import { StrikethroughCardScene } from "./scenes/StrikethroughCardScene";
import { PolarityFlowScene } from "./scenes/PolarityFlowScene";
import { DashboardPillsScene } from "./scenes/DashboardPillsScene";
import { CarouselCardsScene } from "./scenes/CarouselCardsScene";

loadArabicFonts();
const narrationData = narrationJson as NarrationData;

export const pilotOdooSchema = z.object({
  brand: z
    .enum([
      "odoo_enterprise",
      "younis_editorial",
      "satr_teal_gold",
      "espresso_luxury",
    ])
    .describe("الهوية البصرية (Brand Identity)"),
  textureOverlay: z
    .enum(["none", "paper-grain", "film-grain", "warm-leak"])
    .describe("خامة التأثير (Texture Overlay)"),
  springPreset: z
    .enum(["snappy", "smooth", "bouncy"])
    .describe("نعومة الحركة (Motion Feel)"),
  enableNarration: z.boolean().describe("التعليق الصوتي العربي"),
  showCaptions: z.boolean().describe("الترجمة المتزامنة (RTL Captions)"),
  enableMusic: z.boolean().describe("موسيقى خلفية هادئة"),
  enableSfx: z.boolean().describe("المؤثرات الصوتية (SFX)"),
  ctaKeyword: z.string().describe("كلمة التعليق (CTA Keyword)"),
});

export type PilotOdooProps = z.infer<typeof pilotOdooSchema>;

const SPRINGS = {
  snappy: { damping: 16, stiffness: 220, mass: 0.7 },
  smooth: { damping: 24, stiffness: 120, mass: 0.9 },
  bouncy: { damping: 10, stiffness: 180, mass: 0.8 },
};

const CtaEndScene: React.FC<{
  brand: BrandId;
  keyword: string;
  springConfig: { damping: number; stiffness: number; mass: number };
  isPortrait: boolean;
}> = ({ brand, keyword, springConfig, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const palette = BRAND_IDENTITIES[brand];

  const cardEnter = spring({ frame, fps, config: springConfig });
  const pillEnter = spring({
    frame: Math.max(0, frame - 14),
    fps,
    config: springConfig,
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
          boxShadow: `0 30px 70px ${palette.accentPrimary}45`,
          padding: isPortrait ? "64px 44px" : "56px 72px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          gap: 26,
          opacity: cardEnter,
          transform: `scale(${interpolate(cardEnter, [0, 1], [0.9, 1])})`,
        }}
      >
        <div
          style={{
            width: 88,
            height: 88,
            borderRadius: 24,
            backgroundColor: "rgba(255,255,255,0.18)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <MessageSquareCode size={46} color="#FFFFFF" />
        </div>

        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 52 : 58,
            color: "#FFFFFF",
            lineHeight: 1.3,
          }}
        >
          اكتب كلمة <span style={{ textDecoration: "underline" }}>{keyword}</span> في التعليقات
        </div>

        <div
          style={{
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 600,
            fontSize: isPortrait ? 30 : 32,
            color: "rgba(255,255,255,0.9)",
          }}
        >
          وسأرسل لك خطة التحول لـ Odoo مجاناً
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

export const PilotOdooReel: React.FC<PilotOdooProps> = ({
  brand,
  textureOverlay,
  springPreset,
  enableNarration,
  showCaptions,
  enableMusic,
  enableSfx,
  ctaKeyword,
}) => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[brand];
  const springConfig = SPRINGS[springPreset];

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
    [0.08, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: palette.bgPrimary, overflow: "hidden" }}>
      {/* Background Dot Grid */}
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

      {/* Audio Tracks */}
      {enableNarration && (
        <Audio src={staticFile(narrationData.audioFile)} volume={1} />
      )}
      {enableMusic && (
        <Audio src={staticFile("audio/tech_beat.wav")} volume={musicVol} />
      )}

      {/* Scene 1 (0 -> 105): Strikethrough Reframing */}
      <Sequence durationInFrames={105}>
        {enableSfx && <Audio src={staticFile("sfx/whoosh.wav")} volume={0.45} />}
        <StrikethroughCardScene
          palette={palette}
          springConfig={springConfig}
          oldLabel="إكسل وبرامج قديمة"
          newPill="نظام واحد متكامل (Odoo)"
          headline="اجمع شركتك في مكان واحد"
          subline="أوقف التشتت بين الملفات المتفرقة"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* Scene 2 (105 -> 225): Dark-to-Light Polarity Flow */}
      <Sequence from={105} durationInFrames={120}>
        {enableSfx && (
          <Audio src={staticFile("sfx/whip_whoosh_stereo.wav")} volume={0.45} />
        )}
        <PolarityFlowScene
          palette={palette}
          springConfig={springConfig}
          stepNumber="!"
          problemTitle="خسارة وقت وفلوس كل يوم"
          problemDesc="إدخال يدوي متكرر + أخطاء فوترة بدون ما تدري"
          solutionTitle="أتمتة لحظية في Odoo"
          solutionDesc="الفاتورة والمخزون والحسابات تتحدث في ثانية واحدة"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* Scene 3 (225 -> 345): Dashboard + Side Pills & Gauges */}
      <Sequence from={225} durationInFrames={120}>
        {enableSfx && <Audio src={staticFile("sfx/pop.wav")} volume={0.45} />}
        <DashboardPillsScene
          palette={palette}
          springConfig={springConfig}
          title="لوحة تحكم حية لقرارات أسرع"
          sidePills={["المبيعات", "المحاسبة", "المخزون"]}
          gauges={[
            { label: "سرعة التنفيذ", percent: 94 },
            { label: "دقة البيانات", percent: 99 },
            { label: "توفير الوقت", percent: 88 },
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* Scene 4 (345 -> 465): Feature Carousel */}
      <Sequence from={345} durationInFrames={120}>
        {enableSfx && <Audio src={staticFile("sfx/card_slide_1.wav")} volume={0.45} />}
        <CarouselCardsScene
          palette={palette}
          springConfig={springConfig}
          headerEyebrow="لماذا Odoo؟"
          headerTitle="ثلاث ركائز لنمو شركتك"
          items={[
            {
              badge: "01 • AUTOMATION",
              title: "فوترة وتحصيل آلي",
              desc: "من عرض السعر إلى القيد المحاسبي بضغطة زر",
              footerTag: "account.move.create()",
            },
            {
              badge: "02 • REAL-TIME",
              title: "تقارير أرباح لحظية",
              desc: "اعرف ربحك وتكاليفك في أي لحظة",
              footerTag: "financial.dashboard.live()",
            },
            {
              badge: "03 • SCALE",
              title: "يتوسع مع فريقك",
              desc: "ابدأ بالمحاسبة وأضف الموارد البشرية والمبيعات",
              footerTag: "odoo.modules.install()",
            },
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* Scene 5 (465 -> 630): CTA */}
      <Sequence from={465} durationInFrames={165}>
        {enableSfx && (
          <Audio src={staticFile("sfx/code_success_chime.wav")} volume={0.5} />
        )}
        <CtaEndScene
          brand={brand}
          keyword={ctaKeyword}
          springConfig={springConfig}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* Synchronized Arabic RTL Captions */}
      {showCaptions && (
        <RtlCaptions
          beats={narrationData.beats}
          palette={palette}
          isPortrait={isPortrait}
        />
      )}

      {/* Editorial Texture Overlay */}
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
