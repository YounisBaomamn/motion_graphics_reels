import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { ODOO_PALETTE } from "./theme";

export interface AnimatedCursorProps {
  fromX: number;
  fromY: number;
  toX: number;
  toY: number;
  moveStartFrame: number;
  clickFrame: number;
  enterFrame?: number;
  exitFrame?: number;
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
  rippleColor = ODOO_PALETTE.purple,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (frame < enterFrame || (exitFrame !== undefined && frame > exitFrame)) {
    return null;
  }

  const moveProgress = spring({
    frame: frame - moveStartFrame,
    fps,
    config: { damping: 20, stiffness: 135, mass: 0.9 },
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

  // Click press scale-down (presses at clickFrame, rebounds cleanly)
  const pressScale = interpolate(
    frame,
    [clickFrame - 3, clickFrame, clickFrame + 4, clickFrame + 10],
    [1, 0.78, 0.94, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  // Expanding ripple ring at clickFrame
  const rippleDuration = 22;
  const rippleActive =
    frame >= clickFrame && frame <= clickFrame + rippleDuration;
  const rippleProgress = interpolate(
    frame,
    [clickFrame, clickFrame + rippleDuration],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const rippleScale = interpolate(rippleProgress, [0, 1], [0.25, 2.6]);
  const rippleOpacity = interpolate(rippleProgress, [0, 0.2, 1], [0.85, 0.65, 0]);

  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        top: 0,
        width: "100%",
        height: "100%",
        pointerEvents: "none",
        zIndex: 50,
        opacity,
      }}
    >
      {rippleActive && (
        <div
          style={{
            position: "absolute",
            left: toX,
            top: toY,
            width: 56,
            height: 56,
            borderRadius: "9999px",
            border: `4px solid ${rippleColor}`,
            backgroundColor: `${rippleColor}22`,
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
          transform: `translate(-6px, -4px) scale(${pressScale})`,
          transformOrigin: "6px 4px",
          filter: "drop-shadow(0 8px 14px rgba(17, 24, 39, 0.28))",
        }}
      >
        <svg width="46" height="52" viewBox="0 0 36 42" fill="none">
          <path
            d="M4.5 2.5L31.5 19.5L18.2 22.8L12.5 35.5L4.5 2.5Z"
            fill="#FFFFFF"
            stroke="#111827"
            strokeWidth="2.8"
            strokeLinejoin="round"
          />
        </svg>
      </div>
    </div>
  );
};
