export interface ExplainerCaptionCue {
  start: number;
  end: number;
  text: string;
  highlight?: string;
}

export interface SceneTiming {
  id:
    | "s1_hook_erp"
    | "s2_appstore"
    | "s3_realtime_sync"
    | "s4_history_compare"
    | "s5_who_needs_it"
    | "s6_outro";
  label: string;
  from: number;
  duration: number;
}

export const EXPLAINER_FPS = 30;
export const EXPLAINER_TRANSITION_FRAMES = 10;

// Placeholder estimated timings (~80s total = 2400 frames at 30fps).
// Will be locked dynamically to sections.json / words.json once voiceover is transcribed.
export const EXPLAINER_SCENES: Record<SceneTiming["id"], SceneTiming> = {
  s1_hook_erp: {
    id: "s1_hook_erp",
    label: "ما هو ERP و Odoo؟",
    from: 0,
    duration: 510,
  },
  s2_appstore: {
    id: "s2_appstore",
    label: "متجر تطبيقات شركتك",
    from: 500,
    duration: 390,
  },
  s3_realtime_sync: {
    id: "s3_realtime_sync",
    label: "التكامل اللحظي",
    from: 880,
    duration: 420,
  },
  s4_history_compare: {
    id: "s4_history_compare",
    label: "التاريخ والمقارنة",
    from: 1290,
    duration: 480,
  },
  s5_who_needs_it: {
    id: "s5_who_needs_it",
    label: "لمن يناسب النظام؟",
    from: 1760,
    duration: 420,
  },
  s6_outro: {
    id: "s6_outro",
    label: "الخلاصة والتفاعل",
    from: 2170,
    duration: 230,
  },
};

export const EXPLAINER_TIMELINE = {
  fps: EXPLAINER_FPS,
  transitionFrames: EXPLAINER_TRANSITION_FRAMES,
  // 510 + 390 + 420 + 480 + 420 + 230 - (5 * 10) = 2400 frames (80.0s)
  totalFrames: 2400,
  scenes: EXPLAINER_SCENES,
} as const;

export const EXPLAINER_SCENE_LIST: SceneTiming[] = [
  EXPLAINER_SCENES.s1_hook_erp,
  EXPLAINER_SCENES.s2_appstore,
  EXPLAINER_SCENES.s3_realtime_sync,
  EXPLAINER_SCENES.s4_history_compare,
  EXPLAINER_SCENES.s5_who_needs_it,
  EXPLAINER_SCENES.s6_outro,
];

export const EXPLAINER_CAPTIONS: ExplainerCaptionCue[] = [
  {
    start: 10,
    end: 175,
    text: "تسمع كثير عن نظام Odoo وعن كلمة ERP، بس وش هم بالضبط؟",
    highlight: "Odoo",
  },
  {
    start: 180,
    end: 340,
    text: "كلمة ERP معناها نظام واحد يجمع كل أقسام شركتك في مكان واحد",
    highlight: "ERP",
  },
  {
    start: 345,
    end: 500,
    text: "بدون نظام: الكاشير والمخزن في ملف Excel والمحاسبة منفصلة.. وهنا يجي دور Odoo",
    highlight: "ملف Excel",
  },
  {
    start: 515,
    end: 700,
    text: "فكرة Odoo تشبه متجر التطبيقات في جوالك، لكن لشركتك",
    highlight: "متجر التطبيقات",
  },
  {
    start: 705,
    end: 880,
    text: "تبدأ بس بالتطبيقات اللي تحتاجها اليوم، وتضيف الباقي مع نموك",
    highlight: "تضيف الباقي",
  },
  {
    start: 895,
    end: 1085,
    text: "والقوة الحقيقية إنها كلها مربوطة في قاعدة بيانات واحدة",
    highlight: "قاعدة بيانات واحدة",
  },
  {
    start: 1090,
    end: 1290,
    text: "بيعة واحدة تنقّص المخزن وتصدر الفاتورة وتسجّل الربح في نفس اللحظة",
    highlight: "في نفس اللحظة",
  },
  {
    start: 1305,
    end: 1520,
    text: "بدأ في بلجيكا سنة 2005 لين صار اليوم ينافس SAP و Oracle",
    highlight: "SAP و Oracle",
  },
  {
    start: 1525,
    end: 1760,
    text: "يجي بنسخة Community مجانية، ونسخة Enterprise متكاملة للشركات",
    highlight: "Enterprise",
  },
  {
    start: 1775,
    end: 1965,
    text: "يستخدمه المحل والمطعم، شركات الخدمات والمقاولات، والمصانع الكبرى",
    highlight: "المصانع الكبرى",
  },
  {
    start: 1970,
    end: 2170,
    text: "لو مشروعك بسيط فملف Excel يكفيك، لكن مع التشتت Odoo استثمارك الصح",
    highlight: "استثمارك الصح",
  },
  {
    start: 2185,
    end: 2385,
    text: "احفظ المقطع وأرسله لأي صاحب مشروع، واكتب لي وش أكثر قسم متعبك؟",
    highlight: "احفظ المقطع",
  },
];
