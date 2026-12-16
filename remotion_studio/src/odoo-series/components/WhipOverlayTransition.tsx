import React from "react";
import { AbsoluteFill, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from "remotion";

export interface WhipOverlayTransitionProps {
  /** Path from ODOO_SERIES_ASSETS.overlays */
  overlaySrc: string;
  /** Duration of the whip & overlay burst in frames (default 14) */
  durationInFrames?: number;
  /** Direction of whip: 'left' | 'right' */
  direction?: "left" | "right";
}

/**
 * Real layered transition overlay:
 * Combines a fast camera whip/zoom-blur flash with a real transition overlay video
 * rendered via <OffthreadVideo> using mixBlendMode: 'screen'.
 */
export const WhipOverlayTransition: React.FC<WhipOverlayTransitionProps> = ({
  overlaySrc,
  durationInFrames = 14,
  direction = "left",
}) => {
  const frame = useCurrentFrame();
  const mid = durationInFrames / 2;

  const intensity = interpolate(
    frame,
    [0, mid, durationInFrames],
    [0, 1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );

  const dirSign = direction === "left" ? -1 : 1;
  const whipX = interpolate(frame, [0, mid, durationInFrames], [0, dirSign * 42, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const zoomScale = interpolate(frame, [0, mid, durationInFrames], [1, 1.08, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const blurPx = interpolate(frame, [0, mid, durationInFrames], [0, 14, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        zIndex: 90,
        transform: `translateX(${whipX}px) scale(${zoomScale})`,
        filter: blurPx > 0.2 ? `blur(${blurPx}px)` : undefined,
      }}
    >
      {/* Subtle bright light-flash peak at the cut frame */}
      <AbsoluteFill
        style={{
          background:
            "radial-gradient(circle at 50% 50%, rgba(255,255,255,0.35), rgba(1, 126, 132, 0.10) 60%, transparent 100%)",
          opacity: intensity * 0.65,
        }}
      />

      {/* Real transition overlay video from media_library */}
      <AbsoluteFill
        style={{
          mixBlendMode: "screen",
          opacity: interpolate(intensity, [0, 1], [0.15, 0.85]),
        }}
      >
        <OffthreadVideo
          src={overlaySrc.startsWith("/") || overlaySrc.startsWith("http") ? overlaySrc : staticFile(overlaySrc)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
