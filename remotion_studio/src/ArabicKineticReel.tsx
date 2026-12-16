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
import { Sparkles, Zap } from "lucide-react";
import { z } from "zod";
import { BRAND_IDENTITIES, BrandPalette } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import narrationJson from "./narrationData.json";
import { NarrationData, RtlCaptions } from "./RtlCaptions";
import { SFX_OPTIONS } from "./sfxCatalog";
import { SplitComparisonScene } from "./SplitComparisonScene";
import { UiShowcaseScene } from "./UiShowcaseScene";

const narrationData = narrationJson as NarrationData;

export const arabicKineticSchema = z.object({
  brand: z
    .enum([
      "younis_editorial",
      "satr_teal_gold",
      "espresso_luxury",
      "odoo_enterprise",
    ])
    .describe("الهوية البصرية (Brand Identity)"),
  bgStyle: z
    .enum(["dot-grid", "clean", "radial-glow"])
    .describe("نمط الخلفية (Background Style)"),
  textureOverlay: z
    .enum(["none", "paper-grain", "film-grain", "warm-leak"])
    .describe("خامة التأثير (Texture Overlay)"),
  springPreset: z
    .enum(["snappy", "smooth", "bouncy"])
    .describe("سرعة ونعومة الحركة (Motion Feel)"),
  enableNarration: z.boolean().describe("تفعيل التعليق الصوتي (Narration)"),
  showCaptions: z.boolean().describe("إظهار الترجمة المتزامنة (RTL Captions)"),
  enableSfx: z.boolean().describe("تفعيل المؤثرات الصوتية (SFX)"),
  sfxVolume: z.number().min(0).max(1).step(0.05).describe("مستوى الصوت (SFX Volume)"),
  hookSfx: z.enum(SFX_OPTIONS).describe("صوت البداية (Hook SFX)"),
  transitionSfx: z.enum(SFX_OPTIONS).describe("صوت الانتقالات (Transition SFX)"),
  hookLine1: z.string().describe("السطر الأول (Hook)"),
  hookAccent: z.string().describe("الكلمة المميزة (Accent)"),
  beat1Title: z.string().describe("عنوان البطاقة (Card Title)"),
  beat1Sub: z.string().describe("وصف البطاقة (Card Subtitle)"),
  beforeTitle: z.string().describe("عنوان قبل (Before Title)"),
  afterTitle: z.string().describe("عنوان بعد (After Title)"),
  uiCaption: z.string().describe("عنوان عرض الواجهة (3D UI Caption)"),
  uiImage: z.string().describe("ملف الصورة داخل public/images"),
  beat2Number: z.number().min(1).max(999).describe("الرقم القياسي (KPI Number)"),
  beat2Suffix: z.string().describe("لاحقة الرقم (e.g. % or x)"),
  beat2Label: z.string().describe("وصف الرقم (KPI Label)"),
  ctaKeyword: z.string().describe("كلمة التعليق (CTA Keyword)"),
  ctaSub: z.string().describe("نص الدعوة (CTA Subtitle)"),
});

export type ArabicKineticProps = z.infer<typeof arabicKineticSchema>;

const SPRING_CONFIGS = {
  snappy: { damping: 16, stiffness: 220, mass: 0.7 },
  smooth: { damping: 24, stiffness: 120, mass: 0.9 },
  bouncy: { damping: 10, stiffness: 180, mass: 0.8 },
};

