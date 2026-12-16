import React from "react";
import {
  AbsoluteFill,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import {
  AlertTriangle,
  ArrowDown,
  ArrowRight,
  BatteryCharging,
  Bookmark,
  CheckCircle2,
  Crosshair,
  Loader2,
  Share2,
  ThermometerSnowflake,
  UserPlus,
  XCircle,
  Zap,
} from "lucide-react";
import { z } from "zod";
import { BRAND_IDENTITIES, BrandPalette } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import odoo19NarrationJson from "./odoo19ReactivityNarrationData.json";
import { NarrationData, RtlCaptions } from "./RtlCaptions";

loadArabicFonts();
const odoo19Narration = odoo19NarrationJson as NarrationData;

export const odoo19ReactivitySchema = z.object({
  brand: z
    .enum([
      "odoo_enterprise",
      "younis_editorial",
      "satr_teal_gold",
      "espresso_luxury",
    ])
    .describe("الهوية البصرية"),
  textureOverlay: z
    .enum(["none", "paper-grain", "film-grain", "warm-leak"])
    .describe("خامة التأثير"),
  enableNarration: z.boolean().describe("التعليق الصوتي"),
  showCaptions: z.boolean().describe("الترجمة المتزامنة"),
  enableMusic: z.boolean().describe("موسيقى خلفية"),
  enableSfx: z.boolean().describe("المؤثرات الصوتية"),
  handle: z.string().describe("حساب الإنستغرام"),
});

export type Odoo19ReactivityProps = z.infer<typeof odoo19ReactivitySchema>;

const SPRING_EDITORIAL = { damping: 18, stiffness: 195, mass: 0.82 };
const TRANSITION_FRAMES = 12;

/* Concentric radial floor glow under hero visuals */
const FloorRipple: React.FC<{
  size?: number;
  accent: string;
  border: string;
}> = ({ size = 560, accent, border }) => (
  <div
    style={{
      position: "relative",
      width: size,
      height: size * 0.28,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      pointerEvents: "none",
    }}
  >
    <div
      style={{
        position: "absolute",
        inset: 0,
        borderRadius: "50%",
        background: `radial-gradient(ellipse at center, ${accent}2E 0%, ${accent}10 55%, transparent 75%)`,
      }}
    />
    <div
      style={{
        position: "absolute",
        width: "78%",
        height: "76%",
        borderRadius: "50%",
        border: `2px dashed ${border}`,
      }}
    />
  </div>
);

/* Layered 3D Isometric Tile */
const IsoTile: React.FC<{
  icon?: React.ReactNode;
  label?: string;
  active?: boolean;
  tone?: "purple" | "teal" | "danger" | "neutral";
  size?: number;
  palette: BrandPalette;
  appearDelay?: number;
}> = ({
  icon,
  label,
  active = false,
  tone = "neutral",
  size = 136,
  palette,
  appearDelay = 0,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({
    frame: Math.max(0, frame - appearDelay),
    fps,
    config: SPRING_EDITORIAL,
  });

  const topColor =
    tone === "purple"
      ? palette.accentPrimary
      : tone === "teal"
      ? palette.accentSecondary
      : tone === "danger"
      ? "#EF4444"
      : "#FFFFFF";
  const sideColor =
    tone === "purple"
      ? "#4F3147"
      : tone === "teal"
      ? "#015559"
      : tone === "danger"
      ? "#B91C1C"
      : "#D4CBE0";
  const textColor = tone === "neutral" ? palette.textPrimary : "#FFFFFF";

  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 12,
        opacity: pop,
        transform: `translateY(${(1 - pop) * 28}px) scale(${0.8 + 0.2 * pop})`,
      }}
    >
      <div
        style={{
          width: size,
          height: size,
          borderRadius: 28,
          background:
            tone === "teal"
              ? `linear-gradient(135deg, ${palette.accentSecondary}, #10B981)`
              : topColor,
          boxShadow: active
            ? `0 12px 0 ${sideColor}, 0 24px 44px ${sideColor}55`
            : `0 9px 0 ${sideColor}, 0 16px 28px rgba(31,41,55,0.12)`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          color: textColor,
          transform: "perspective(650px) rotateX(20deg) rotateZ(-6deg)",
          border:
            tone === "neutral"
              ? `2px solid ${palette.border}`
              : "2px solid rgba(255,255,255,0.28)",
        }}
      >
        {icon}
      </div>
      {label && (
        <span
          dir="ltr"
          style={{
            fontFamily: "IBMPlexSansArabic, sans-serif",
            fontWeight: 800,
            fontSize: 22,
            color: active ? topColor : palette.textMuted,
          }}
        >
          {label}
        </span>
      )}
    </div>
  );
};

