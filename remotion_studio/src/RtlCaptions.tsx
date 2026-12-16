import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { BrandPalette } from "./brandIdentities";

export interface WordTiming {
  text: string;
  startMs: number;
  endMs: number;
}

export interface CaptionBeat {
  startMs: number;
  endMs: number;
  words: WordTiming[];
}

export interface NarrationData {
  audioFile: string;
  durationSeconds: number;
  beats: CaptionBeat[];
}

export const RtlCaptions: React.FC<{
  beats: CaptionBeat[];
  palette: BrandPalette;
  isPortrait: boolean;
}> = ({ beats, palette, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  const activeBeat = beats.find(
    (b) => currentMs >= b.startMs && currentMs <= b.endMs + 250
  );

  if (!activeBeat) {
    return null;
  }

  const beatEnterFrame = Math.floor((activeBeat.startMs / 1000) * fps);
  const enterProg = spring({
    frame: Math.max(0, frame - beatEnterFrame),
    fps,
    config: { damping: 18, stiffness: 220, mass: 0.6 },
  });

  return (
    <div
      style={{
        position: "absolute",
        bottom: isPortrait ? 210 : 76,
        left: 48,
        right: 48,
        display: "flex",
        justifyContent: "center",
        alignItems: "center",
        direction: "rtl",
        opacity: enterProg,
        transform: `translateY(${interpolate(enterProg, [0, 1], [18, 0])}px)`,
      }}
    >
      <div
        style={{
          display: "flex",
          flexDirection: "row",
          flexWrap: "wrap",
          justifyContent: "center",
          gap: "10px 14px",
          padding: "14px 28px",
          borderRadius: 22,
          backgroundColor: "rgba(30, 35, 42, 0.88)",
          backdropFilter: "blur(8px)",
          boxShadow: "0 12px 30px rgba(0, 0, 0, 0.22)",
        }}
      >
        {activeBeat.words.map((word, idx) => {
          const isActive = currentMs >= word.startMs && currentMs <= word.endMs + 80;
          const isSpoken = currentMs > word.endMs + 80;

          return (
            <span
              key={`${word.startMs}-${idx}`}
              style={{
                fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                fontWeight: 700,
                fontSize: isPortrait ? 44 : 40,
                lineHeight: 1.25,
                padding: "4px 14px",
                borderRadius: 12,
                backgroundColor: isActive ? palette.accentPrimary : "transparent",
                color: isActive ? "#FFFFFF" : isSpoken ? "#E5E7EB" : "#9CA3AF",
                transform: isActive ? "scale(1.06)" : "scale(1)",
              }}
            >
              {word.text}
            </span>
          );
        })}
      </div>
    </div>
  );
};
