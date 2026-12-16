import React, { useEffect, useState } from "react";
import { Lottie, LottieAnimationData } from "@remotion/lottie";
import {
  AbsoluteFill,
  continueRender,
  delayRender,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { BrandPalette } from "./brandIdentities";

export const LottieShowcaseScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  lottieFile: string;
  caption: string;
  isPortrait: boolean;
}> = ({ palette, springConfig, lottieFile, caption, isPortrait }) => {
  const [handle] = useState(() => delayRender("Loading Lottie JSON"));
  const [animationData, setAnimationData] =
    useState<LottieAnimationData | null>(null);

  useEffect(() => {
    fetch(staticFile(`lottie/${lottieFile}`))
      .then((res) => res.json())
      .then((json) => {
        setAnimationData(json as LottieAnimationData);
        continueRender(handle);
      })
      .catch((err) => {
        console.error("Failed to load Lottie JSON:", err);
        continueRender(handle);
      });
  }, [handle, lottieFile]);

  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: springConfig });

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 60px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div
        style={{
          fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
          fontWeight: 700,
          fontSize: isPortrait ? 52 : 58,
          color: palette.textPrimary,
          marginBottom: 28,
          textAlign: "center",
          opacity: enter,
          transform: `translateY(${interpolate(enter, [0, 1], [24, 0])}px)`,
        }}
      >
        {caption}
      </div>

      {animationData && (
        <div
          style={{
            width: isPortrait ? 680 : 620,
            height: isPortrait ? 680 : 620,
            transform: `scale(${interpolate(enter, [0, 1], [0.85, 1])})`,
            opacity: enter,
          }}
        >
          <Lottie animationData={animationData} />
        </div>
      )}
    </AbsoluteFill>
  );
};