/* Staggered 3-Zone Mobile-First Frame (Each zone enters sequentially!) */
const EditorialFrame: React.FC<{
  palette: BrandPalette;
  title: React.ReactNode;
  subtitle?: React.ReactNode;
  bottomCaption: React.ReactNode;
  localFrame?: number;
  children: React.ReactNode;
}> = ({ palette, title, subtitle, bottomCaption, localFrame, children }) => {
  const rawFrame = useCurrentFrame();
  const f = localFrame !== undefined ? localFrame : rawFrame;
  const { fps } = useVideoConfig();

  const titleEnter = spring({ frame: f, fps, config: SPRING_EDITORIAL });
  const subEnter = spring({
    frame: Math.max(0, f - 14),
    fps,
    config: SPRING_EDITORIAL,
  });
  const heroEnter = spring({
    frame: Math.max(0, f - 24),
    fps,
    config: SPRING_EDITORIAL,
  });
  const bottomEnter = spring({
    frame: Math.max(0, f - 44),
    fps,
    config: SPRING_EDITORIAL,
  });

  return (
    <AbsoluteFill
      style={{
        padding: "118px 56px 175px",
        justifyContent: "space-between",
        alignItems: "center",
      }}
    >
      {/* Top Zone (Title first, then Subtitle) */}
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 10,
        }}
      >
        <div
          dir="rtl"
          style={{
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 900,
            fontSize: 64,
            lineHeight: 1.35,
            overflow: "visible",
            color: palette.textPrimary,
            textAlign: "center",
            opacity: titleEnter,
            transform: `translateY(${(1 - titleEnter) * -22}px)`,
          }}
        >
          {title}
        </div>
        {subtitle && (
          <div
            dir="rtl"
            style={{
              fontFamily: "IBMPlexSansArabic, sans-serif",
              fontWeight: 700,
              fontSize: 30,
              lineHeight: 1.4,
              color: palette.textMuted,
              textAlign: "center",
              opacity: subEnter,
              transform: `translateY(${(1 - subEnter) * -14}px)`,
            }}
          >
            {subtitle}
          </div>
        )}
      </div>

      {/* Center Hero Zone */}
      <div
        style={{
          flex: 1,
          width: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          opacity: heroEnter,
          transform: `scale(${0.92 + 0.08 * heroEnter})`,
        }}
      >
        {children}
      </div>

      {/* Bottom Punchline Zone (Enters Last, only when provided!) */}
      {bottomCaption ? (
        <div
          dir="rtl"
          style={{
            padding: "14px 36px",
            borderRadius: 999,
            backgroundColor: `${palette.accentPrimary}12`,
            border: `1.5px solid ${palette.accentPrimary}35`,
            fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
            fontWeight: 800,
            fontSize: 34,
            lineHeight: 1.4,
            overflow: "visible",
            color: palette.accentPrimary,
            textAlign: "center",
            opacity: bottomEnter,
            transform: `translateY(${(1 - bottomEnter) * 20}px)`,
          }}
        >
          {bottomCaption}
        </div>
      ) : (
        <div style={{ height: 76 }} />
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 1: Hook (0.0s - 16.35s, 502 frames)                                  */
/* -------------------------------------------------------------------------- */
const HookScene: React.FC<{ palette: BrandPalette }> = ({ palette }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const isPhase2 = frame >= 225;
  const phase2Frame = Math.max(0, frame - 225);
  const phase2Enter = spring({
    frame: phase2Frame,
    fps,
    config: SPRING_EDITORIAL,
  });

  const fpsVal = !isPhase2
    ? Math.round(
        interpolate(frame, [20, 115], [58, 14], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      )
    : Math.round(
        interpolate(frame, [225, 270], [14, 120], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      );

  // Smooth cinematic camera push-in (no artificial left-right wobble)
  const laptopEnter = spring({
    frame: Math.max(0, frame - 20),
    fps,
    config: SPRING_EDITORIAL,
  });
  const camPush = interpolate(frame, [20, 215], [0.96, 1.05], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Smooth exit for "50,000 حركة في Odoo 18" (frames 132..148 -> right when "الشاشة بتعلق" starts)
  const hookTitleExit = interpolate(frame, [132, 148], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Synced spring entrance at frame 148 ("الشاشة بتعلق والفريمات نزلت")
  const lagAlertEnter = spring({
    frame: Math.max(0, frame - 148),
    fps,
    config: SPRING_EDITORIAL,
  });

  const wipeX =
    frame >= 215 && frame <= 232
      ? interpolate(frame, [215, 232], [1100, -1100])
      : -2000;

  return (
    <AbsoluteFill>
      {!isPhase2 ? (
        <EditorialFrame
          palette={palette}
          localFrame={frame}
          title={
            frame < 148 ? (
              <div
                style={{
                  lineHeight: 1.35,
                  opacity: hookTitleExit,
                  transform: `translateY(${(1 - hookTitleExit) * -22}px) scale(${
                    0.94 + 0.06 * hookTitleExit
                  })`,
                }}
              >
                <span
                  dir="ltr"
                  style={{
                    color: "#DC2626",
                    backgroundColor: "#FEE2E2",
                    padding: "2px 18px",
                    borderRadius: 16,
                    marginLeft: 8,
                  }}
                >
                  50,000
                </span>{" "}
                حركة في <span dir="ltr">Odoo 18</span>
              </div>
            ) : (
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 14,
                  padding: "10px 30px",
                  borderRadius: 999,
                  backgroundColor: "#FEF2F2",
                  border: "2px solid #FECACA",
                  color: "#DC2626",
                  fontSize: 42,
                  fontWeight: 900,
                  opacity: lagAlertEnter,
                  transform: `translateY(${
                    (1 - lagAlertEnter) * 20
                  }px) scale(${0.88 + 0.12 * lagAlertEnter})`,
                }}
              >
                <span
                  style={{
                    width: 14,
                    height: 14,
                    borderRadius: "50%",
                    backgroundColor: "#DC2626",
                  }}
                />
                الشاشة بتعلق والفريمات نزلت
              </span>
            )
          }
          bottomCaption={null}
        >
          {/* Photorealistic MacBook Pro with Real Odoo Quotations Screenshot */}
          <div
            style={{
              position: "relative",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              transform: `translateY(${(1 - laptopEnter) * 40}px) scale(${
                laptopEnter * camPush
              })`,
              opacity: laptopEnter,
            }}
          >
            <div
              style={{
                position: "relative",
                width: 980,
                height: 646,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Img
                src={staticFile("images/odoo_laptop_real.png")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "contain",
                  filter: "drop-shadow(0 28px 46px rgba(31,41,55,0.22))",
                }}
              />

              {/* Centered FPS / Freeze Pill synced at frame 148 ("الشاشة بتعلق") */}
              {frame >= 148 && (
                <div
                  dir="ltr"
                  style={{
                    position: "absolute",
                    top: "38%",
                    padding: "12px 24px",
                    borderRadius: 14,
                    backgroundColor: "rgba(30, 27, 36, 0.92)",
                    border: "2.5px solid #EF4444",
                    color: "#FFFFFF",
                    display: "flex",
                    alignItems: "center",
                    gap: 12,
                    boxShadow: "0 14px 32px rgba(239, 68, 68, 0.35)",
                    opacity: lagAlertEnter,
                    transform: `scale(${0.75 + 0.25 * lagAlertEnter})`,
                  }}
                >
                  <AlertTriangle size={24} color="#EF4444" />
                  <span style={{ fontWeight: 900, fontSize: 22 }}>
                    {fpsVal} FPS
                  </span>
                  <Loader2
                    size={20}
                    color="#EF4444"
                    style={{ transform: `rotate(${frame * 12}deg)` }}
                  />
                </div>
              )}
            </div>

            <FloorRipple
              size={760}
              accent={palette.accentPrimary}
              border={palette.border}
            />
          </div>
        </EditorialFrame>
      ) : (
        <EditorialFrame
          palette={palette}
          localFrame={phase2Frame}
          title={
            phase2Frame < 89 ? (
              <div
                style={{
                  lineHeight: 1.35,
                  opacity: interpolate(phase2Frame, [75, 89], [1, 0], {
                    extrapolateLeft: "clamp",
                    extrapolateRight: "clamp",
                  }),
                }}
              >
                في{" "}
                <span
                  dir="ltr"
                  style={{
                    color: "#047857",
                    backgroundColor: "#D1FAE5",
                    padding: "2px 18px",
                    borderRadius: 16,
                    margin: "0 6px",
                  }}
                >
                  Odoo 19
                </span>{" "}
                كل هذا انتهى
              </div>
            ) : (
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 12,
                  padding: "10px 30px",
                  borderRadius: 999,
                  backgroundColor: "#ECFDF5",
                  border: "2px solid #A7F3D0",
                  color: "#047857",
                  fontSize: 42,
                  fontWeight: 900,
                }}
              >
                <Zap size={32} color="#059669" />
                {phase2Frame < 165 ? (
                  "السر مش في السيرفر"
                ) : (
                  <>
                    السر في كذبة الـ <span dir="ltr">Virtual DOM</span>
                  </>
                )}
              </span>
            )
          }
          bottomCaption={
            phase2Frame >= 165 ? "محرك OWL 3 بسرعة البرق" : null
          }
        >
          {/* Same Photorealistic MacBook Pro now running smoothly at 120 FPS */}
          <div
            style={{
              position: "relative",
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              transform: `scale(${0.92 + 0.08 * phase2Enter})`,
              opacity: phase2Enter,
            }}
          >
            <div
              style={{
                position: "relative",
                width: 980,
                height: 646,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <Img
                src={staticFile("images/odoo_laptop_real.png")}
                style={{
                  width: "100%",
                  height: "100%",
                  objectFit: "contain",
                  filter: `drop-shadow(0 28px 50px rgba(1, 126, 132, 0.28))`,
                }}
              />

              {/* Centered Emerald 120 FPS Badge (matching Phase 1's centered FPS badge) */}
              <div
                dir="ltr"
                style={{
                  position: "absolute",
                  top: "38%",
                  padding: "12px 28px",
                  borderRadius: 16,
                  backgroundColor: "rgba(6, 78, 59, 0.94)",
                  border: "2.5px solid #10B981",
                  color: "#FFFFFF",
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  boxShadow: "0 16px 36px rgba(16, 185, 129, 0.4)",
                  transform: `scale(${0.8 + 0.2 * phase2Enter})`,
                }}
              >
                <Zap size={26} color="#34D399" />
                <span style={{ fontWeight: 900, fontSize: 26 }}>
                  {fpsVal} FPS • OWL 3
                </span>
              </div>
            </div>

            <FloorRipple
              size={760}
              accent={palette.accentSecondary}
              border={palette.border}
            />
          </div>
        </EditorialFrame>
      )}

      {/* Diagonal Wipe Bar */}
      {wipeX > -1500 && (
        <div
          style={{
            position: "absolute",
            top: -100,
            bottom: -100,
            width: 28,
            backgroundColor: palette.accentSecondary,
            transform: `translateX(${wipeX}px) rotate(6deg)`,
            boxShadow: "0 0 44px rgba(1, 126, 132, 0.55)",
          }}
        />
      )}
    </AbsoluteFill>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 2: Staggered Deep Dive (16.35s - 40.23s, 728 frames)                 */
/* -------------------------------------------------------------------------- */
const DeepDiveScene: React.FC<{ palette: BrandPalette }> = ({ palette }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // "لكن في أودو 19 مع OWL 3" starts at global 756 -> local 294
  const isPhase2 = frame >= 294;
  const localF = isPhase2 ? Math.max(0, frame - 294) : frame;
  // Phase 1 code appears at local 105 ("في الـ State"), Phase 2 code appears at phase2 local 180 ("بالـ Signals")
  const codeDelay = isPhase2 ? 180 : 105;
  const codeEnter = spring({
    frame: Math.max(0, localF - codeDelay),
    fps,
    config: SPRING_EDITORIAL,
  });

  return (
    <EditorialFrame
      palette={palette}
      localFrame={localF}
      title={
        !isPhase2 ? (
          <>
            في <span dir="ltr" style={{ color: "#EF4444" }}>OWL 2</span> القديم
          </>
        ) : (
          <>
            في{" "}
            <span dir="ltr" style={{ color: palette.accentSecondary }}>
              OWL 3
            </span>{" "}
            بالـ <span dir="ltr">Signals</span>
          </>
        )
      }
      subtitle={
        !isPhase2
          ? "أي تعديل يلف على شجرة الـ DOM كاملة"
          : "يروح طوالي للـ Text Node اللي تغير"
      }
      bottomCaption={
        !isPhase2
          ? localF >= 220
            ? "يقارن ويحدّث الشاشة كاملة"
            : null
          : localF >= 400
          ? "في أجزاء من الملي ثانية"
          : null
      }
    >
      <div
        style={{
          width: "100%",
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 44,
        }}
      >
        {/* Code Window enters first */}
        <div
          dir="ltr"
          style={{
            width: 900,
            borderRadius: 24,
            backgroundColor: "#1E1B24",
            border: `3px solid ${
              !isPhase2 ? "#EF4444" : palette.accentSecondary
            }`,
            padding: "30px 36px",
            boxShadow: "0 24px 56px rgba(31,41,55,0.18)",
            display: "flex",
            flexDirection: "column",
            gap: 18,
            opacity: codeEnter,
            transform: `translateY(${(1 - codeEnter) * 20}px)`,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              color: "#A59EB2",
              fontFamily: "monospace",
              fontSize: 22,
            }}
          >
            <span>{!isPhase2 ? "owl2_component.js" : "owl3_signal.js"}</span>
            <span>&lt;/&gt;</span>
          </div>
          <div
            style={{
              padding: "18px 22px",
              borderRadius: 14,
              backgroundColor: "#2B2533",
              borderLeft: `5px solid ${
                !isPhase2 ? "#EF4444" : palette.accentSecondary
              }`,
              color: "#FFFFFF",
              fontFamily: "monospace",
              fontSize: 28,
              lineHeight: 1.5,
            }}
          >
            {!isPhase2
              ? "this.state = useState({ count: 0 });"
              : "const count = signal(0);"}
          </div>
        </div>

        {/* Each Node Tile staggers in one by one (+14 frames each) */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: 34,
          }}
        >
          {["App", "View", "Row", "Text"].map((node, i) => {
            const active = !isPhase2 ? true : node === "Text";
            return (
              <IsoTile
                key={`${isPhase2 ? "p2" : "p1"}-${node}`}
                palette={palette}
                label={node}
                size={128}
                active={active}
                appearDelay={(isPhase2 ? 294 + 260 : 170) + i * 14}
                tone={!isPhase2 ? "danger" : active ? "teal" : "neutral"}
                icon={
                  <span
                    style={{
                      fontFamily: "monospace",
                      fontWeight: 900,
                      fontSize: 28,
                    }}
                  >
                    {i + 1}
                  </span>
                }
              />
            );
          })}
        </div>
      </div>
    </EditorialFrame>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 3: Architectural Rules - Clean Visual Diagrams (40.23s - 60.58s)     */
/* -------------------------------------------------------------------------- */
const ArchitecturalInsightScene: React.FC<{ palette: BrandPalette }> = ({
  palette,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Beat 1: 0..176 ("لما تبني كستم فيوز أو نقاط البيع"), Beat 2: 176..422 ("لا تكثر..."), Beat 3: 422..630 ("بدون حمل + بطارية باردة")
  const activeIdx = frame < 176 ? 0 : frame < 422 ? 1 : 2;
  const localF = Math.max(
    0,
    frame - (activeIdx === 0 ? 0 : activeIdx === 1 ? 176 : 422)
  );
  const stepEnter = spring({
    frame: Math.max(0, localF - 35),
    fps,
    config: SPRING_EDITORIAL,
  });
  const arrowEnter = spring({
    frame: Math.max(0, localF - 70),
    fps,
    config: SPRING_EDITORIAL,
  });
  const subItemEnter = spring({
    frame: Math.max(0, localF - 105),
    fps,
    config: SPRING_EDITORIAL,
  });

  const pulse = 0.5 + 0.5 * Math.sin(frame * 0.22);

  const meta = [
    {
      title: (
        <>
          لما تبني{" "}
          <span dir="ltr" style={{ color: palette.accentPrimary }}>
            Custom Views
          </span>
        </>
      ),
      sub: "أو POS Widgets في Odoo 19",
      bottom: "استخدم Reactive Primitives مباشرة",
    },
    {
      title: (
        <>
          بطّل{" "}
          <span dir="ltr" style={{ color: "#DC2626" }}>
            Over-componentizing
          </span>
        </>
      ),
      sub: "وتجنب تمرير Deep Props",
      bottom: "اربط المكون بالـ Signal مباشرة",
    },
    {
      title: (
        <span dir="ltr">
          <span style={{ color: palette.accentSecondary }}>Zero VDOM</span>{" "}
          Overhead
        </span>
      ),
      sub: "مهما ضخمت البيانات",
      bottom: "بطارية أجهزتك هتفضل باردة",
    },
  ][activeIdx];

  return (
    <EditorialFrame
      palette={palette}
      localFrame={localF}
      title={meta.title}
      subtitle={meta.sub}
      bottomCaption={meta.bottom}
    >
      {/* Beat 1: Direct Reactive Pipeline Diagram */}
      {activeIdx === 0 && (
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 24,
            opacity: stepEnter,
            transform: `scale(${0.92 + 0.08 * stepEnter})`,
          }}
        >
          <div
            dir="ltr"
            style={{
              padding: "22px 44px",
              borderRadius: 24,
              backgroundColor: "#1E1B24",
              border: `3px solid ${palette.accentPrimary}`,
              color: "#FFFFFF",
              fontFamily: "monospace",
              fontWeight: 800,
              fontSize: 32,
              boxShadow: "0 20px 48px rgba(113,75,103,0.24)",
              display: "flex",
              alignItems: "center",
              gap: 16,
            }}
          >
            <Zap size={32} color="#34D399" />
            <span>signal(posOrder)</span>
          </div>

          <div
            style={{
              opacity: arrowEnter,
              transform: `translateY(${(1 - arrowEnter) * -14 + pulse * 8}px) scale(${
                0.7 + 0.3 * arrowEnter
              })`,
              color: palette.accentSecondary,
            }}
          >
            <ArrowDown size={48} strokeWidth={3} />
          </div>

          <div
            dir="ltr"
            style={{
              opacity: subItemEnter,
              transform: `translateY(${(1 - subItemEnter) * 20}px) scale(${
                0.9 + 0.1 * subItemEnter
              })`,
              padding: "22px 44px",
              borderRadius: 24,
              backgroundColor: "#FFFFFF",
              border: `3px solid ${palette.accentSecondary}`,
              color: palette.textPrimary,
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: 30,
              boxShadow: "0 20px 48px rgba(1,126,132,0.18)",
              display: "flex",
              alignItems: "center",
              gap: 16,
            }}
          >
            <Crosshair size={30} color={palette.accentSecondary} />
            <span>POS Widget • Direct Update</span>
          </div>
        </div>
      )}

      {/* Beat 2: Visual Node-Chain (Deep Props) vs Direct Signal */}
      {activeIdx === 1 && (
        <div
          style={{
            width: 860,
            display: "flex",
            flexDirection: "column",
            gap: 36,
            opacity: stepEnter,
          }}
        >
          {/* Avoid: Multi-hop Deep Props Chain */}
          <div
            dir="ltr"
            style={{
              padding: "26px 30px",
              borderRadius: 26,
              backgroundColor: "#FEF2F2",
              border: "2px solid #FECACA",
              display: "flex",
              flexDirection: "column",
              gap: 18,
              position: "relative",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span
                style={{
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 800,
                  fontSize: 22,
                  color: "#DC2626",
                }}
              >
                Deep Props Chain
              </span>
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 8,
                  padding: "6px 16px",
                  borderRadius: 999,
                  backgroundColor: "#EF4444",
                  color: "#FFFFFF",
                  fontWeight: 800,
                  fontSize: 18,
                }}
              >
                <XCircle size={18} color="#FFFFFF" />
                Avoid
              </span>
            </div>

            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 10,
              }}
            >
              {["Root", "Wrap", "Card", "Prop"].map((node, i) => (
                <React.Fragment key={node}>
                  <div
                    style={{
                      flex: 1,
                      padding: "14px 10px",
                      borderRadius: 14,
                      backgroundColor: "#FFFFFF",
                      border: "2px solid #FCA5A5",
                      textAlign: "center",
                      fontFamily: "monospace",
                      fontWeight: 800,
                      fontSize: 22,
                      color: "#991B1B",
                      textDecoration: "line-through",
                    }}
                  >
                    {node}
                  </div>
                  {i < 3 && <ArrowRight size={24} color="#EF4444" />}
                </React.Fragment>
              ))}
            </div>
          </div>

          {/* Use: Direct Signal Connection */}
          <div
            dir="ltr"
            style={{
              opacity: subItemEnter,
              transform: `translateY(${(1 - subItemEnter) * 20}px)`,
              padding: "28px 30px",
              borderRadius: 26,
              backgroundColor: "#FFFFFF",
              border: `3px solid ${palette.accentSecondary}`,
              boxShadow: "0 20px 48px rgba(1,126,132,0.16)",
              display: "flex",
              flexDirection: "column",
              gap: 18,
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span
                style={{
                  fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
                  fontWeight: 800,
                  fontSize: 22,
                  color: palette.accentSecondary,
                }}
              >
                Direct Reactive Binding
              </span>
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: 8,
                  padding: "6px 16px",
                  borderRadius: 999,
                  backgroundColor: palette.accentSecondary,
                  color: "#FFFFFF",
                  fontWeight: 800,
                  fontSize: 18,
                }}
              >
                <CheckCircle2 size={18} color="#FFFFFF" />
                Direct
              </span>
            </div>

            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                gap: 24,
              }}
            >
              <div
                style={{
                  padding: "16px 32px",
                  borderRadius: 16,
                  backgroundColor: "#1E1B24",
                  color: "#34D399",
                  fontFamily: "monospace",
                  fontWeight: 900,
                  fontSize: 26,
                  display: "flex",
                  alignItems: "center",
                  gap: 10,
                }}
              >
                <Zap size={24} color="#34D399" />
                signal()
              </div>
              <ArrowRight size={34} strokeWidth={3} color={palette.accentSecondary} />
              <div
                style={{
                  padding: "16px 32px",
                  borderRadius: 16,
                  backgroundColor: "#ECFDF5",
                  border: `2px solid ${palette.accentSecondary}`,
                  color: "#065F46",
                  fontFamily: "monospace",
                  fontWeight: 900,
                  fontSize: 26,
                }}
              >
                Widget
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Beat 3: Cool Device & Battery Gauge */}
      {activeIdx === 2 && (
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 28,
            opacity: stepEnter,
            transform: `scale(${0.9 + 0.1 * stepEnter})`,
          }}
        >
          <div
            style={{
              width: 680,
              padding: "36px 40px",
              borderRadius: 32,
              backgroundColor: "#FFFFFF",
              border: `3px solid ${palette.accentSecondary}`,
              boxShadow: "0 24px 60px rgba(1,126,132,0.18)",
              display: "flex",
              alignItems: "center",
              justifyContent: "space-around",
            }}
          >
            <div
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: 10,
              }}
            >
              <ThermometerSnowflake size={68} color="#0284C7" />
              <span
                dir="ltr"
                style={{
                  fontWeight: 900,
                  fontSize: 32,
                  color: "#0284C7",
                }}
              >
                34°C • Cool
              </span>
            </div>

            <div
              style={{
                width: 2,
                height: 90,
                backgroundColor: palette.border,
              }}
            />

            <div
              style={{
                display: "flex",
                flexDirection: "column",
                alignItems: "center",
                gap: 10,
              }}
            >
              <BatteryCharging size={68} color="#10B981" />
              <span
                dir="ltr"
                style={{
                  fontWeight: 900,
                  fontSize: 32,
                  color: "#059669",
                }}
              >
                0% Lag
              </span>
            </div>
          </div>
        </div>
      )}
    </EditorialFrame>
  );
};

