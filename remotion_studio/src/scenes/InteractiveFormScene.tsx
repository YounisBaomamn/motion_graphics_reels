import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CheckCircle2, Circle, Eye, MousePointer2 } from "lucide-react";
import { BrandPalette } from "../brandIdentities";

export const InteractiveFormScene: React.FC<{
  palette: BrandPalette;
  springConfig: { damping: number; stiffness: number; mass: number };
  formTitle: string;
  stickyNoteText: string;
  samplePassword: string;
  checklistLabels: string[];
  isPortrait: boolean;
}> = ({
  palette,
  springConfig,
  formTitle,
  stickyNoteText,
  samplePassword,
  checklistLabels,
  isPortrait,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardEnter = spring({ frame, fps, config: springConfig });
  const stickyEnter = spring({
    frame: Math.max(0, frame - 10),
    fps,
    config: springConfig,
  });

  // Type characters progressively from frame 15 to 60
  const typedCount = Math.floor(
    interpolate(frame, [15, 60], [0, samplePassword.length], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );
  const typedText = samplePassword.slice(0, typedCount);
  const showPassword = frame >= 66;
  const displayedValue = showPassword ? typedText : "•".repeat(typedText.length);

  // Cursor moves toward eye icon around frame 58..66
  const cursorX = interpolate(frame, [20, 62], [180, -320], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cursorY = interpolate(frame, [20, 62], [110, -28], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const isDark = palette.name === "satr_teal_gold" || palette.name === "espresso_luxury";
  const cardBg = isDark ? palette.surface : "#FFFFFF";
  const cardText = palette.name === "satr_teal_gold" ? "#182026" : palette.textPrimary;

  return (
    <AbsoluteFill
      style={{
        justifyContent: "center",
        alignItems: "center",
        padding: isPortrait ? "0 54px" : "0 140px",
        direction: "rtl",
      }}
    >
      <div style={{ position: "relative", width: "100%", maxWidth: isPortrait ? 840 : 940 }}>
        {/* Angled Sticky Note Callout */}
        <div
          style={{
            position: "absolute",
            top: -54,
            left: 24,
            backgroundColor: "#FEF08A",
            color: "#1E293B",
            padding: "14px 26px",
            borderRadius: 14,
            boxShadow: "0 14px 28px rgba(0,0,0,0.16)",
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: 28,
            zIndex: 20,
            opacity: stickyEnter,
            transform: `rotate(-3.5deg) scale(${interpolate(stickyEnter, [0, 1], [0.7, 1])})`,
          }}
        >
          {stickyNoteText}
        </div>

        {/* Form Card */}
        <div
          style={{
            backgroundColor: cardBg,
            borderRadius: palette.cornerRadius + 6,
            border: `2px solid ${palette.border}`,
            boxShadow: "0 26px 65px rgba(0,0,0,0.12)",
            padding: isPortrait ? "54px 42px" : "48px 56px",
            opacity: cardEnter,
            transform: `translateY(${interpolate(cardEnter, [0, 1], [40, 0])}px)`,
          }}
        >
          <div
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: isPortrait ? 44 : 46,
              color: cardText,
              marginBottom: 28,
            }}
          >
            {formTitle}
          </div>

          {/* Password Field */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              borderRadius: 18,
              border: `2.5px solid ${palette.accentPrimary}`,
              backgroundColor: palette.surfaceMuted,
              padding: "18px 24px",
              marginBottom: 26,
            }}
          >
            <span
              style={{
                fontFamily: "monospace",
                fontWeight: 700,
                fontSize: 32,
                color: cardText,
                direction: "ltr",
                minHeight: 38,
              }}
            >
              {displayedValue || " "}
            </span>
            <Eye size={30} color={showPassword ? palette.accentPrimary : palette.textMuted} />
          </div>

          {/* Live Checklist */}
          <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
            {checklistLabels.map((label, idx) => {
              const unlockFrame = 24 + idx * 11;
              const isMet = frame >= unlockFrame;
              return (
                <div
                  key={idx}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    gap: 14,
                    fontFamily: "CairoArabic, sans-serif",
                    fontWeight: 700,
                    fontSize: isPortrait ? 28 : 30,
                    color: isMet ? palette.success : palette.textMuted,
                  }}
                >
                  {isMet ? (
                    <CheckCircle2 size={28} color={palette.success} />
                  ) : (
                    <Circle size={28} color={palette.textMuted} />
                  )}
                  <span>{label}</span>
                </div>
              );
            })}
          </div>
        </div>

        {/* Animated Cursor */}
        <div
          style={{
            position: "absolute",
            right: "50%",
            top: "44%",
            zIndex: 30,
            transform: `translate(${cursorX}px, ${cursorY}px)`,
            pointerEvents: "none",
          }}
        >
          <MousePointer2 size={42} color="#111827" fill="#FFFFFF" />
        </div>
      </div>
    </AbsoluteFill>
  );
};
