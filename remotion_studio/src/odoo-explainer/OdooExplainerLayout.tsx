import React from "react";
import {
  AbsoluteFill,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { ODOO_SERIES_ASSETS } from "../odoo-series/assetRegistry";
import { SPRING_SNAPPY } from "../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  MixedRtlText,
  SvgIcon,
} from "./components/ExplainerHelpers";
import { EXPLAINER_SCENE_LIST, ExplainerCaptionCue } from "./timeline";

export interface OdooExplainerLayoutProps {
  captions: ExplainerCaptionCue[];
  children: React.ReactNode;
}

export const OdooExplainerLayout: React.FC<OdooExplainerLayoutProps> = ({
  captions,
  children,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const activeCue = captions.find(
    (cue) => frame >= cue.start && frame <= cue.end
  );

  const cuePop = activeCue
    ? spring({
        frame: Math.max(0, frame - activeCue.start),
        fps,
        config: SPRING_SNAPPY,
      })
    : 0;

  const renderCaptionText = (cue: ExplainerCaptionCue) => {
    if (!cue.highlight || !cue.text.includes(cue.highlight)) {
      return <MixedRtlText text={cue.text} />;
    }

    const idx = cue.text.indexOf(cue.highlight);
    const before = cue.text.slice(0, idx);
    const after = cue.text.slice(idx + cue.highlight.length);

    return (
      <>
        <MixedRtlText text={before} />
        <span
          style={{
            display: "inline-block",
            padding: "2px 14px 4px",
            margin: "0 4px",
            borderRadius: 12,
            backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
            color: EXPLAINER_COLORS.odooPurple,
            fontWeight: 800,
          }}
        >
          <MixedRtlText text={cue.highlight} />
        </span>
        <MixedRtlText text={after} />
      </>
    );
  };

  return (
    <AbsoluteFill
      style={{
        backgroundColor: EXPLAINER_COLORS.canvasBg,
        fontFamily: EXPLAINER_FONTS.body,
        overflow: "hidden",
      }}
    >
      {/* 1. Fixed 32px Radial Dot Grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `radial-gradient(${EXPLAINER_COLORS.gridDot} 1.75px, transparent 1.75px)`,
          backgroundSize: "32px 32px",
          pointerEvents: "none",
        }}
      />

      {/* Soft Top-Right Radial Glow (Odoo Purple) */}
      <div
        style={{
          position: "absolute",
          top: -220,
          right: -180,
          width: 860,
          height: 860,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(113, 75, 103, 0.11) 0%, transparent 68%)",
          pointerEvents: "none",
        }}
      />

      {/* Soft Bottom-Left Teal Glow */}
      <div
        style={{
          position: "absolute",
          bottom: 240,
          left: -200,
          width: 720,
          height: 720,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(1, 126, 132, 0.08) 0%, transparent 68%)",
          pointerEvents: "none",
        }}
      />

      {/* Subtle Ambient Motion Overlay */}
      <AbsoluteFill
        style={{
          opacity: 0.075,
          mixBlendMode: "multiply",
          pointerEvents: "none",
        }}
      >
        <OffthreadVideo
          src={staticFile(ODOO_SERIES_ASSETS.overlays.ambientMotion)}
          muted
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
          }}
        />
      </AbsoluteFill>

      {/* 2. Thin 6-Segment Top Progress Bar */}
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 7,
          display: "flex",
          gap: 5,
          padding: "0 8px",
          zIndex: 80,
        }}
      >
        {EXPLAINER_SCENE_LIST.map((scene) => {
          const segProgress = interpolate(
            frame,
            [scene.from, scene.from + scene.duration],
            [0, 100],
            { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
          );
          return (
            <div
              key={scene.id}
              style={{
                flex: scene.duration,
                height: "100%",
                backgroundColor: "rgba(15, 23, 42, 0.08)",
                borderRadius: 4,
                overflow: "hidden",
              }}
            >
              <div
                style={{
                  width: `${segProgress}%`,
                  height: "100%",
                  backgroundColor: EXPLAINER_COLORS.odooPurple,
                  borderRadius: 4,
                }}
              />
            </div>
          );
        })}
      </div>

      {/* 3. Subtle Top Pill (Evergreen: دليل شامل • Odoo ERP) */}
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 64,
          left: 0,
          right: 0,
          display: "flex",
          justifyContent: "center",
          zIndex: 70,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            display: "inline-flex",
            alignItems: "center",
            gap: 12,
            padding: "10px 24px",
            borderRadius: 999,
            backgroundColor: EXPLAINER_COLORS.cardBg,
            border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
            boxShadow: "0 8px 24px rgba(15, 23, 42, 0.05)",
          }}
        >
          <SvgIcon name="odoo" size={26} />
          <span
            style={{
              fontSize: 23,
              fontWeight: 700,
              color: EXPLAINER_COLORS.textPrimary,
            }}
          >
            <MixedRtlText text="دليل شامل • Odoo ERP" />
          </span>
        </div>
      </div>

      {/* Center Stage */}
      <AbsoluteFill>{children}</AbsoluteFill>

      {/* 4. Bottom Kinetic Caption Pill (Dead-Center Horizontal Alignment) */}
      {activeCue && (
        <div
          dir="rtl"
          style={{
            position: "absolute",
            bottom: 260,
            left: 0,
            right: 0,
            padding: "0 60px",
            display: "flex",
            justifyContent: "center",
            alignItems: "center",
            pointerEvents: "none",
            zIndex: 75,
          }}
        >
          <div
            style={{
              margin: "0 auto",
              maxWidth: 920,
              padding: "18px 30px",
              borderRadius: 24,
              backgroundColor: EXPLAINER_COLORS.cardBg,
              border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
              boxShadow: "0 18px 44px rgba(15, 23, 42, 0.10)",
              color: EXPLAINER_COLORS.textPrimary,
              fontSize: 33,
              fontWeight: 700,
              lineHeight: 1.45,
              textAlign: "center",
              transform: `translateY(${interpolate(cuePop, [0, 1], [14, 0])}px) scale(${interpolate(cuePop, [0, 1], [0.96, 1])})`,
              opacity: interpolate(cuePop, [0, 0.35, 1], [0, 1, 1]),
            }}
          >
            {renderCaptionText(activeCue)}
          </div>
        </div>
      )}
    </AbsoluteFill>
  );
};
