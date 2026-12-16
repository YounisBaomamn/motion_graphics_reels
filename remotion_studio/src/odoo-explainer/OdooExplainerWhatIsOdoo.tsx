import React from "react";
import { AbsoluteFill, Sequence, staticFile } from "remotion";
import { Audio } from "@remotion/media";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { z } from "zod";
import { OdooExplainerLayout } from "./OdooExplainerLayout";
import { Scene1HookErp } from "./scenes/Scene1HookErp";
import { Scene2AppStore } from "./scenes/Scene2AppStore";
import { Scene3RealtimeSync } from "./scenes/Scene3RealtimeSync";
import { Scene4HistoryCompare } from "./scenes/Scene4HistoryCompare";
import { Scene5WhoNeedsIt } from "./scenes/Scene5WhoNeedsIt";
import { Scene6Outro } from "./scenes/Scene6Outro";
import {
  EXPLAINER_CAPTIONS,
  EXPLAINER_SCENES,
  EXPLAINER_TRANSITION_FRAMES,
} from "./timeline";

export const odooExplainerWhatIsOdooSchema = z.object({
  brandHandle: z.string().describe("حساب الإنستغرام"),
  brandTitle: z.string().describe("الوصف المهني"),
  enableAudio: z.boolean().describe("تفعيل الصوت والمؤثرات"),
  enableVoiceover: z.boolean().describe("تفعيل التعليق الصوتي"),
  voiceoverFile: z.string().describe("ملف التعليق الصوتي المدمج"),
});

export type OdooExplainerWhatIsOdooProps = z.infer<
  typeof odooExplainerWhatIsOdooSchema
>;

export const OdooExplainerWhatIsOdoo: React.FC<
  OdooExplainerWhatIsOdooProps
> = ({
  brandHandle,
  brandTitle,
  enableAudio,
  enableVoiceover,
  voiceoverFile,
}) => {
  const transitionTiming = linearTiming({
    durationInFrames: EXPLAINER_TRANSITION_FRAMES,
  });

  return (
    <OdooExplainerLayout captions={EXPLAINER_CAPTIONS}>
      {enableAudio && enableVoiceover && voiceoverFile ? (
        <Audio src={staticFile(voiceoverFile)} volume={1} />
      ) : null}

      <AbsoluteFill>
        <TransitionSeries>
          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s1_hook_erp.duration}
          >
            <Scene1HookErp
              durationInFrames={EXPLAINER_SCENES.s1_hook_erp.duration}
            />
          </TransitionSeries.Sequence>

          <TransitionSeries.Transition
            presentation={fade()}
            timing={transitionTiming}
          />

          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s2_appstore.duration}
          >
            <Scene2AppStore
              durationInFrames={EXPLAINER_SCENES.s2_appstore.duration}
            />
          </TransitionSeries.Sequence>

          <TransitionSeries.Transition
            presentation={fade()}
            timing={transitionTiming}
          />

          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s3_realtime_sync.duration}
          >
            <Scene3RealtimeSync
              durationInFrames={EXPLAINER_SCENES.s3_realtime_sync.duration}
            />
          </TransitionSeries.Sequence>

          <TransitionSeries.Transition
            presentation={fade()}
            timing={transitionTiming}
          />

          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s4_history_compare.duration}
          >
            <Scene4HistoryCompare
              durationInFrames={EXPLAINER_SCENES.s4_history_compare.duration}
            />
          </TransitionSeries.Sequence>

          <TransitionSeries.Transition
            presentation={fade()}
            timing={transitionTiming}
          />

          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s5_who_needs_it.duration}
          >
            <Scene5WhoNeedsIt
              durationInFrames={EXPLAINER_SCENES.s5_who_needs_it.duration}
            />
          </TransitionSeries.Sequence>

          <TransitionSeries.Transition
            presentation={fade()}
            timing={transitionTiming}
          />

          <TransitionSeries.Sequence
            durationInFrames={EXPLAINER_SCENES.s6_outro.duration}
          >
            <Scene6Outro brandHandle={brandHandle} brandTitle={brandTitle} />
          </TransitionSeries.Sequence>
        </TransitionSeries>
      </AbsoluteFill>

      {/* Dedicated SFX & BGM Audio Layer (Section 7 Cue Map) */}
      {enableAudio && (
        <>
          {/* Background Music (lofi_ambient.wav looped softly) */}
          <Audio
            src={staticFile("sfx/lofi_ambient.wav")}
            volume={0.08}
            loop
          />

          {/* Scene 1 (0 - 510f): Hook pop, Chaos shake reject, Morph whoosh + pop */}
          <Sequence from={10} durationInFrames={18}>
            <Audio src={staticFile("sfx/pop.wav")} volume={0.14} />
          </Sequence>
          <Sequence from={182} durationInFrames={25}>
            <Audio src={staticFile("sfx/reject_cancel.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={286} durationInFrames={24}>
            <Audio src={staticFile("sfx/whoosh.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={296} durationInFrames={18}>
            <Audio src={staticFile("sfx/pop.wav")} volume={0.14} />
          </Sequence>

          {/* Scene 2 (500 - 890f): Window paper slide + 3 sequential cursor clicks */}
          <Sequence from={506} durationInFrames={22}>
            <Audio src={staticFile("sfx/paper_slide.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={620} durationInFrames={14}>
            <Audio src={staticFile("sfx/click.wav")} volume={0.22} />
          </Sequence>
          <Sequence from={695} durationInFrames={14}>
            <Audio src={staticFile("sfx/click.wav")} volume={0.22} />
          </Sequence>
          <Sequence from={770} durationInFrames={14}>
            <Audio src={staticFile("sfx/click.wav")} volume={0.22} />
          </Sequence>

          {/* Scene 3 (880 - 1300f): CTA click, live sync HUD ping, success chime */}
          <Sequence from={1015} durationInFrames={14}>
            <Audio src={staticFile("sfx/click.wav")} volume={0.22} />
          </Sequence>
          <Sequence from={1028} durationInFrames={24}>
            <Audio src={staticFile("sfx/tech_hud_ping.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={1060} durationInFrames={36}>
            <Audio src={staticFile("sfx/code_success_chime.wav")} volume={0.18} />
          </Sequence>

          {/* Scene 4 (1290 - 1770f): Timeline draw ping + comparison paper slide */}
          <Sequence from={1312} durationInFrames={24}>
            <Audio src={staticFile("sfx/tech_hud_ping.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={1445} durationInFrames={22}>
            <Audio src={staticFile("sfx/paper_slide.wav")} volume={0.18} />
          </Sequence>

          {/* Scene 5 (1760 - 2180f): Sector pills pop + Odoo card highlight chime */}
          <Sequence from={1776} durationInFrames={18}>
            <Audio src={staticFile("sfx/pop.wav")} volume={0.14} />
          </Sequence>
          <Sequence from={1980} durationInFrames={36}>
            <Audio src={staticFile("sfx/code_success_chime.wav")} volume={0.18} />
          </Sequence>

          {/* Scene 6 (2170 - 2400f): Outro card slide + CTA pills pop */}
          <Sequence from={2180} durationInFrames={22}>
            <Audio src={staticFile("sfx/paper_slide.wav")} volume={0.18} />
          </Sequence>
          <Sequence from={2208} durationInFrames={18}>
            <Audio src={staticFile("sfx/pop.wav")} volume={0.14} />
          </Sequence>
        </>
      )}
    </OdooExplainerLayout>
  );
};
