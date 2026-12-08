# سيناريو ريلز: وداعاً this.env — من Environment إلى Plugins في OWL 3

- **المسار:** عوالم وميزات Odoo 20 والممارسات المعمارية — OWL Migration
- **الجمهور المستهدف:** مهندسو ومطورو ومعماريو Odoo المتقدمون
- **المدة المقترحة:** 35 - 45 ثانية
- **النمط البصري (Template):** `tech_minimalist` (خلفية داكنة مع ألوان Odoo الأرجوانية وتفاصيل نيون)
- **الأبعاد:** 1080x1920 (Vertical 9:16)
- **المرجع:** [بوست Kunjan Patel على LinkedIn](https://www.linkedin.com/posts/kunjan-patel-7261031a2_odoo-owl-owl3-share-7528428721582776320-9qLe)

---

## لوحة الألوان المرجعية (من الإنفوجرافيك)

| العنصر | الكود اللوني |
|--------|-------------|
| الخلفية الرئيسية | `#F3ECF9` (lavender فاتح) أو `#0A0A0A` (نسختنا الداكنة) |
| اللون الأساسي (Odoo Purple) | `#714B67` |
| اللون الثانوي (أصفر ذهبي) | `#E8B100` |
| الأخضر التقني | `#10B981` |
| نص أبيض | `#FFFFFF` |
| خلفية الكود | `#1E1E2E` |

---

## تفاصيل المشاهد الأربعة

### المشهد 1: الهوك الصادم (Hook)
- **الزمن:** 00:00 - 00:08
- **النص الصوتي (VO):**
  > "في Odoo 20 مع OWL 3، أودو حذفت أهم حاجة كان يعتمد عليها كل مطور: `this.env`! لو انت لسه بتستخدم `useSubEnv` و `useEnv` في الكود بتاعك، الكود ده ما بقاش يشتغل! والبديل؟ أقوى بمراحل."
- **العناصر البصرية:**
  - شاشة كود داكنة تظهر `this.env` بخط كبير وواضح.
  - علامة حذف حمراء (❌) تشطب على `this.env` بحركة درامية.
  - Glitch أرجواني ينقل الشاشة مع ظهور شعار OWL 3 المتوهج.
  - عنوان بارز: **`this.env` — REMOVED** بتوهج أحمر يتحول إلى أخضر مع ظهور كلمة **Plugins**.
- **المؤثرات الصوتية (SFX):**
  - صوت تشويش كهربائي (Glitch SFX) عند الحذف، متبوع بـ Whoosh انسيابي وصوت Ding رقمي.

---

### المشهد 2: المقارنة التقنية (Before & After)
- **الزمن:** 00:08 - 00:22
- **النص الصوتي (VO):**
  > "قبل كذا في OWL 2، المكونات كانت تتشارك البيانات عبر `useSubEnv`، والمكون الابن يوصل لها عبر `this.env`. في OWL 3 الجديد، أودو اعتمدت معمارية Plugins! تعرّف Plugin مخصص، توفره للشجرة بـ `providePlugins`، وتوصل له صريح بـ `usePlugin`. لا Implicit Access، لا Magic Globals!"
- **العناصر البصرية:**
  - شاشة منقسمة (Split View) بنفس تصميم الإنفوجرافيك:
    - **الجانب الأيمن (OWL 2 — القديم):**
      ```javascript
      // Parent Component setup()
      const someState = ...;
      useSubEnv({ dashboardState: someState });
      
      // Child Component
      const data = this.env.dashboardState;
      ```
      مع وميض أحمر يوضح الـ Implicit Dependency.
    - **الجانب الأيسر (OWL 3 — الجديد):**
      ```javascript
      // Plugin Definition
      class DashboardPlugin extends Plugin {
        state = ...;
      }
      
      // Parent: providePlugins([DashboardPlugin]);
      // Child: usePlugin(DashboardPlugin);
      ```
      مع توهج أخضر نيون يوضح الـ Explicit & Type-Safe Access.
  - سهم "Migration" متحرك من اليمين لليسار.
- **المؤثرات الصوتية (SFX):**
  - صوت نقرات كيبورد ميكانيكي عند ظهور كل سطر كود، مع Pop خفيف عند ظهور الكلمات المفتاحية.

---

### المشهد 3: الزبدة المعمارية (Architectural Insight)
- **الزمن:** 00:22 - 00:34
- **النص الصوتي (VO):**
  > "الدرس المعماري: الموضوع مش مجرد تغيير اسم دالة! هذا تحول فكري كامل. بدل ما المكونات تعتمد على Environment مشترك مفتوح لكل شيء، الآن كل Plugin محدد المسؤولية، Type-Safe، وقابل للاختبار بسهولة. Services في Odoo بتتحول إلى Global Plugins."
- **العناصر البصرية:**
  - ظهور أربع شارات معمارية متحركة واحدة تلو الأخرى:
    1. 🧩 `Replace env → Plugins`
    2. ⚙️ `useSubEnv() → providePlugins()`
    3. `</> useEnv() → usePlugin()`
    4. 💡 `Rethink Dependencies`
  - كل شارة تظهر بحركة Slide + Bounce مع Glow أرجواني.
  - رسم بياني مبسط يوضح الفرق: دائرة كبيرة واحدة (env) تتفكك إلى دوائر صغيرة منفصلة (plugins) كل واحدة بلون مختلف.
- **المؤثرات الصوتية (SFX):**
  - صوت Riser صاعد يليه Pop مع كل شارة، وSub-bass Drop عند اكتمال الأربع شارات.

---

### المشهد 4: الـ CTA والحفظ (Call to Action)
- **الزمن:** 00:34 - 00:42
- **النص الصوتي (VO):**
  > "لو بتبني Odoo 20 Modules أو تهاجر من الإصدارات القديمة، هذا أول شيء تفهمه. احفظ الريل ده كمرجع سريع، وشيره لزميلك الـ Odoo Developer!"
- **العناصر البصرية:**
  - أيقونة الحفظ (Bookmark) تنبض وتطير نحو زاوية الشاشة.
  - هاشتاقات متحركة تظهر بشكل متتالي: `#Odoo20` `#OWL3` `#OdooMigration` `#FrontendDevelopment`
  - بطاقة هوية عصرية بملامح المهندس يونس وهوية Odoo Architecture.
  - زر متابعة (Follow) ينقر بحركة ارتدادية ناعمة.
- **المؤثرات الصوتية (SFX):**
  - صوت نقرة ناعمة (Tick/Click) مع Ding مهدئ وانخفاض تدرجي للموسيقى.

---

## ملخص التحويلات (Quick Reference Card)

| OWL 2 (القديم) | OWL 3 (الجديد) |
|----------------|----------------|
| `this.env` | ❌ REMOVED |
| `useSubEnv()` | `providePlugins()` |
| `useEnv()` | `usePlugin()` |
| Odoo Services | Global Plugins |
| Implicit Shared State | Explicit Plugin Access |

---

## ملاحظات الإنتاج
- الألوان تطابق الإنفوجرافيك الأصلي (أرجواني Odoo + ذهبي + خلفية فاتحة) مع تكييفها للخلفية الداكنة.
- الكود يظهر بخط `monospace` بنفس الأسلوب.
- شعار البومة (Odoo OWL) يظهر في بداية ونهاية الريل.
- الإنفوجرافيك المرجعي محفوظ في: `D:\motion_graphics_reels\references\owl2_to_owl3_linkedin.png`
