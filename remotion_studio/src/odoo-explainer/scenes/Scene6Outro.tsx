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
import { ODOO_SERIES_ASSETS } from "../../odoo-series/assetRegistry";
import { SPRING_SMOOTH, SPRING_SNAPPY } from "../../odoo-series/moduleThemes";
import {
  EXPLAINER_COLORS,
  EXPLAINER_FONTS,
  MixedRtlText,
  SvgIcon,
} from "../components/ExplainerHelpers";

export interface Scene6OutroProps {
  brandHandle: string;
  brandTitle: string;
}

const POLL_OPTIONS = ["المحاسبة", "المخازن", "الموظفين"] as const;

export const Scene6Outro: React.FC<Scene6OutroProps> = ({
  brandHandle,
  brandTitle,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerEnter = spring({
    frame,
    fps,
    config: SPRING_SMOOTH,
  });

  const cardEnter = spring({
    frame: Math.max(0, frame - 10),
    fps,
    config: { damping: 14, stiffness: 130, mass: 0.9 },
  });

  const pollEnter = spring({
    frame: Math.max(0, frame - 28),
    fps,
    config: SPRING_SNAPPY,
  });

  const iconFloat = Math.sin(frame * 0.12) * 4;

  return (
    <AbsoluteFill>
      <div
        dir="rtl"
        style={{
          position: "absolute",
          top: 170,
          left: 56,
          right: 56,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 28,
        }}
      >
        {/* Top Icon + Evergreen Summary */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 16,
            transform: `translateY(${interpolate(headerEnter, [0, 1], [22, 0])}px)`,
            opacity: interpolate(headerEnter, [0, 0.4, 1], [0, 1, 1]),
          }}
        >
          <div
            style={{
              width: 78,
              height: 78,
              borderRadius: 24,
              backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
              border: `2px solid ${EXPLAINER_COLORS.odooPurple}33`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <SvgIcon name="odoo" size={46} />
          </div>

          <div
            style={{
              fontFamily: EXPLAINER_FONTS.headline,
              fontSize: 44,
              fontWeight: 900,
              color: EXPLAINER_COLORS.textPrimary,
              textAlign: "center",
            }}
          >
            <MixedRtlText text="هذي Odoo بكل بساطة!" />
          </div>
        </div>

        {/* Brand Identity Card */}
        <div
          style={{
            width: "100%",
            maxWidth: 820,
            padding: "28px 32px",
            borderRadius: 30,
            backgroundColor: EXPLAINER_COLORS.cardBg,
            border: `1.5px solid ${EXPLAINER_COLORS.cardBorder}`,
            boxShadow: EXPLAINER_COLORS.cardShadow,
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            gap: 20,
            transform: `translateY(${interpolate(
              cardEnter,
              [0, 1],
              [26, 0]
            )}px) scale(${interpolate(cardEnter, [0, 1], [0.95, 1])})`,
            opacity: interpolate(cardEnter, [0, 0.4, 1], [0, 1, 1]),
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 18 }}>
            <Img
              src={staticFile(ODOO_SERIES_ASSETS.images.avatar)}
              style={{
                width: 84,
                height: 84,
                borderRadius: "50%",
                objectFit: "cover",
                border: `3px solid ${EXPLAINER_COLORS.odooPurple}`,
              }}
            />
            <div>
              <div
                dir="ltr"
                style={{
                  fontFamily: EXPLAINER_FONTS.latin,
                  fontSize: 30,
                  fontWeight: 800,
                  color: EXPLAINER_COLORS.textPrimary,
                  textAlign: "right",
                }}
              >
                {brandHandle}
              </div>
              <div
                style={{
                  fontSize: 22,
                  fontWeight: 700,
                  color: EXPLAINER_COLORS.odooPurple,
                  marginTop: 4,
                }}
              >
                {brandTitle}
              </div>
            </div>
          </div>

          {/* Animated Bookmark & Share Vector Micro-Icons */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 12,
              transform: `translateY(${iconFloat}px)`,
            }}
          >
            <div
              style={{
                padding: "10px 18px",
                borderRadius: 16,
                backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
                color: EXPLAINER_COLORS.odooPurple,
                fontSize: 20,
                fontWeight: 800,
                display: "flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
                <path
                  d="M19 21L12 16L5 21V5C5 4.46957 5.21071 3.96086 5.58579 3.58579C5.96086 3.21071 6.46957 3 7 3H17C17.5304 3 18.0391 3.21071 18.4142 3.58579C18.7893 3.96086 19 4.46957 19 5V21Z"
                  stroke="#714B67"
                  strokeWidth="2.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <span>احفظ</span>
            </div>
            <div
              style={{
                padding: "10px 18px",
                borderRadius: 16,
                backgroundColor: EXPLAINER_COLORS.odooTealSoft,
                color: EXPLAINER_COLORS.odooTeal,
                fontSize: 20,
                fontWeight: 800,
                display: "flex",
                alignItems: "center",
                gap: 8,
              }}
            >
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
                <path
                  d="M22 2L11 13M22 2L15 22L11 13M22 2L2 9L11 13"
                  stroke="#017E84"
                  strokeWidth="2.2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
              <span>شارك</span>
            </div>
          </div>
        </div>

        {/* Engagement Question Card */}
        <div
          style={{
            width: "100%",
            maxWidth: 820,
            padding: "28px 32px",
            borderRadius: 28,
            backgroundColor: EXPLAINER_COLORS.cardBg,
            border: `2px solid ${EXPLAINER_COLORS.odooPurple}33`,
            boxShadow: "0 18px 40px rgba(113, 75, 103, 0.10)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 20,
            transform: `translateY(${interpolate(
              pollEnter,
              [0, 1],
              [22, 0]
            )}px)`,
            opacity: interpolate(pollEnter, [0, 0.4, 1], [0, 1, 1]),
          }}
        >
          <div
            style={{
              fontFamily: EXPLAINER_FONTS.headline,
              fontSize: 32,
              fontWeight: 900,
              color: EXPLAINER_COLORS.textPrimary,
              textAlign: "center",
            }}
          >
            وش أكثر قسم متعبك في شغلك؟
          </div>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              gap: 14,
              flexWrap: "wrap",
            }}
          >
            {POLL_OPTIONS.map((opt, idx) => {
              const optPop = spring({
                frame: Math.max(0, frame - (38 + idx * 8)),
                fps,
                config: SPRING_SNAPPY,
              });
              return (
                <div
                  key={opt}
                  style={{
                    padding: "12px 28px",
                    borderRadius: 999,
                    backgroundColor: EXPLAINER_COLORS.odooPurpleSoft,
                    border: `1.5px solid ${EXPLAINER_COLORS.odooPurple}55`,
                    color: EXPLAINER_COLORS.odooPurple,
                    fontSize: 25,
                    fontWeight: 800,
                    transform: `scale(${interpolate(optPop, [0, 1], [0.85, 1])})`,
                    opacity: interpolate(optPop, [0, 0.4, 1], [0, 1, 1]),
                  }}
                >
                  {opt}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
