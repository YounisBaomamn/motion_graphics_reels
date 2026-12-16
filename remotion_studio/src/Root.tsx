import React from "react";
import { Composition } from "remotion";
import {
  ArabicKineticProps,
  ArabicKineticReel,
  arabicKineticSchema,
} from "./ArabicKineticReel";
import {
  ShowcaseTemplatesReel,
  showcaseSchema,
} from "./ShowcaseTemplatesReel";
import {
  PilotOdooReel,
  pilotOdooSchema,
} from "./PilotOdooReel";
import {
  DemoShowcaseReel,
  demoShowcaseSchema,
} from "./DemoShowcaseReel";
import {
  Odoo20Owl3Reel,
  odoo20Owl3Schema,
} from "./Odoo20Owl3Reel";
import {
  Odoo19ReactivityReel,
  odoo19ReactivitySchema,
} from "./Odoo19ReactivityReel";
import {
  Episode01Invoicing,
  TIMELINE as EP01_TIMELINE,
  episode01InvoicingSchema,
} from "./odoo-series/episodes/Episode01Invoicing";
import {
  Episode02Margins,
  TIMELINE as EP02_TIMELINE,
  episode02MarginsSchema,
} from "./odoo-series/episodes/Episode02Margins";
import {
  OdooExplainerWhatIsOdoo,
  odooExplainerWhatIsOdooSchema,
} from "./odoo-explainer/OdooExplainerWhatIsOdoo";
import { EXPLAINER_TIMELINE } from "./odoo-explainer/timeline";

