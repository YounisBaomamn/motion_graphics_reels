import React from "react";
import {
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ODOO_SERIES_ASSETS } from "../assetRegistry";
import {
  GLOBAL_TOKENS,
  MODULE_THEMES,
  ModuleKey,
  SPRING_SMOOTH,
} from "../moduleThemes";
import { ModuleIcon } from "./ModuleIcon";

export interface SeriesOutroSceneProps {
  moduleKey: ModuleKey;
  episodeNumber: string;
  totalEpisodes?: number;
  brandHandle: string;
  brandTitle?: string;
  avatarSrc?: string;
  teaserText?: string;
  /** Deprecated: kept optional for backwards compatibility */
  followClickFrame?: number;
}

export const SeriesOutroScene: React.FC<SeriesOutroSceneProps> = ({
  moduleKey,
  episodeNumber,
  totalEpisodes = 8,
  brandHandle,
  avatarSrc = ODOO_SERIES_ASSETS.images.avatar,
  teaserText,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = MODULE_THEMES[moduleKey];

  const currentEpNum = Math.max(1, parseInt(episodeNumber, 10) || 1);
  const nextEpNum = currentEpNum < totalEpisodes ? currentEpNum + 1 : null;

  const headerEnter = spring({
    frame,
    fps,
    config: SPRING_SMOOTH,
  });

  const teaserEnter = spring({
    frame: Math.max(0, frame - 6),
    fps,
    config: SPRING_SMOOTH,
  });

  // Instagram Follow Card entry
  const cardDelay = 12;
  const cardSpring = spring({
    frame: Math.max(0, frame - cardDelay),
    fps,
    config: { damping: 14, stiffness: 130, mass: 0.9 },
  });

  // Verified badge pops +8 frames after card entry
  const badgePop = spring({
    frame: Math.max(0, frame - (cardDelay + 8)),
    fps,
    config: { damping: 12, stiffness: 220, mass: 0.7 },
  });

  // Choreographed Handle Pill Animation:
  // 1. Pill expands horizontally from center (scaleX: 0 -> 1)
  const pillExpand = spring({
    frame: Math.max(0, frame - (cardDelay + 14)),
    fps,
    config: { damping: 16, stiffness: 160, mass: 0.8 },
  });

  // 2. Instagram SVG icon pops in and slides left
  const iconPop = spring({
    frame: Math.max(0, frame - (cardDelay + 20)),
    fps,
    config: { damping: 13, stiffness: 210, mass: 0.7 },
  });
  const iconSlide = spring({
    frame: Math.max(0, frame - (cardDelay + 28)),
    fps,
    config: { damping: 18, stiffness: 150, mass: 0.85 },
  });

  // 3. Handle text masked reveal + brief blinking cursor that fades out
  const handleReveal = interpolate(
    frame,
    [cardDelay + 30, cardDelay + 54],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const caretBlink =
    frame >= cardDelay + 30 && frame <= cardDelay + 68
      ? Math.floor(frame / 5) % 2 === 0
        ? 1
        : 0.25
      : 0;
  const caretFadeOut = interpolate(
    frame,
    [cardDelay + 58, cardDelay + 70],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const nextPulse = 1 + 0.08 * Math.sin(frame * 0.22);

  return (
    <div
      dir="rtl"
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "flex-start",
        paddingTop: 185,
        paddingLeft: 56,
        paddingRight: 56,
        fontFamily: GLOBAL_TOKENS.fontFamily,
      }}
    >
      {/* Module Icon + Episode Progress Dots */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
          marginBottom: 24,
          transform: `translateY(${interpolate(headerEnter, [0, 1], [20, 0])}px)`,
          opacity: interpolate(headerEnter, [0, 0.4, 1], [0, 1, 1]),
        }}
      >
        <div
          style={{
            width: 72,
            height: 72,
            borderRadius: 22,
            backgroundColor: theme.softBg,
            border: `2px solid ${theme.accent}33`,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            boxShadow: `0 14px 32px ${theme.glow}`,
          }}
        >
          <ModuleIcon moduleKey={moduleKey} color={theme.accent} size={36} />
        </div>

        {/* Episode Progress Dots 01..totalEpisodes */}
        <div
          style={{
            display: "flex",
            flexDirection: "row",
            alignItems: "center",
            gap: 10,
            backgroundColor: GLOBAL_TOKENS.cardBg,
            border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
            borderRadius: 999,
            padding: "10px 20px",
            boxShadow: "0 10px 28px rgba(15, 23, 42, 0.05)",
          }}
        >
          {Array.from({ length: totalEpisodes }).map((_, idx) => {
            const ep = idx + 1;
            const label = String(ep).padStart(2, "0");
            const isPast = ep < currentEpNum;
            const isCurrent = ep === currentEpNum;
            const isNext = ep === nextEpNum;

            return (
              <div
                key={ep}
                style={{
                  width: isCurrent ? 50 : 38,
                  height: 38,
                  borderRadius: 999,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                  fontSize: 16,
                  fontWeight: isCurrent || isNext ? 800 : 600,
                  backgroundColor: isCurrent
                    ? theme.accent
                    : isNext
                      ? theme.secondarySoftBg
                      : isPast
                        ? "rgba(15, 23, 42, 0.08)"
                        : "#F1F5F9",
                  color: isCurrent
                    ? "#FFFFFF"
                    : isNext
                      ? theme.secondary
                      : isPast
                        ? GLOBAL_TOKENS.textPrimary
                        : GLOBAL_TOKENS.textMuted,
                  border: isNext
                    ? `2px solid ${theme.secondary}`
                    : "1px solid transparent",
                  transform: isNext ? `scale(${nextPulse})` : undefined,
                }}
              >
                {label}
              </div>
            );
          })}
        </div>
      </div>

      {/* Teaser Chip for Next Episode */}
      {teaserText && (
        <div
          style={{
            marginBottom: 104,
            padding: "13px 28px",
            borderRadius: 20,
            backgroundColor: theme.softBg,
            border: `1.5px solid ${theme.accent}44`,
            color: GLOBAL_TOKENS.textPrimary,
            fontSize: 27,
            fontWeight: 700,
            textAlign: "center",
            boxShadow: `0 12px 30px ${theme.glow}`,
            transform: `translateY(${interpolate(teaserEnter, [0, 1], [16, 0])}px)`,
            opacity: interpolate(teaserEnter, [0, 0.4, 1], [0, 1, 1]),
          }}
        >
          {teaserText}
        </div>
      )}

      {/* Clean Vertical Instagram Follow Card */}
      <div
        dir="ltr"
        style={{
          position: "relative",
          width: 680,
          backgroundColor: "#FFFFFF",
          borderRadius: 36,
          boxShadow: "0 24px 60px rgba(15, 23, 42, 0.10)",
          border: `1.5px solid ${GLOBAL_TOKENS.cardBorder}`,
          padding: "100px 48px 46px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          marginTop: teaserText ? 0 : 96,
          transform: `translateY(${interpolate(cardSpring, [0, 1], [36, 0])}px) scale(${interpolate(cardSpring, [0, 1], [0.92, 1])})`,
          opacity: interpolate(cardSpring, [0, 0.35, 1], [0, 1, 1]),
        }}
      >
        {/* Overlapping Top Circular Avatar (144x144) */}
        <div
          style={{
            position: "absolute",
            top: -72,
            left: "50%",
            width: 144,
            height: 144,
            transform: "translateX(-50%)",
          }}
        >
          <div
            style={{
              width: "100%",
              height: "100%",
              borderRadius: "50%",
              border: "6px solid #FFFFFF",
              boxShadow: "0 14px 34px rgba(15, 23, 42, 0.16)",
              overflow: "hidden",
              backgroundColor: "#F1F5F9",
            }}
          >
            <Img
              src={staticFile(avatarSrc)}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
              }}
            />
          </div>

          {/* Blue Verified Checkmark Badge (#1D9BF0) */}
          <div
            style={{
              position: "absolute",
              bottom: 2,
              right: 2,
              width: 42,
              height: 42,
              borderRadius: "50%",
              backgroundColor: "#1D9BF0",
              border: "3.5px solid #FFFFFF",
              boxShadow: "0 6px 16px rgba(29, 155, 240, 0.38)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              transform: `scale(${badgePop})`,
              opacity: interpolate(badgePop, [0, 0.3, 1], [0, 1, 1]),
            }}
          >
            <svg width="21" height="21" viewBox="0 0 24 24" fill="none">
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

        {/* Centered LTR Instagram Typography */}
        <div
          style={{
            fontSize: 28,
            fontWeight: 500,
            color: "#1F2937",
            letterSpacing: 0.2,
          }}
        >
          Follow Me On
        </div>
        <div
          style={{
            marginTop: 4,
            fontSize: 50,
            fontWeight: 800,
            color: "#111827",
            letterSpacing: -1,
            lineHeight: 1.15,
          }}
        >
          Instagram
        </div>

        {/* Instagram Gradient Handle Pill */}
        <div
          dir="ltr"
          style={{
            marginTop: 28,
            height: 78,
            padding: "0 32px",
            borderRadius: 999,
            border: "3px solid transparent",
            background:
              "linear-gradient(#FFFFFF, #FFFFFF) padding-box, linear-gradient(90deg, #FEDA75, #FA7E1E, #D62976, #962FBF, #4F5BD5) border-box",
            boxShadow: "0 12px 28px rgba(214, 41, 118, 0.14)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 14,
            transform: `scaleX(${pillExpand})`,
            transformOrigin: "center",
            opacity: interpolate(pillExpand, [0, 0.25, 1], [0, 1, 1]),
          }}
        >
          {/* Colorful Official Instagram SVG Icon */}
          <div
            style={{
              width: 40,
              height: 40,
              borderRadius: 11,
              background:
                "linear-gradient(45deg, #FEDA75 0%, #FA7E1E 25%, #D62976 55%, #962FBF 80%, #4F5BD5 100%)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              flexShrink: 0,
              transform: `scale(${iconPop}) translateX(${interpolate(iconSlide, [0, 1], [48, 0])}px)`,
              opacity: interpolate(iconPop, [0, 0.3, 1], [0, 1, 1]),
            }}
          >
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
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
                r="4.2"
                stroke="#FFFFFF"
                strokeWidth="2.2"
              />
              <circle cx="17.3" cy="6.7" r="1.3" fill="#FFFFFF" />
            </svg>
          </div>

          {/* Masked Handle Reveal + Brief Blinking Caret */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              overflow: "hidden",
              maxWidth: `${handleReveal * 360}px`,
              opacity: interpolate(handleReveal, [0, 0.15, 1], [0, 1, 1]),
            }}
          >
            <span
              style={{
                fontSize: 32,
                fontWeight: 700,
                color: "#111827",
                whiteSpace: "nowrap",
                letterSpacing: -0.3,
              }}
            >
              {brandHandle}
            </span>
          </div>

          {caretFadeOut > 0.02 && (
            <span
              style={{
                width: 3,
                height: 30,
                borderRadius: 2,
                backgroundColor: "#D62976",
                marginLeft: -8,
                opacity: caretBlink * caretFadeOut,
              }}
            />
          )}
        </div>
      </div>
    </div>
  );
};
