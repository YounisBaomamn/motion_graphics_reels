import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { MODULE_THEMES, ModuleKey, SPRING_CURSOR } from "../moduleThemes";

export interface AnimatedCursorProps {
  fromX: number;
  fromY: number;
  toX: number;
  toY: number;
  moveStartFrame: number;
  clickFrame: number;
  enterFrame?: number;
  exitFrame?: number;
  moduleKey?: ModuleKey;
  rippleColor?: string;
}

export const AnimatedCursor: React.FC<AnimatedCursorProps> = ({
  fromX,
  fromY,
  toX,
  toY,
  moveStartFrame,
  clickFrame,
  enterFrame = Math.max(0, moveStartFrame - 8),
  exitFrame,
  moduleKey = "sales",
  rippleColor,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (frame < enterFrame || (exitFrame !== undefined && frame > exitFrame)) {
    return null;
  }

  const accent = rippleColor ?? MODULE_THEMES[moduleKey].secondary;

  const moveProgress = spring({
    frame: Math.max(0, frame - moveStartFrame),
    fps,
    config: SPRING_CURSOR,
  });

  const x = interpolate(moveProgress, [0, 1], [fromX, toX]);
  const y = interpolate(moveProgress, [0, 1], [fromY, toY]);

  const enterOpacity = interpolate(
    frame,
    [enterFrame, enterFrame + 8],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const exitOpacity =
    exitFrame !== undefined
      ? interpolate(frame, [exitFrame - 10, exitFrame], [1, 0], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const opacity = Math.min(enterOpacity, exitOpacity);

  const pressScale = interpolate(
    frame,
    [clickFrame - 3, clickFrame, clickFrame + 4, clickFrame + 10],
    [1, 0.82, 0.95, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const rippleDuration = 22;
  const rippleActive =
    frame >= clickFrame && frame <= clickFrame + rippleDuration;
  const rippleProgress = interpolate(
    frame,
    [clickFrame, clickFrame + rippleDuration],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const rippleScale = interpolate(rippleProgress, [0, 1], [0.25, 2.7]);
  const rippleOpacity = interpolate(
    rippleProgress,
    [0, 0.2, 1],
    [0.85, 0.65, 0]
  );

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: "100%",
        height: "100%",
        pointerEvents: "none",
        zIndex: 60,
        opacity,
      }}
    >
      {rippleActive && (
        <div
          style={{
            position: "absolute",
            left: toX,
            top: toY,
            width: 44,
            height: 44,
            borderRadius: "50%",
            border: `3px solid ${accent}`,
            backgroundColor: `${accent}18`,
            transform: `translate(-50%, -50%) scale(${rippleScale})`,
            opacity: rippleOpacity,
          }}
        />
      )}

      <div
        style={{
          position: "absolute",
          left: x,
          top: y,
          transform: `translate(-4px, -3px) scale(${pressScale})`,
          transformOrigin: "4px 3px",
          filter: "drop-shadow(0 8px 14px rgba(15, 23, 42, 0.22))",
        }}
      >
        <svg width="44" height="44" viewBox="0 0 28 28" fill="none">
          <path
            d="M4.5 3.2L22.6 13.8L14.2 15.9L10.3 23.6L4.5 3.2Z"
            fill="#FFFFFF"
            stroke="#0F172A"
            strokeWidth="2.2"
            strokeLinejoin="round"
          />
        </svg>
      </div>
    </div>
  );
};
