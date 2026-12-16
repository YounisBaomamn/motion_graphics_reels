import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { Server, ShieldAlert, ShieldCheck, User } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export const PolarityFlowScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  stepNumber: string;
  problemTitle: string;
  problemDesc: string;
  solutionTitle: string;
  solutionDesc: string;
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  stepNumber,
  problemTitle,
  problemDesc,
  solutionTitle,
  solutionDesc,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const flipFrame = Math.floor(durationInFrames * 0.5);
  const flipProgress = interpolate(frame, [flipFrame - 8, flipFrame + 8], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const isSolution = frame >= flipFrame;

  const enter = spring({ frame, fps, config: springConfig });
  const solEnter = spring({
    frame: Math.max(0, frame - flipFrame),
    fps,
    config: springConfig,
  });

  // Animated packet traveling from Client to Server
  const packetLoop = (frame % 36) / 36;
  const packetX = interpolate(packetLoop, [0, 1], [-120, 120]);

  const bgColor = isSolution ? "#F8FAFC" : "#111317";
  const textColor = isSolution ? "#0F172A" : "#F8FAFC";
  const accentColor = isSolution ? palette.success : "#F97316";
  const cardBg = isSolution ? "#FFFFFF" : "#1B1F27";
  const borderColor = isSolution ? "#E2E8F0" : "#2D333F";

  return (
    <AbsoluteFill
      style={{
        backgroundColor: bgColor,
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 56px" : "0 140px",
        direction: "rtl",
      }}
    >
      {/* Badge + Title */}
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          marginBottom: 38,
          opacity: isSolution ? solEnter : enter,
          transform: `translateY(${interpolate(isSolution ? solEnter : enter, [0, 1], [24, 0])}px)`,
        }}
      >
        <div
          style={{
            width: 56,
            height: 56,
            borderRadius: 14,
            backgroundColor: accentColor,
            color: "#FFFFFF",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: "monospace",
            fontWeight: 800,
            fontSize: 30,
          }}
        >
          {stepNumber}
        </div>
        <div
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: isPortrait ? 48 : 54,
            color: textColor,
          }}
        >
          {isSolution ? solutionTitle : problemTitle}
        </div>
      </div>

      {/* Flow Diagram Card */}
      <div
        style={{
          width: "100%",
          maxWidth: isPortrait ? 900 : 1140,
          backgroundColor: cardBg,
          borderRadius: palette.cornerRadius + 4,
          border: `2px solid ${borderColor}`,
          boxShadow: "0 24px 60px rgba(0,0,0,0.2)",
          padding: isPortrait ? "56px 36px" : "52px 64px",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 36,
          transform: `scale(${interpolate(flipProgress, [0, 0.5, 1], [1, 0.96, 1])})`,
        }}
      >
        <div
          style={{
            width: "100%",
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            direction: "ltr",
          }}
        >
          {/* Node 1: Client */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              padding: "24px 32px",
              borderRadius: 20,
              backgroundColor: isSolution ? "#F1F5F9" : "#252A34",
            }}
          >
            <User size={46} color={textColor} />
            <span style={{ fontFamily: "monospace", fontSize: 22, color: textColor }}>Client</span>
          </div>

          {/* Animated Connection + Packet */}
          <div
            style={{
              position: "relative",
              flex: 1,
              height: 4,
              margin: "0 20px",
              borderBottom: `4px dashed ${accentColor}`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <div
              style={{
                padding: "6px 16px",
                borderRadius: 999,
                backgroundColor: accentColor,
                color: "#FFFFFF",
                fontFamily: "monospace",
                fontWeight: 700,
                fontSize: 18,
                transform: `translateX(${packetX}px)`,
              }}
            >
              {isSolution ? "SAFE" : "REQ"}
            </div>
          </div>

          {/* Node 2: Server / Vault */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 12,
              padding: "24px 32px",
              borderRadius: 20,
              backgroundColor: isSolution ? "#ECFDF5" : "#2D1C17",
              border: `2px solid ${accentColor}`,
            }}
          >
            {isSolution ? (
              <ShieldCheck size={46} color={accentColor} />
            ) : (
              <Server size={46} color={accentColor} />
            )}
            <span style={{ fontFamily: "monospace", fontSize: 22, color: textColor }}>
              {isSolution ? "Vault" : "Server"}
            </span>
          </div>
        </div>

        {/* Status Message */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            fontFamily: "CairoArabic, sans-serif",
            fontWeight: 700,
            fontSize: isPortrait ? 30 : 32,
            color: accentColor,
          }}
        >
          {!isSolution && <ShieldAlert size={32} color={accentColor} />}
          <span>{isSolution ? solutionDesc : problemDesc}</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
