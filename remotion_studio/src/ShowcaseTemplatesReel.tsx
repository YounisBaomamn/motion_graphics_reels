import React from "react";
import { AbsoluteFill, Sequence, useVideoConfig } from "remotion";
import { z } from "zod";
import { BRAND_IDENTITIES, BrandId } from "./brandIdentities";
import { loadArabicFonts } from "./fonts";
import { StrikethroughCardScene } from "./scenes/StrikethroughCardScene";
import { CarouselCardsScene } from "./scenes/CarouselCardsScene";
import { CodeZoomCalloutScene } from "./scenes/CodeZoomCalloutScene";
import { InteractiveFormScene } from "./scenes/InteractiveFormScene";
import { CounterFrameScene } from "./scenes/CounterFrameScene";
import { WebZoomHighlightScene } from "./scenes/WebZoomHighlightScene";
import { PolarityFlowScene } from "./scenes/PolarityFlowScene";
import { DashboardPillsScene } from "./scenes/DashboardPillsScene";
import { BentoGridScene } from "./scenes/BentoGridScene";
import { InterviewChatScene } from "./scenes/InterviewChatScene";
import { ExportTimelineScene } from "./scenes/ExportTimelineScene";

loadArabicFonts();

export const showcaseSchema = z.object({
  brand: z.enum([
    "younis_editorial",
    "satr_teal_gold",
    "espresso_luxury",
    "odoo_enterprise",
  ]),
  springPreset: z.enum(["snappy", "smooth", "bouncy"]),
});

export type ShowcaseProps = z.infer<typeof showcaseSchema>;

const SPRINGS = {
  snappy: { damping: 18, stiffness: 180, mass: 0.9 },
  smooth: { damping: 24, stiffness: 120, mass: 1 },
  bouncy: { damping: 12, stiffness: 190, mass: 0.85 },
};