/* -------------------------------------------------------------------------- */
/* Scene 4: Staggered Editorial CTA with Real Avatar (60.58s - 73.33s)        */
/* -------------------------------------------------------------------------- */
const CtaScene: React.FC<{ palette: BrandPalette; handle: string }> = ({
  palette,
  handle,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const cardEnter = spring({
    frame: Math.max(0, frame - 22),
    fps,
    config: SPRING_EDITORIAL,
  });

  const btnScale =
    frame >= 150 && frame <= 165
      ? interpolate(frame, [150, 157, 165], [1, 0.9, 1.06])
      : 1;

  return (
    <EditorialFrame
      palette={palette}
      localFrame={frame}
      title={
        <>
          المستقبل في{" "}
          <span dir="ltr" style={{ color: palette.accentPrimary }}>
            Odoo 19 &amp; 20
          </span>
        </>
      }
      subtitle="كفاءة قصوى وأداء عالي"
      bottomCaption="احفظ الريل وأرسله لزميلك"
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 40,
        }}
      >
        {/* Clean Light Off-White / Soft Gray Profile Card */}
        <div
          style={{
            width: 680,
            borderRadius: 36,
            backgroundColor: "#F3F4F6",
            padding: "40px 40px",
            boxShadow: "0 24px 60px rgba(113,75,103,0.15)",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 22,
            border: `2.5px solid ${palette.border}`,
            opacity: cardEnter,
            transform: `scale(${0.92 + 0.08 * cardEnter})`,
          }}
        >
          <Img
            src={staticFile("images/younis_avatar.jpg")}
            style={{
              width: 124,
              height: 124,
              borderRadius: "50%",
              objectFit: "cover",
              border: `3.5px solid ${palette.accentSecondary}`,
            }}
          />
          <span
            dir="ltr"
            style={{
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: 30,
              color: palette.textPrimary,
            }}
          >
            {handle}
          </span>

          <div
            style={{
              transform: `scale(${btnScale})`,
              padding: "14px 44px",
              borderRadius: 999,
              background: `linear-gradient(135deg, ${palette.accentPrimary}, ${palette.accentSecondary})`,
              color: "#FFFFFF",
              display: "flex",
              alignItems: "center",
              gap: 12,
              fontFamily: "IBMPlexSansArabic, CairoArabic, sans-serif",
              fontWeight: 800,
              fontSize: 26,
            }}
          >
            <UserPlus size={26} color="#FFFFFF" />
            <span dir="rtl">متابعة</span>
          </div>
        </div>

        {/* Save & Share Tiles synced to "احفظ هذا الريل" (f=154) & "وأرسله لزميلك" (f=229) */}
        <div style={{ display: "flex", gap: 48 }}>
          <IsoTile
            palette={palette}
            size={116}
            tone="purple"
            active
            appearDelay={154}
            label="Save"
            icon={<Bookmark size={46} color="#FFFFFF" />}
          />
          <IsoTile
            palette={palette}
            size={116}
            tone="teal"
            active
            appearDelay={229}
            label="Share"
            icon={<Share2 size={46} color="#FFFFFF" />}
          />
        </div>
      </div>
    </EditorialFrame>
  );
};