const defaultProps: ArabicKineticProps = {
  brand: "younis_editorial",
  bgStyle: "dot-grid",
  textureOverlay: "paper-grain",
  springPreset: "snappy",
  enableNarration: true,
  showCaptions: true,
  enableSfx: true,
  sfxVolume: 0.45,
  hookSfx: "whoosh.wav",
  transitionSfx: "whip_whoosh_stereo.wav",
  hookLine1: "لا تعيد الرندر مع كل",
  hookAccent: "تعديل بسيط",
  beat1Title: "معاينة حية + خصائص ديناميكية",
  beat1Sub: "بدّل الهوية والخلفية والسرعة مباشرة من الواجهة",
  beforeTitle: "الطريقة التقليدية",
  afterTitle: "نظامنا الذكي",
  uiCaption: "تصوير تلقائي لأي واجهة ويب أو أودو",
  uiImage: "ui_capture.png",
  beat2Number: 10,
  beat2Suffix: "x",
  beat2Label: "أسرع في إنتاج الريلز",
  ctaKeyword: "REMOTION",
  ctaSub: "اكتب في الكومنت عشان أرسل لك القالب",
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ArabicKinetic-Vertical"
        component={ArabicKineticReel}
        durationInFrames={510}
        fps={30}
        width={1080}
        height={1920}
        schema={arabicKineticSchema}
        defaultProps={defaultProps}
      />
      <Composition
        id="ArabicKinetic-Horizontal"
        component={ArabicKineticReel}
        durationInFrames={510}
        fps={30}
        width={1920}
        height={1080}
        schema={arabicKineticSchema}
        defaultProps={defaultProps}
      />
      <Composition
        id="TemplatesShowcase-Vertical"
        component={ShowcaseTemplatesReel}
        durationInFrames={990}
        fps={30}
        width={1080}
        height={1920}
        schema={showcaseSchema}
        defaultProps={{
          brand: "younis_editorial",
          springPreset: "snappy",
        }}
      />
      <Composition
        id="TemplatesShowcase-Horizontal"
        component={ShowcaseTemplatesReel}
        durationInFrames={990}
        fps={30}
        width={1920}
        height={1080}
        schema={showcaseSchema}
        defaultProps={{
          brand: "younis_editorial",
          springPreset: "snappy",
        }}
      />
      <Composition
        id="PilotOdooReel-Vertical"
        component={PilotOdooReel}
        durationInFrames={630}
        fps={30}
        width={1080}
        height={1920}
        schema={pilotOdooSchema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          springPreset: "snappy",
          enableNarration: true,
          showCaptions: true,
          enableMusic: true,
          enableSfx: true,
          ctaKeyword: "ODOO",
        }}
      />
      <Composition
        id="PilotOdooReel-Horizontal"
        component={PilotOdooReel}
        durationInFrames={630}
        fps={30}
        width={1920}
        height={1080}
        schema={pilotOdooSchema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          springPreset: "snappy",
          enableNarration: true,
          showCaptions: true,
          enableMusic: true,
          enableSfx: true,
          ctaKeyword: "ODOO",
        }}
      />
      <Composition
        id="DemoReel-Vertical"
        component={DemoShowcaseReel}
        durationInFrames={720}
        fps={30}
        width={1080}
        height={1920}
        schema={demoShowcaseSchema}
        defaultProps={{
          brand: "younis_editorial",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: true,
          enableMusic: true,
          enableSfx: true,
        }}
      />
      <Composition
        id="DemoReel-Horizontal"
        component={DemoShowcaseReel}
        durationInFrames={720}
        fps={30}
        width={1920}
        height={1080}
        schema={demoShowcaseSchema}
        defaultProps={{
          brand: "younis_editorial",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: true,
          enableMusic: true,
          enableSfx: true,
        }}
      />
      <Composition
        id="Odoo20Owl3Reel-Vertical"
        component={Odoo20Owl3Reel}
        durationInFrames={1640}
        fps={30}
        width={1080}
        height={1920}
        schema={odoo20Owl3Schema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: false,
          enableMusic: true,
          enableSfx: true,
          handle: "@younisobed82",
        }}
      />
      <Composition
        id="Odoo20Owl3Reel-Horizontal"
        component={Odoo20Owl3Reel}
        durationInFrames={1640}
        fps={30}
        width={1920}
        height={1080}
        schema={odoo20Owl3Schema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: false,
          enableMusic: true,
          enableSfx: true,
          handle: "@younisobed82",
        }}
      />
      <Composition
        id="Odoo19ReactivityReel-Vertical"
        component={Odoo19ReactivityReel}
        durationInFrames={2212}
        fps={30}
        width={1080}
        height={1920}
        schema={odoo19ReactivitySchema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: false,
          enableMusic: true,
          enableSfx: true,
          handle: "@younisobed82",
        }}
      />
      <Composition
        id="Odoo19ReactivityReel-Horizontal"
        component={Odoo19ReactivityReel}
        durationInFrames={2212}
        fps={30}
        width={1080}
        height={1920}
        schema={odoo19ReactivitySchema}
        defaultProps={{
          brand: "odoo_enterprise",
          textureOverlay: "paper-grain",
          enableNarration: true,
          showCaptions: false,
          enableMusic: true,
          enableSfx: true,
          handle: "@younisobed82",
        }}
      />
      <Composition
        id="Odoo20-Sales-Ep01-Invoicing"
        component={Episode01Invoicing}
        durationInFrames={EP01_TIMELINE.totalFrames}
        fps={EP01_TIMELINE.fps}
        width={1080}
        height={1920}
        schema={episode01InvoicingSchema}
        defaultProps={{
          brandHandle: "@younisobed82",
          brandTitle: "مطور ومستشار أودو",
          enableAudio: true,
          enableSfx: true,
          enableMusic: true,
          paymentPercentTarget: 40,
          orderReference: "SO-2026-0042",
        }}
      />
      <Composition
        id="Odoo20-Sales-Ep02-Margins"
        component={Episode02Margins}
        durationInFrames={EP02_TIMELINE.totalFrames}
        fps={EP02_TIMELINE.fps}
        width={1080}
        height={1920}
        schema={episode02MarginsSchema}
        defaultProps={{
          brandHandle: "@younisobed82",
          brandTitle: "مطور ومستشار أودو",
          enableAudio: true,
          enableVoiceover: true,
          voiceoverFile: "audio/odoo20_sales/ep02_scene1.mp3",
        }}
      />
      <Composition
        id="Odoo-Explainer-WhatIsOdoo"
        component={OdooExplainerWhatIsOdoo}
        durationInFrames={EXPLAINER_TIMELINE.totalFrames}
        fps={EXPLAINER_TIMELINE.fps}
        width={1080}
        height={1920}
        schema={odooExplainerWhatIsOdooSchema}
        defaultProps={{
          brandHandle: "@younisobed82",
          brandTitle: "مطور ومستشار أودو",
          enableAudio: true,
          enableVoiceover: false,
          voiceoverFile: "audio/odoo_intro/voiceover_mastered.wav",
        }}
      />
    </>
  );
};