export const ShowcaseTemplatesReel: React.FC<ShowcaseProps> = ({
  brand,
  springPreset,
}) => {
  const { width, height } = useVideoConfig();
  const isPortrait = height > width;
  const palette = BRAND_IDENTITIES[brand as BrandId] ?? BRAND_IDENTITIES.younis_editorial;
  const springConfig = SPRINGS[springPreset];

  const sceneDur = 90;

  return (
    <AbsoluteFill
      style={{
        backgroundColor: palette.bgPrimary,
        backgroundImage: `radial-gradient(${palette.dotGrid} 1.5px, transparent 1.5px)`,
        backgroundSize: "34px 34px",
      }}
    >
      {/* 1. Strikethrough Reframing Card */}
      <Sequence durationInFrames={sceneDur}>
        <StrikethroughCardScene
          palette={palette}
          springConfig={springConfig}
          oldLabel="API KEY مدفوع"
          newPill="بنفس رصيدك المجاني"
          headline="بدون ما تفتح المتصفح"
          subline="أتمتة كاملة من داخل الشات مباشرة"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 2. Swipeable Feature Carousel */}
      <Sequence from={sceneDur} durationInFrames={sceneDur}>
        <CarouselCardsScene
          palette={palette}
          springConfig={springConfig}
          headerEyebrow="4 أدوات مدمجة"
          headerTitle="تقدر تعمل بيها إيه من جوا الشات؟"
          items={[
            {
              badge: "01 • FRAMES → VIDEO",
              title: "حرك أي صورة لفيديو",
              desc: "من أول فريم لآخر فريم بسلاسة",
              footerTag: "flow_frames_to_video()",
            },
            {
              badge: "02 • STORYBOARD",
              title: "تخطيط مشاهد كاملة",
              desc: "مخرج كامل شغال جوا نظامك",
              footerTag: "flow_storyboard_director()",
            },
            {
              badge: "03 • EXPORT",
              title: "تصدير بجودة سينمائية",
              desc: "جاهز للنشر فوراً 9:16 و 16:9",
              footerTag: "render_master_reel()",
            },
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 3. Code Highlight + Hand-drawn Oval */}
      <Sequence from={sceneDur * 2} durationInFrames={sceneDur}>
        <CodeZoomCalloutScene
          palette={palette}
          springConfig={springConfig}
          fileName="src/server.ts"
          codeLines={[
            "const app = createApp();",
            "app.post('/webhook', (req) => {",
            "  const payload = req.body.text;",
            "  return processSync(payload);",
            "});",
          ]}
          highlightLineIndex={3}
          calloutTitle="نقطة المعالجة الأساسية"
          calloutDesc="استبدل الإدخال اليدوي بمعالج فوري داخل السيرفر"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 4. Interactive Live Form + Sticky Note */}
      <Sequence from={sceneDur * 3} durationInFrames={sceneDur}>
        <InteractiveFormScene
          palette={palette}
          springConfig={springConfig}
          formTitle="حساب جديد"
          stickyNoteText="وضّح الشروط قبل ما يغلط!"
          samplePassword="Younis#2026"
          checklistLabels={[
            "8 خانات على الأقل",
            "حرف إنجليزي كبير",
            "رقم واحد على الأقل",
            "رمز خاص (# @ !)",
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 5. Top Counter + Segmented Progress */}
      <Sequence from={sceneDur * 4} durationInFrames={sceneDur}>
        <CounterFrameScene
          palette={palette}
          springConfig={springConfig}
          totalSteps={9}
          slides={[
            {
              category: "اللون والخط",
              title: "عنوان بألوان متدرجة",
              exampleHeader: "تدرج نظيف ومتزن",
              exampleBody: "تجنب التدرجات المكررة واختر هوية موحدة",
            },
            {
              category: "شكل الواجهة",
              title: "ثلاث كروت بصف",
              exampleHeader: "توزيع بصري مريح",
              exampleBody: "مسافات ثابتة (16px / 24px) بدون عشوائية",
            },
            {
              category: "النص والتفاصيل",
              title: "حبيبات عالتدرج",
              exampleHeader: "GRAIN + GRADIENT",
              exampleBody: "طبقة Texture خفيفة تعطي عمق احترافي",
            },
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 6. Web/GitHub Zoom + Hand-drawn Underline */}
      <Sequence from={sceneDur * 5} durationInFrames={sceneDur}>
        <WebZoomHighlightScene
          palette={palette}
          springConfig={springConfig}
          headlinePrefix="ألوان وخطوط"
          headlineHighlight="متناسقة"
          repoUrl="github.com/younis/motion-skills"
          cardTitle="Frontend Design Skill"
          cardBody="توجيه بصري متكامل يحدد الهوية والخطوط والتباعدات قبل كتابة أي سطر كود."
          floatingTags={["ألوان", "خطوط", "تناسق", "سرعة"]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 7. Dark-to-Light Polarity Flip + Flow Nodes */}
      <Sequence from={sceneDur * 6} durationInFrames={sceneDur}>
        <PolarityFlowScene
          palette={palette}
          springConfig={springConfig}
          stepNumber="1"
          problemTitle="حماية مفاتيح الربط"
          problemDesc="خطر: تسريب المفتاح مباشرة داخل واجهة المتصفح!"
          solutionTitle="الحل: Server Vault"
          solutionDesc="المفاتيح معزولة بالكامل في السيرفر ولا تصل للمتصفح"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 8. Dashboard + Side Pills + Animated Gauges */}
      <Sequence from={sceneDur * 7} durationInFrames={sceneDur}>
        <DashboardPillsScene
          palette={palette}
          springConfig={springConfig}
          title="لوحة مركزية لكل عملياتك"
          sidePills={["محطاتك", "مبيعاتك", "التقارير الفورية"]}
          gauges={[
            { label: "معدل الإنجاز", percent: 92 },
            { label: "سرعة التنفيذ", percent: 85 },
            { label: "دقة البيانات", percent: 98 },
          ]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 9. Bento Tool Grid + Check Pills */}
      <Sequence from={sceneDur * 8} durationInFrames={sceneDur}>
        <BentoGridScene
          palette={palette}
          springConfig={springConfig}
          titlePrefix="أدوات تساعدك"
          titleHighlight="6"
          tools={[
            { num: "01", label: "grill-me" },
            { num: "02", label: "frontend-design" },
            { num: "03", label: "Figma MCP" },
            { num: "04", label: "Playwright MCP" },
            { num: "05", label: "Remotion" },
            { num: "06", label: "skill-creator" },
          ]}
          bottomPills={["توجيه", "مراجعة"]}
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 10. AI Interview Questions Chat Card */}
      <Sequence from={sceneDur * 9} durationInFrames={sceneDur}>
        <InterviewChatScene
          palette={palette}
          springConfig={springConfig}
          headlinePrefix="يسألك"
          headlineHighlight="أسئلة"
          toolName="grill-me"
          questions={[
            "مين الجمهور اللي بتكلمه؟",
            "إيه الإحساس اللي عايزه يوصل؟",
            "عندك ألوان أو مراجع؟",
          ]}
          ideaLabel="فكرتك"
          ideaResult="موقع متجر عصري ودافئ وبسيط"
          isPortrait={isPortrait}
        />
      </Sequence>

      {/* 11. Code-to-Frames-to-MP4 Export Timeline */}
      <Sequence from={sceneDur * 10} durationInFrames={sceneDur}>
        <ExportTimelineScene
          palette={palette}
          springConfig={springConfig}
          headlinePrefix="وتصديرها"
          headlineHighlight="MP4"
          codeSnippet={[
            '<Sequence durationInFrames={90}>',
            '  <h1>مخبز بلدي</h1>',
            '</Sequence>',
          ]}
          frameLabels={["المشهد 1", "المشهد 2", "المشهد 3"]}
          exportLabel="جاري التصدير بجودة 1080p"
          isPortrait={isPortrait}
        />
      </Sequence>
    </AbsoluteFill>
  );
};
