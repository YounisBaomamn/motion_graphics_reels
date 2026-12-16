import React from "react";
import {
  AbsoluteFill,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BrandPalette } from "./brandIdentities";

export const UiShowcaseScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  imageFile: string;
  caption: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, imageFile, caption, isPortrait }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({ frame, fps, config: springConfig });
  const rotY = interpolate(frame, [0, 90], [-10, 6], {
    extrapolateRight: "clamp",
  });
  const rotX = interpolate(enter, [0, 1], [16, 4]);
  const scale = interpolate(enter, [0, 1], [0.84, 1]);

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 48px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 52 : 56,
          color: palette.textPrimary,
          marginBottom: 32,
          textAlign: "center",
          opacity: enter,
        }}
      >
        {caption}
      </div>

      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 960 : 1280,
          borderRadius: palette.cornerRadius,
          border: `2px solid ${palette.border}`,
          backgroundColor: "#FFFFFF",
          boxShadow: "0 32px 70px rgba(0, 0, 0, 0.22)",
          overflow: "hidden",
          transform: `perspective(1400px) rotateX(${rotX}deg) rotateY(${rotY}deg) scale(${scale})`,
          opacity: enter,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 10,
            padding: "16px 24px",
            backgroundColor: palette.surfaceMuted,
            borderBottom: `1.5px solid ${palette.border}`,
            direction: "ltr",
          }}
        >
          <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#EF4444" }} />
          <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#F59E0B" }} />
          <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: "#10B981" }} />
        </div>
        <Img
          src={staticFile(`images/${imageFile}`)}
          style={{
            width: "100%",
            height: "auto",
            display: "block",
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
