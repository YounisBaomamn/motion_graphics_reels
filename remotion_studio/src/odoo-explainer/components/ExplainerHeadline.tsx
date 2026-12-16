import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  MixedRtlText,
} from "./ExplainerHelpers";

export interface ExplainerHeadlineProps {
  /** Supports `[keyword]` bracket syntax for Figma-style bounding box + sheen sweep */
  text: string;
  fontSize?: number;
  top?: number;
  sceneDuration?: number;
  accentColor?: string;
  softBg?: string;
}

export const ExplainerHeadline: React.FC<ExplainerHeadlineProps> = ({
  text,
  fontSize = 50,
  top = 158,
  sceneDuration,
  accentColor = EXPLAINER_COLORS.odooPurple,
  softBg = EXPLAINER_COLORS.odooPurpleSoft,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const rawParts = text.split(/(\[[^\]]+\][؟!.,،]*)/g).filter(Boolean);

  type Token = {
    text: string;
    trailingPunct?: string;
    isHero: boolean;
    index: number;
  };
  const tokens: Token[] = [];
  let idx = 0;
  let firstHeroIndex = -1;
  for (const part of rawParts) {
    const heroMatch = part.match(/^\[([^\]]+)\]([؟!.,،]*)$/);
    if (heroMatch) {
      const inner = heroMatch[1].trim();
      const punct = heroMatch[2] || undefined;
      if (inner) {
        if (firstHeroIndex === -1) firstHeroIndex = idx;
        tokens.push({
          text: inner,
          trailingPunct: punct,
          isHero: true,
          index: idx++,
        });
      }
    } else {
      const words = part.trim().split(/\s+/).filter(Boolean);
      for (const w of words) {
        tokens.push({ text: w, isHero: false, index: idx++ });
      }
    }
  }
  const heroIndex = firstHeroIndex === -1 ? 0 : firstHeroIndex;

  const exitStart = sceneDuration ? sceneDuration - 8 : null;
  const exitProgress =
    exitStart !== null
      ? interpolate(frame, [exitStart, exitStart + 6], [0, 1], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 0;

  const exitOpacity = interpolate(exitProgress, [0, 1], [1, 0]);
  const exitY = interpolate(exitProgress, [0, 1], [0, -24]);
  const exitScale = interpolate(exitProgress, [0, 1], [1, 0.94]);

  const heroTriggerFrame = heroIndex * 3 + 5;
  const boxPop = spring({
    frame: Math.max(0, frame - heroTriggerFrame),
    fps,
    config: { mass: 0.65, damping: 12, stiffness: 190 },
  });

  const sheenPos = interpolate(
    frame,
    [heroTriggerFrame + 2, heroTriggerFrame + 24],
    [-120, 220],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const glowPulse =
    frame >= heroTriggerFrame
      ? 0.55 + 0.45 * Math.sin((frame - heroTriggerFrame) * 0.16)
      : 0;

  const handleSize = 9;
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
        gap: "10px 14px",
        textAlign: "center",
        fontFamily: EXPLAINER_FONTS.headline,
        fontSize,
        fontWeight: 900,
        lineHeight: 1.35,
        color: EXPLAINER_COLORS.textPrimary,
        opacity: exitOpacity,
        transform: `translateY(${exitY}px) scale(${exitScale})`,
        zIndex: 25,
        pointerEvents: "none",
      }}
    >
      {tokens.map((tok) => {
        const wordDelay = tok.index * 3;
        const wordSpring = spring({
          frame: Math.max(0, frame - wordDelay),
          fps,
          config: { mass: 0.7, damping: 14, stiffness: 210 },
        });
        const y = interpolate(wordSpring, [0, 1], [24, 0]);
        const op = interpolate(wordSpring, [0, 0.4, 1], [0, 1, 1]);
        const scale = interpolate(wordSpring, [0, 1], [0.92, 1]);

        if (!tok.isHero) {
          return (
            <span
              key={tok.index}
              style={{
                display: "inline-block",
                transform: `translateY(${y}px) scale(${scale})`,
                opacity: op,
              }}
            >
              <MixedRtlText text={tok.text} />
            </span>
          );
        }

        const boxScale = interpolate(boxPop, [0, 1], [0.9, 1]);
        const boxBorderOp = interpolate(boxPop, [0, 0.5, 1], [0, 0.85, 1]);

        return (
          <span
            key={tok.index}
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: 4,
              transform: `translateY(${y}px) scale(${scale})`,
              opacity: op,
            }}
          >
            <span
              style={{
                position: "relative",
                display: "inline-flex",
                alignItems: "center",
                padding: "2px 18px 6px",
                borderRadius: 16,
                backgroundColor: boxPop > 0.05 ? softBg : "transparent",
                color: accentColor,
                transform: `scale(${boxScale})`,
                boxShadow:
                  boxPop > 0.1
                    ? `0 0 ${18 * glowPulse}px ${accentColor}30`
                    : undefined,
              }}
            >
              <span
                style={{
                  position: "absolute",
                  inset: -2,
                  borderRadius: 16,
                  border: `2px solid ${accentColor}`,
                  opacity: boxBorderOp,
                  pointerEvents: "none",
                }}
              >
                {cornerPositions.map((pos, cIdx) => (
                  <span
                    key={cIdx}
                    style={{
                      position: "absolute",
                      width: handleSize,
                      height: handleSize,
                      borderRadius: 2,
                      backgroundColor: "#FFFFFF",
                      border: `2px solid ${accentColor}`,
                      transform: `scale(${boxPop})`,
                      ...pos,
                    }}
                  />
                ))}
              </span>

              <span
                style={{
                  position: "absolute",
                  inset: 0,
                  borderRadius: 16,
                  overflow: "hidden",
                  pointerEvents: "none",
                }}
              >
                <span
                  style={{
                    position: "absolute",
                    top: 0,
                    bottom: 0,
                    left: `${sheenPos}%`,
                    width: 55,
                    background:
                      "linear-gradient(90deg, transparent, rgba(255,255,255,0.65), transparent)",
                    transform: "skewX(-22deg)",
                  }}
                />
              </span>

              <span style={{ position: "relative", zIndex: 1 }}>
                <MixedRtlText text={tok.text} />
              </span>
            </span>
            {tok.trailingPunct && <span>{tok.trailingPunct}</span>}
          </span>
        );
      })}
    </div>
  );
};
