# Motion Graphics & Reels Studio 🎬

استوديو متكامل لإنتاج مقاطع الريلز والموشن جرافيك (عمودي `9:16` وأفقي `16:9`) بدعم كامل للغة العربية (RTL)، ومزامنة الكلمات مع الصوت، والمؤثرات الصوتية، باستخدام **Remotion 4** ووكلاء الذكاء الاصطناعي.

---

## 🚀 التشغيل السريع (Quick Start)

### 1. المتطلبات الأساسية على جهازك
تأكد من تثبيت الأدوات التالية:
- **Node.js** (الإصدار 18 أو أحدث) — لتشغيل Remotion Studio.
- **Git** — لسحب المشروع.
- **Python 3.10+ & FFmpeg** *(اختياري — فقط إذا كنت ستستخدم سكربتات معالجة الصوت ومزامنة النصوص التلقائية مثل `scripts/sync_audio_to_remotion.py`)*.

### 2. سحب المشروع وتثبيت الحزم
```bash
git clone https://github.com/YounisBaomamn/motion_graphics_reels.git
cd motion_graphics_reels/remotion_studio
npm install
```

### 3. تشغيل المعاينة المباشرة (Remotion Studio)
```bash
npx remotion studio --port 3000
```
سيفتح الاستوديو في المتصفح على `http://localhost:3000` حيث يمكنك معاينة جميع القوالب والمقاطع وتعديل النصوص والألوان مباشرة.

### 4. تصدير الفيديو (Render)
```bash
npx remotion render <Composition-ID> out/video.mp4
```

---

## 🤖 المهارات المدمجة للذكاء الاصطناعي (Zero Setup!)

لا تحتاج لتثبيت أي مهارات يدويًا! جميع المهارات وقواعد التصميم مدمجة مسبقًا داخل المستودع في:
- `.agents/skills/motion-graphics-reels/` — نظام إنتاج الريلز العربي، قواعد الـ RTL، الـ Style DNA، والمؤثرات الصوتية.
- `.agents/skills/remotion-*` — مهارات Remotion الرسمية (Best Practices, Markup, Interactivity, Studio, Render).
- `AGENTS.md` — التعليمات الأساسية للمشروع.
- `external_skills/` — مراجع إضافية (`antigravitymotion` و `motion-graphics-skill`).

بمجرد فتح مجلد المشروع في **Antigravity** (أو **Cursor** / **Claude Code**)، سيتعرف الوكيل تلقائيًا على المهارات والقوالب. كل ما عليك فعله هو إعطاؤه فكرة الفيديو أو السكربت!

---

## 📂 هيكل المشروع
- `remotion_studio/` — محرك الإنتاج الأساسي (React / TypeScript / Remotion 4).
- `assets/fonts/` — الخطوط العربية الجاهزة.
- `assets/sfx/` — المؤثرات الصوتية الأساسية (Whoosh, Pop, Click, إلخ).
- `templates/` — هويات بصرية (`brand_identities.json`) ومكتبة مشاهد.
- `scripts/` — سكربتات مساعدة لمزامنة الصوت (`sync_audio_to_remotion.py`) وتوليد الخامات (`generate_textures.py`).
- `ANIMATION_STYLES_CATALOG.md` — كتالوج أنماط الحركة الجاهزة.