/* -------------------------------------------------------------------------- */
/* Main Composition                                                           */
/* -------------------------------------------------------------------------- */
export const Odoo19ReactivityReel: React.FC<Odoo19ReactivityProps> = ({
  brand,
  textureOverlay,
  enableNarration,
  showCaptions,
  enableMusic,
  enableSfx,
  handle,
}) => {
  const frame = useCurrentFrame();
  const { width, height, durationInFrames } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[brand];

  const progressPct = Math.min(
    100,
    Math.max(0, (frame / durationInFrames) * 100)
  );

  const textureFile =
    textureOverlay === "none"
      ? null
      : textureOverlay === "paper-grain"
      ? "textures/paper_grain.png"
      : textureOverlay === "film-grain"
      ? "textures/film_grain.png"
      : "textures/warm_leak.png";

  return (
    <AbsoluteFill
      style={{
        backgroundColor: palette.bgPrimary,
        overflow: "hidden",
      }}
    >
      {/* Subtle Odoo Lavender Diagonal Accent Band */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundColor: palette.bgSecondary,
          clipPath: "polygon(0 74%, 100% 62%, 100% 100%, 0 100%)",
        }}
      />
      <div
        style={{
          position: "absolute",
          left: -100,
          right: -100,
          top: "64%",
          height: 1.5,
          backgroundColor: palette.border,
          transform: "rotate(-6deg)",
        }}
      />

      {/* Voiceover Track */}
      {enableNarration && (
        <Audio
          src={staticFile("audio/odoo19_reactivity_narration.wav")}
          volume={1.0}
        />
      )}

      {/* Soft Ambient Music */}
      {enableMusic && (
        <Audio src={staticFile("sfx/lofi_ambient.wav")} volume={0.09} loop />
      )}

      {/* 474 + 778 + 630 + 366 - 3*12 = 2212 frames (73.73s) */}
      <TransitionSeries>
        <TransitionSeries.Sequence durationInFrames={474}>
          {enableSfx && (
            <>
              <Sequence from={0} durationInFrames={24}>
                <Audio
                  src={staticFile("sfx/whoosh_simple.mp3")}
                  volume={0.32}
                />
              </Sequence>
              <Sequence from={148} durationInFrames={20}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_1.wav")}
                  volume={0.36}
                />
              </Sequence>
              <Sequence from={220} durationInFrames={26}>
                <Audio
                  src={staticFile("sfx/sfx_swoosh_cut.wav")}
                  volume={0.38}
                />
              </Sequence>
              <Sequence from={232} durationInFrames={24}>
                <Audio
                  src={staticFile("sfx/tech_hud_ping.wav")}
                  volume={0.36}
                />
              </Sequence>
            </>
          )}
          <HookScene palette={palette} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-left" })}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={778}>
          {enableSfx && (
            <>
              <Sequence from={6} durationInFrames={22}>
                <Audio
                  src={staticFile("sfx/sfx_swoosh_cut.wav")}
                  volume={0.32}
                />
              </Sequence>
              <Sequence from={30} durationInFrames={55}>
                <Audio
                  src={staticFile("sfx/typewriter_fast.wav")}
                  volume={0.34}
                />
              </Sequence>
              <Sequence from={36} durationInFrames={16}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_1.wav")}
                  volume={0.3}
                />
              </Sequence>
              <Sequence from={50} durationInFrames={16}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_2.wav")}
                  volume={0.3}
                />
              </Sequence>
              <Sequence from={64} durationInFrames={16}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_3.wav")}
                  volume={0.3}
                />
              </Sequence>
              <Sequence from={240} durationInFrames={22}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_1.wav")}
                  volume={0.4}
                />
              </Sequence>
            </>
          )}
          <DeepDiveScene palette={palette} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={slide({ direction: "from-bottom" })}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={630}>
          {enableSfx && (
            <>
              <Sequence from={4} durationInFrames={20}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_1.wav")}
                  volume={0.38}
                />
              </Sequence>
              <Sequence from={200} durationInFrames={20}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_2.wav")}
                  volume={0.38}
                />
              </Sequence>
              <Sequence from={410} durationInFrames={20}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_3.wav")}
                  volume={0.4}
                />
              </Sequence>
            </>
          )}
          <ArchitecturalInsightScene palette={palette} />
        </TransitionSeries.Sequence>

        <TransitionSeries.Transition
          presentation={fade()}
          timing={linearTiming({ durationInFrames: TRANSITION_FRAMES })}
        />

        <TransitionSeries.Sequence durationInFrames={366}>
          {enableSfx && (
            <>
              <Sequence from={154} durationInFrames={16}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_1.wav")}
                  volume={0.34}
                />
              </Sequence>
              <Sequence from={229} durationInFrames={16}>
                <Audio
                  src={staticFile("sfx/pop_harmonic_2.wav")}
                  volume={0.34}
                />
              </Sequence>
              <Sequence from={150} durationInFrames={16}>
                <Audio src={staticFile("sfx/sfx_click_1.wav")} volume={0.44} />
              </Sequence>
              <Sequence from={280} durationInFrames={40}>
                <Audio src={staticFile("sfx/warm_chime.wav")} volume={0.32} />
              </Sequence>
            </>
          )}
          <CtaScene palette={palette} handle={handle} />
        </TransitionSeries.Sequence>
      </TransitionSeries>

      {/* Top Progress Bar */}
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          right: 0,
          height: 6,
          backgroundColor: `${palette.border}66`,
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progressPct}%`,
            background: `linear-gradient(90deg, ${palette.accentPrimary}, ${palette.accentSecondary})`,
          }}
        />
      </div>

      {showCaptions && (
        <RtlCaptions
          beats={odoo19Narration.beats}
          palette={palette}
          isPortrait={isPortrait}
        />
      )}

      {textureFile && (
        <Img
          src={staticFile(textureFile)}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            objectFit: "cover",
            opacity: textureOverlay === "paper-grain" ? 0.14 : 0.3,
            mixBlendMode: textureOverlay === "warm-leak" ? "screen" : "multiply",
            pointerEvents: "none",
          }}
        />
      )}
    </AbsoluteFill>
  );
};
