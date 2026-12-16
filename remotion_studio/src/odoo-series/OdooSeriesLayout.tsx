import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ODOO_SERIES_ASSETS } from "./assetRegistry";
import {
  GLOBAL_TOKENS,
  MODULE_THEMES,
  ModuleKey,
  SPRING_SNAPPY,
} from "./moduleThemes";
import { ModuleIcon } from "./components/ModuleIcon";

export interface SeriesCaptionCue {
  start: number;
  end: number;
  text: string;
  highlight?: string;
}

export interface OdooSeriesLayoutProps {
  moduleKey: ModuleKey;
  episodeNumber: string;
  totalEpisodes?: number;
  captions: SeriesCaptionCue[];
  children: React.ReactNode;
}

export const OdooSeriesLayout: React.FC<OdooSeriesLayoutProps> = ({
  moduleKey,
  episodeNumber,
  captions,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const theme = MODULE_THEMES[moduleKey];

  const progressPct = interpolate(
    frame,
    [0, Math.max(1, durationInFrames - 1)],
    [0, 100],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const activeCue = captions.find(
    (cue) => frame >= cue.start && frame <= cue.end
  );

  const renderCaptionText = (cue: SeriesCaptionCue) => {
    if (!cue.highlight || !cue.text.includes(cue.highlight)) {
      return <span>{cue.text}</span>;
    }

    const idx = cue.text.indexOf(cue.highlight);
    const before = cue.text.slice(0, idx);
    const after = cue.text.slice(idx + cue.highlight.length);

    return (
      <>
        <span>{before}</span>
        <span
          style={{
            display: "inline-block",
            padding: "2px 14px 4px",
            margin: "0 4px",
            borderRadius: 12,
            backgroundColor: theme.softBg,
            color: theme.accent,
            fontWeight: 800,
          }}
        >
          {cue.highlight}
        </span>
        <span>{after}</span>
      </>
    );
  };

  const cuePop = activeCue
    ? spring({
        frame: Math.max(0, frame - activeCue.start),
        fps,
        config: SPRING_SNAPPY,
      })
    : 0;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: GLOBAL_TOKENS.canvasBg,
        fontFamily: GLOBAL_TOKENS.fontFamily,
        overflow: "hidden",
      }}
    >
      {/* 1. Fixed 32px Radial Dot Grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `radial-gradient(${GLOBAL_TOKENS.gridDotColor} 1.75px, transparent 1.75px)`,
          backgroundSize: `${GLOBAL_TOKENS.gridSize}px ${GLOBAL_TOKENS.gridSize}px`,
          pointerEvents: "none",
        }}
      />

      {/* Soft Top-Right Radial Glow using Active Module Glow */}
      <div
        style={{
          position: "absolute",
          top: -220,
          right: -180,
          width: 860,
          height: 860,
          borderRadius: "50%",
          background: `radial-gradient(circle, ${theme.glow} 0%, transparent 68%)`,
          pointerEvents: "none",
        }}
      />

      {/* Subtle Ambient Motion Overlay from media_library */}
      <AbsoluteFill
        style={{
          opacity: 0.075,
          mixBlendMode: "multiply",
          pointerEvents: "none",
        }}
      >
        <OffthreadVideo
          src={staticFile(ODOO_SERIES_ASSETS.overlays.ambientMotion)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
      </AbsoluteFill>

      {/* 2. Top Progress Bar (top: 0, height: 6px) */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          backgroundColor: "rgba(15, 23, 42, 0.06)",
          zIndex: 80,
        }}
      >
        <div
          style={{
            width: `${progressPct}%`,
            height: "100%",
            backgroundColor: theme.accent,
            borderTopRightRadius: 4,
            borderBottomRightRadius: 4,
          }}
        />
      </div>

      {/* 3. Top Series Header (top: 72px, horizontal padding: 60px, dir="rtl") */}
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 72,
          left: 0,
          right: 0,
          padding: "0 60px",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          zIndex: 70,
        }}
      >
        {/* Right Pill (First in RTL): Module Icon + Label */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 12,
            padding: "12px 24px",
            borderRadius: 999,
            backgroundColor: GLOBAL_TOKENS.cardBg,
            border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
            boxShadow: "0 8px 24px rgba(15, 23, 42, 0.05)",
          }}
        >
          <ModuleIcon moduleKey={moduleKey} color={theme.accent} size={26} />
          <span
            style={{
              fontSize: 25,
              fontWeight: 700,
              color: GLOBAL_TOKENS.textPrimary,
            }}
          >
            {theme.label}
          </span>
        </div>

        {/* Left Pill (Second in RTL): Episode Badge */}
        <div
          dir="ltr"
          style={{
            padding: "12px 26px",
            borderRadius: 999,
            backgroundColor: theme.softBg,
            border: `1.5px solid ${theme.accent}33`,
            color: theme.accent,
            fontSize: 27,
            fontWeight: 800,
            letterSpacing: 0.5,
            boxShadow: `0 8px 24px ${theme.glow}`,
          }}
        >
          #{episodeNumber}
        </div>
      </div>

      {/* Center Stage (Episode Scenes) */}
      <AbsoluteFill>{children}</AbsoluteFill>

      {/* 4. Bottom Smart Caption Pill (bottom: 130px) */}
      {activeCue && (
        <div
          dir="rtl"
          style={{
            position: "absolute",
            bottom: 130,
            left: 56,
            right: 56,
            display: "flex",
            justifyContent: "center",
            pointerEvents: "none",
            zIndex: 75,
          }}
        >
          <div
            style={{
              maxWidth: 940,
              padding: "20px 34px",
              borderRadius: 24,
              backgroundColor: GLOBAL_TOKENS.cardBg,
              border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
              boxShadow: "0 18px 44px rgba(15, 23, 42, 0.10)",
              color: GLOBAL_TOKENS.textPrimary,
              fontSize: 36,
              fontWeight: 700,
              lineHeight: 1.45,
              textAlign: "center",
              transform: `translateY(${interpolate(cuePop, [0, 1], [14, 0])}px) scale(${interpolate(cuePop, [0, 1], [0.96, 1])})`,
              opacity: interpolate(cuePop, [0, 0.35, 1], [0, 1, 1]),
            }}
          >
            {renderCaptionText(activeCue)}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
