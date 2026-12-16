import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GLOBAL_TOKENS, MODULE_THEMES, ModuleKey } from "../moduleThemes";

export interface KineticHeadlineProps {
  /** Supports `[keyword]` bracket syntax to wrap hero keyword in Figma Bounding Box + sheen sweep */
  text: string;
  moduleKey: ModuleKey;
  fontSize?: number;
  top?: number;
  emphasisMode?: string;
  /** Scene duration in frames to trigger kinetic 6-frame exit blur-out */
  sceneDuration?: number;
}

export const KineticHeadline: React.FC<KineticHeadlineProps> = ({
  text,
  moduleKey,
  fontSize = 52,
  top = 172,
  sceneDuration,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const theme = MODULE_THEMES[moduleKey];

  // Parse [hero keyword]
  const match = text.match(/^(.*?)\[(.*?)\](.*)$/);
  const beforeWords = (match ? match[1] : text)
    .trim()
    .split(/\s+/)
    .filter(Boolean);
  const heroKeyword = match ? match[2].trim() : null;
  const afterWords = (match ? match[3] : "")
    .trim()
    .split(/\s+/)
    .filter(Boolean);

  type Token = { text: string; isHero: boolean; index: number };
  const tokens: Token[] = [];
  let idx = 0;
  for (const w of beforeWords) {
    tokens.push({ text: w, isHero: false, index: idx++ });
  }
  const heroIndex = idx;
  if (heroKeyword) {
    tokens.push({ text: heroKeyword, isHero: true, index: idx++ });
  }
  for (const w of afterWords) {
    tokens.push({ text: w, isHero: false, index: idx++ });
  }

  // Kinetic Exit (last 6 frames of scene)
  const exitStart = sceneDuration ? sceneDuration - 8 : null;
  const exitProgress =
    exitStart !== null
      ? interpolate(frame, [exitStart, exitStart + 6], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;
  const exitOpacity = interpolate(exitProgress, [0, 1], [1, 0]);
  const exitY = interpolate(exitProgress, [0, 1], [0, -26]);
  const exitScale = interpolate(exitProgress, [0, 1], [1, 0.94]);
  const exitBlur = interpolate(exitProgress, [0, 1], [0, 9]);

  // Hero keyword VFX triggers 5 frames after hero word lands
  const heroTriggerFrame = heroIndex * 3 + 5;
  const boxPop = spring({
    frame: Math.max(0, frame - heroTriggerFrame),
    fps,
    config: { mass: 0.65, damping: 12, stiffness: 190 },
  });

  // Diagonal metallic/light sheen sweep across hero keyword
  const sheenPos = interpolate(
    frame,
    [heroTriggerFrame + 2, heroTriggerFrame + 24],
    [-120, 220],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Subtle micro-glow pulse
  const glowPulse =
    frame >= heroTriggerFrame
      ? 0.55 + 0.45 * Math.sin((frame - heroTriggerFrame) * 0.16)
      : 0;

  const handleSize = 10;
  const handleOffset = -(handleSize / 2) - 1;
  const cornerPositions: Array<React.CSSProperties> = [
    { top: handleOffset, left: handleOffset },
    { top: handleOffset, right: handleOffset },
    { bottom: handleOffset, left: handleOffset },
    { bottom: handleOffset, right: handleOffset },
  ];

  return (
    <div
      dir="rtl"
      style={{
        position: "absolute",
        top,
        left: 54,
        right: 54,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        alignItems: "center",
        gap: "12px 14px",
        textAlign: "center",
        fontFamily: GLOBAL_TOKENS.fontFamily,
        fontSize,
        fontWeight: 800,
        lineHeight: 1.38,
        color: GLOBAL_TOKENS.textPrimary,
        opacity: exitOpacity,
        transform: `translateY(${exitY}px) scale(${exitScale})`,
        filter: exitBlur > 0.1 ? `blur(${exitBlur}px)` : undefined,
        zIndex: 25,
      }}
    >
      {tokens.map((token) => {
        const wordDelay = token.index * 3;
        const wordSpring = spring({
          frame: Math.max(0, frame - wordDelay),
          fps,
          config: { mass: 0.65, damping: 12, stiffness: 190 },
        });

        const translateY = interpolate(wordSpring, [0, 1], [65, 0]);
        const rotateX = interpolate(wordSpring, [0, 1], [38, 0]);
        const scale = interpolate(wordSpring, [0, 0.7, 1], [1.16, 1.03, 1]);
        const blur = interpolate(wordSpring, [0, 0.75, 1], [10, 1.5, 0]);
        const opacity = interpolate(wordSpring, [0, 0.3, 1], [0, 1, 1]);

        if (!token.isHero) {
          return (
            <span
              key={`${token.index}-${token.text}`}
              style={{
                display: "inline-block",
                transform: `perspective(900px) translateY(${translateY}px) rotateX(${rotateX}deg) scale(${scale})`,
                filter: blur > 0.2 ? `blur(${blur}px)` : undefined,
                opacity,
              }}
            >
              {token.text}
            </span>
          );
        }

        return (
          <span
            key={`${token.index}-${token.text}`}
            style={{
              position: "relative",
              display: "inline-block",
              padding: "4px 20px 8px",
              color: theme.accent,
              backgroundColor: theme.softBg,
              border: `2.5px solid ${theme.accent}`,
              borderRadius: 8,
              overflow: "visible",
              transform: `perspective(900px) translateY(${translateY}px) rotateX(${rotateX}deg) scale(${scale})`,
              filter: blur > 0.2 ? `blur(${blur}px)` : undefined,
              opacity,
              boxShadow: `0 10px 28px rgba(113, 75, 103, ${0.14 + glowPulse * 0.14})`,
              textShadow: `0 2px 14px rgba(1, 126, 132, ${glowPulse * 0.22})`,
            }}
          >
            {/* Diagonal metallic/light sheen sweep clipped inside */}
            <span
              style={{
                position: "absolute",
                inset: 0,
                borderRadius: 6,
                overflow: "hidden",
                pointerEvents: "none",
              }}
            >
              <span
                style={{
                  position: "absolute",
                  top: -20,
                  bottom: -20,
                  left: `${sheenPos}%`,
                  width: 54,
                  background:
                    "linear-gradient(110deg, transparent 0%, rgba(255,255,255,0.75) 50%, transparent 100%)",
                  transform: "skewX(-22deg)",
                }}
              />
            </span>

            <span style={{ position: "relative", zIndex: 1 }}>{token.text}</span>

            {/* Figma Bounding Box Corner Handles */}
            {cornerPositions.map((pos, cIdx) => (
              <span
                key={cIdx}
                style={{
                  position: "absolute",
                  width: handleSize,
                  height: handleSize,
                  backgroundColor: "#FFFFFF",
                  border: `2.5px solid ${theme.secondary}`,
                  borderRadius: 2,
                  transform: `scale(${boxPop})`,
                  zIndex: 2,
                  ...pos,
                }}
              />
            ))}
          </span>
        );
      })}
    </div>
  );
};