const BackgroundLayer: React.FC<{
  palette: BrandPalette;
  bgStyle: ArabicKineticProps["bgStyle"];
  textureOverlay: ArabicKineticProps["textureOverlay"];
}> = ({ palette, bgStyle, textureOverlay }) => {
  const frame = useCurrentFrame();
  const driftX = (frame * 0.6) % 48;

  const textureFile =
    textureOverlay === "paper-grain"
      ? "textures/paper_grain.png"
      : textureOverlay === "film-grain"
      ? "textures/film_grain.png"
      : textureOverlay === "warm-leak"
      ? "textures/warm_leak.png"
      : null;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: palette.bgPrimary,
        overflow: "hidden",
      }}
    >
      {bgStyle === "dot-grid" && (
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
      )}
      {bgStyle === "radial-glow" && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `radial-gradient(circle at 50% 38%, ${palette.accentSoft}55 0%, transparent 62%)`,
          }}
        />
      )}
      {textureFile && (
        <Img
          src={staticFile(textureFile)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: textureOverlay === "paper-grain" ? 0.22 : 0.45,
            mixBlendMode: textureOverlay === "warm-leak" ? "screen" : "multiply",
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};

const HookScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  hookLine1: string;
  hookAccent: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, hookLine1, hookAccent, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const words = hookLine1.split(" ");
  const accentScale = spring({
    frame: Math.max(0, frame - words.length * 4),
    fps,
    config: springConfig,
  });

  const fontSize = isPortrait ? 86 : 96;
  const accentSize = isPortrait ? 104 : 112;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 72px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "18px 22px",
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize,
          lineHeight: 1.3,
          color: palette.textPrimary,
          textAlign: "center",
        }}
      >
        {words.map((word, idx) => {
          const prog = spring({
            frame: Math.max(0, frame - idx * 4),
            fps,
            config: springConfig,
          });
          const y = interpolate(prog, [0, 1], [48, 0]);
          return (
            <span
              key={idx}
              style={{
                display: "inline-block",
                opacity: prog,
                transform: `translateY(${y}px)`,
              }}
            >
              {word}
            </span>
          );
        })}
      </div>

      <div
        style={{
          marginTop: 28,
          display: "inline-flex",
          alignItems: "center",
          gap: 18,
          padding: "14px 44px",
          borderRadius: 999,
          backgroundColor: palette.accentPrimary,
          color: "#FFFFFF",
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize: accentSize,
          transform: `scale(${accentScale})`,
          opacity: accentScale,
          boxShadow: `0 18px 42px ${palette.accentPrimary}44`,
        }}
      >
        <Sparkles size={isPortrait ? 52 : 58} strokeWidth={2.5} />
        <span>{hookAccent}</span>
      </div>
    </AbsoluteFill>
  );
};

const CardWindowScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  title: string;
  subtitle: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, title, subtitle, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: springConfig });
  const cardScale = interpolate(enter, [0, 1], [0.88, 1]);
  const rotateX = interpolate(enter, [0, 1], [14, 0]);
  const cardBg =
    palette.name === "satr_teal_gold" || palette.name === "espresso_luxury"
      ? palette.surface
      : "#FFFFFF";
  const cardText =
    palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 60px" : "0 180px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 920 : 1240,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.border}`,
          boxShadow: "0 28px 60px rgba(0, 0, 0, 0.14)",
          transform: `perspective(1200px) rotateX(${rotateX}deg) scale(${cardScale})`,
          opacity: enter,
          overflow: "hidden",
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            padding: "20px 28px",
            borderBottom: `1.5px solid ${palette.border}`,
            backgroundColor: palette.surfaceMuted,
            direction: "ltr",
          }}
        >
          <div style={{ display: "flex", gap: 10 }}>
            <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#EF4444" }} />
            <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#F59E0B" }} />
            <span style={{ width: 14, height: 14, borderRadius: 99, backgroundColor: "#10B981" }} />
          </div>
          <span
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontSize: 22,
              fontWeight: 700,
              color: palette.textMuted,
            }}
          >
            Remotion Studio + RTL
          </span>
          <div style={{ width: 52 }} />
        </div>

        <div style={{ padding: isPortrait ? "56px 48px" : "64px 72px", textAlign: "right" }}>
          <div
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 10,
              padding: "8px 22px",
              borderRadius: 999,
              backgroundColor: palette.accentSoft,
              color: palette.accentPrimary,
              fontFamily: "IBMPlexSansArabic, sans-serif",
              fontSize: 26,
              fontWeight: 700,
              marginBottom: 24,
            }}
          >
            <Zap size={24} strokeWidth={2.5} />
            <span>تحديث فوري بدون رندر</span>
          </div>
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 700,
              fontSize: isPortrait ? 62 : 68,
              lineHeight: 1.35,
              color: cardText,
              marginBottom: 22,
            }}
          >
            {title}
          </div>
          <div
            style={{
              fontFamily: "CairoArabic, sans-serif",
              fontWeight: 600,
              fontSize: isPortrait ? 36 : 40,
              lineHeight: 1.55,
              color: palette.textMuted,
            }}
          >
            {subtitle}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

const MetricScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  targetNumber: number;
  suffix: string;
  label: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, targetNumber, suffix, label, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const prog = spring({ frame, fps, config: springConfig });
  const currentNum = Math.round(interpolate(prog, [0, 1], [0, targetNumber]));

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 72px" : "0 160px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 210 : 230,
          lineHeight: 1,
          color: palette.accentPrimary,
          transform: `scale(${interpolate(prog, [0, 1], [0.7, 1])})`,
          opacity: prog,
          direction: "ltr",
        }}
      >
        {currentNum}
        {suffix}
      </div>
      <div
        style={{
          marginTop: 24,
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 56 : 64,
          color: palette.textPrimary,
          textAlign: "center",
          opacity: prog,
          transform: `translateY(${interpolate(prog, [0, 1], [28, 0])}px)`,
        }}
      >
        {label}
      </div>
    </AbsoluteFill>
  );
};

const CtaScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  keyword: string;
  subtitle: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, keyword, subtitle, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: springConfig });
  const clickFrame = Math.max(0, frame - 22);
  const clickBounce = spring({
    frame: clickFrame,
    fps,
    config: { damping: 12, stiffness: 260, mass: 0.6 },
  });
  const pillScale = frame >= 22 && frame <= 28 ? 0.93 : 1;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 72px" : "0 160px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 52 : 60,
          color: palette.textPrimary,
          marginBottom: 36,
          textAlign: "center",
          opacity: enter,
        }}
      >
        {subtitle}
      </div>
      <div
        style={{
          padding: isPortrait ? "26px 68px" : "28px 84px",
          borderRadius: 999,
          backgroundColor: palette.accentPrimary,
          color: "#FFFFFF",
          fontFamily: "IBMPlexSansArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 84 : 92,
          transform: `scale(${enter * pillScale})`,
          boxShadow: `0 22px 50px ${palette.accentPrimary}55`,
          opacity: clickBounce > 0 ? 1 : enter,
        }}
      >
        {keyword}
      </div>
    </AbsoluteFill>
  );
};

export const ArabicKineticReel: React.FC<ArabicKineticProps> = (props) => {
  loadArabicFonts();
  const { width, height } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[props.brand];
  const springConfig = SPRING_CONFIGS[props.springPreset];

  return (
    <AbsoluteFill>
      <BackgroundLayer
        palette={palette}
        bgStyle={props.bgStyle}
        textureOverlay={props.textureOverlay}
      />

      {props.enableNarration && (
        <Audio src={staticFile(narrationData.audioFile)} volume={0.95} />
      )}

      <Sequence durationInFrames={75} name="01 Hook">
        {props.enableSfx && (
          <Audio src={staticFile(`sfx/${props.hookSfx}`)} volume={props.sfxVolume} />
        )}
        <HookScene
          palette={palette}
          springConfig={springConfig}
          hookLine1={props.hookLine1}
          hookAccent={props.hookAccent}
          isPortrait={isPortrait}
        />
      </Sequence>

      <Sequence from={75} durationInFrames={90} name="02 Card Window">
        {props.enableSfx && (
          <Audio src={staticFile("sfx/pop.wav")} volume={props.sfxVolume} />
        )}
        <CardWindowScene
          palette={palette}
          springConfig={springConfig}
          title={props.beat1Title}
          subtitle={props.beat1Sub}
          isPortrait={isPortrait}
        />
      </Sequence>

      <Sequence from={165} durationInFrames={90} name="03 Before vs After">
        {props.enableSfx && (
          <Audio src={staticFile(`sfx/${props.transitionSfx}`)} volume={props.sfxVolume} />
        )}
        <SplitComparisonScene
          palette={palette}
          springConfig={springConfig}
          beforeTitle={props.beforeTitle}
          beforeItems={["رندر كامل مع كل تعديل", "تشتت بين ملفات وبرامج"]}
          afterTitle={props.afterTitle}
          afterItems={["معاينة حية بالمتصفح", "مزامنة صوتية وكابشن تلقائي"]}
          isPortrait={isPortrait}
        />
      </Sequence>

      <Sequence from={255} durationInFrames={90} name="04 3D UI Capture">
        {props.enableSfx && (
          <Audio src={staticFile("sfx/camera_shutter.wav")} volume={props.sfxVolume} />
        )}
        <UiShowcaseScene
          palette={palette}
          springConfig={springConfig}
          imageFile={props.uiImage}
          caption={props.uiCaption}
          isPortrait={isPortrait}
        />
      </Sequence>

      <Sequence from={345} durationInFrames={90} name="05 Metric KPI">
        {props.enableSfx && (
          <Audio src={staticFile(`sfx/${props.transitionSfx}`)} volume={props.sfxVolume} />
        )}
        <MetricScene
          palette={palette}
          springConfig={springConfig}
          targetNumber={props.beat2Number}
          suffix={props.beat2Suffix}
          label={props.beat2Label}
          isPortrait={isPortrait}
        />
      </Sequence>

      <Sequence from={435} durationInFrames={75} name="06 CTA">
        {props.enableSfx && (
          <Audio
            src={staticFile("sfx/code_success_chime.wav")}
            volume={props.sfxVolume}
          />
        )}
        <CtaScene
          palette={palette}
          springConfig={springConfig}
          keyword={props.ctaKeyword}
          subtitle={props.ctaSub}
          isPortrait={isPortrait}
        />
      </Sequence>

      {props.showCaptions && (
        <RtlCaptions
          beats={narrationData.beats}
          palette={palette}
          isPortrait={isPortrait}
        />
      )}
    </AbsoluteFill>
  );
};
