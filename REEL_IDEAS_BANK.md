# 🎬 Reel Ideas & Visual Metaphors Bank (`REEL_IDEAS_BANK.md`)

> **Core Rule:** Never reuse the same 4-scene template back-to-back, and **NEVER** mix random colors mid-video.
> 1. **Lock ONE `BrandIdentity`** from `templates/brand_identities.json` per video (`younis_editorial`, `satr_teal_gold`, `espresso_luxury`, or `odoo_enterprise`).
> 2. **Pick 5–8 diverse visual metaphors** from this bank so every Reel feels fresh, surprising, and story-driven.

---

## 1. Visual Metaphors & Scene Library (`templates/scene_library.py`)

| # | Scene / Metaphor | Method in `scene_library.py` | Best Used For | Inspired By |
|---|---|---|---|---|
| 1 | **Stacked Pain Chat + Counter Badge** | `draw_chat_pain_stack` | Showing repetitive manual work (`×12`, `×47`) & `0%` context loss | Reel 1 (`DgKPQdABz19`) |
| 2 | **Live Chat Typing Hook** | `draw_chat_typing_hook` | Client/team request (`يكتب...` -> message bubble) + bold hook question | Reel 2 (`DgFSICet5r_`) |
| 3 | **Isometric 3D Workspace** | `draw_isometric_workspace` | Explaining system architecture (`Instructions`, `Knowledge`, `Skills`, `Modules`) | Reel 1 (`DgKPQdABz19`) |
| 4 | **Split-Screen Comparison** | `draw_split_comparison` | `الطريقة التقليدية` vs `الطريقة الذكية` (or Before/After with calendar/time) | Both Reels |
| 5 | **Document-to-Project Drop** | `draw_doc_pipeline_drop` | Showing files/data flowing automatically into a central system/project | Reel 1 (`DgKPQdABz19`) |
| 6 | **Checklist + `×1` / `مرة واحدة` Badge** | `draw_checklist_badge_card` | One-time setup, rules, or SOPs that run automatically forever | Reel 1 (`DgKPQdABz19`) |
| 7 | **Plugin / Feature Selector** | `draw_plugin_selector_card` | Showcasing tools, Odoo modules, or AI skills with `New` badges + cursor click | Reel 1 (`DgKPQdABz19`) |
| 8 | **Interactive Phone Mockup** | `draw_phone_mockup_interactive` | Live UI demo, slider/toggle interaction, and floating callout pills | Reel 2 (`DgFSICet5r_`) |
| 9 | **WhatsApp / System Notification** | `draw_notification_toast_over_phone` | Instant automation result (order created, invoice sent, alert fired) | Reel 2 (`DgFSICet5r_`) |
| 10 | **Comment Keyword CTA Card** | `draw_comment_keyword_cta` | High-conversion CTA (`اكتب في الكومنت` + giant keyword pill + 3-item DM value card) | Reel 2 (`DgFSICet5r_`) |
| 11 | **Bookmark / Follow CTA** | `draw_bookmark_follow_cta` | Clean save/follow ending with animated cursor click | Both Reels |
| 12 | **Arch / Radial / Slide Transitions** | `apply_transition` | Dynamic scene-to-scene transitions (`arch_wipe`, `radial_wipe`, `slide_push`) | Reel 1 (`DgKPQdABz19`) |
| 13 | **Strikethrough Reframing Card** | Remotion `StrikethroughCard` | Showing old pain (`API KEY`) crossed out with animated line & replaced by pill | `ig_DgQOEUVBARz` |
| 14 | **Swipeable Feature Carousel + Dots** | Remotion `CarouselCards` | Multi-tool/feature showcase (`02 FRAMES`, `04 STORYBOARD`) with pagination dots | `ig_DgQOEUVBARz` |
| 15 | **Code Highlight + Floating Callout** | Remotion `CodeZoomCallout` | Code editor (`main.dart` / `server.js`) with orange line highlight or hand-drawn oval | `ig_DgFeKEaSKzj`, `ig_Dfb_8N2upIV` |
| 16 | **Live Typing Form + Real-time Checklist** | Remotion `InteractiveFormScene` | Typing input char-by-char while validation checklist turns green + angled sticky note | `ig_Df9isg3NzYz` |
| 17 | **Top Counter (`02/20`) + Segmented Progress** | Remotion `CounterFrameScene` | Rapid-fire listicle (`20` tips) inside fixed browser mockup + bottom dashed progress | `ig_Df143kyhoPn` |
| 18 | **GitHub/Web Zoom + Hand Underline** | Remotion `WebZoomHighlight` | Real page capture with zoomed floating card, dark pill tags, and hand-drawn underline | `ig_DfzUaJ1j38v` |
| 19 | **Dark-to-Light Polarity Flip + Flow Nodes** | Remotion `PolarityFlowScene` | Problems on dark/orange canvas with animated dotted node arrows, flipping to light on fix | `ig_Dfb_8N2upIV` |
| 20 | **Dashboard + Floating Side Pills & 3D Gauges** | Remotion `DashboardPillsScene` | Tablet/laptop UI with stacked side pills popping out and gauge/tank metrics (`16:9`/`9:16`) | `yt_ZpYJH6ZUrb0` |
| 21 | **Bento Tool Grid + Check Pills** | Remotion `BentoGridScene` | 2x3 numbered dark bento cards (`01..06`) with icon badges + bottom check pills | `ig_Df0KjkJmbhn` |
| 22 | **AI Interview Chat + Glowing Idea Box** | Remotion `InterviewChatScene` | Sequential dark question rows with accent dots leading to highlighted idea summary | `ig_Df0KjkJmbhn` |
| 23 | **Code-to-Frames-to-MP4 Export Timeline** | Remotion `ExportTimelineScene` | TSX/HTML code snippet + 3-frame filmstrip thumbnails + animated export progress bar | `ig_Df0KjkJmbhn` |
| 24 | **Step Badge + Tool Grid Light-Up (`0/5` -> `5/5`)** | Remotion `ToolGridStepScene` | Step-by-step tool/stack breakdown where each icon lights up as spoken + black step pill | `DgN0FcpxzAv` |
| 25 | **Finder Folder Tree + Eye Access Checklist** | Remotion `FinderTreeScene` | Explaining project/system folder structure (`raw-footage`, `references`, `exports`) | `DgN0FcpxzAv` |
| 26 | **Top 3-Step Horizontal Stepper + Yellow Caption Pill** | Remotion `TopStepperOverlay` | Keeping viewers oriented in 3-phase tutorials (`GitHub -> File -> Claude`) | `DgNcQsKIGMo` |
| 27 | **Dual-Icon Dashed Transfer + Security Shield Card** | Remotion `IconTransferAndShield` | Showing system-to-system sync (`Claude <-> GitHub`) + high-contrast warning card | `DgNcQsKIGMo` |
| 28 | **3D Isometric Exploded Brand Stack** | Remotion `ExplodedBrandStack` | Separating 3 tilted Z-layers (`ألواني`, `خطي`, `لوغوي`) with floating callout pills | `DgIVJK4DoiG` |
| 29 | **Design-Tool Selection Box Headline + Voice Waveform** | Remotion `SelectionHeadlineWave` | Framing key Arabic words in Figma-style corner-handle boxes + live AI voice bars | `DgIVJK4DoiG` |
| 30 | **147-Item Matrix Grid -> Viral Winner + Bar Chart** | Remotion `MatrixToWinnerScene` | Showing scale/scraping (147 items) then zooming into 1 standout result + KPI bar | `DgNtydmyZcI` |
| 31 | **10-Spoke Radial Mind Map** | Remotion `RadialMindMapScene` | Central topic node branching into 8–10 black-pill angles (`سؤال`, `خرافة`, `أرقام`...) | `DgNtydmyZcI` |
| 32 | **30-Day Content Calendar Grid + Keyword DM CTA** | Remotion `CalendarAndDmCta` | Monthly schedule filling with mint/brand dots + `علّق [كلمة]` DM preview card | `DgNtydmyZcI` |

---

## 3. External Asset & Reference Sources
- **Icons & 3D Graphics:** [Iconscout](https://iconscout.com/) (3D icons, illustrations, Lottie) & [Flaticon](https://www.flaticon.com/) (free SVG/PNG flat & color icons).
- **Pre-made Motion Clips (`remotion_studio/public/overlays/`):** EasyMotion MP4 sequences (charts, flowcharts, code reveals, network hubs, follow cards) ready for `<OffthreadVideo>`.
- **Local Reference Archive (`D:\motion_graphics_reels\reference_reels\`):** Downloaded reference videos + contact sheets (`sheets/*.jpg`) for visual inspiration.

---

## 2. 20+ Proven Reel Storyboard Recipes (Mix & Match)

### Category A: AI & Automation Workflows
1. **"Stop Repeating Yourself"**: `chat_pain_stack` (×47) -> `0%` progress bar -> `isometric_workspace` -> `doc_pipeline_drop` -> `checklist_badge_card` -> `bookmark_follow_cta`
2. **"Client Request to Live System"**: `chat_typing_hook` -> `split_comparison` (ugly vs pro) -> `phone_mockup_interactive` -> `notification_toast_over_phone` -> `comment_keyword_cta`
3. **"Before You Sleep vs Morning Digest"**: `plugin_selector_card` -> `checklist_badge_card` (Scheduled 8:00 AM) -> `notification_toast_over_phone` -> `split_comparison` -> `bookmark_follow_cta`
4. **"One Prompt, Full App"**: `chat_typing_hook` -> `terminal_code_diff` -> `phone_mockup_interactive` -> `metric_kpi` -> `comment_keyword_cta`

### Category B: Odoo ERP & Business Systems
5. **"Manual Excel vs Odoo Automation"**: `split_comparison` (Day 1..Day 30 vs 1-click) -> `doc_pipeline_drop` -> `notification_toast_over_phone` (SO/Invoice ready) -> `metric_kpi` (94% faster) -> `bookmark_follow_cta`
6. **"Odoo 19/20 Hidden Feature"**: `plugin_selector_card` -> `hero_mac_window` -> `checklist_badge_card` -> `comment_keyword_cta`
7. **"Why Projects Fail Without Structure"**: `chat_pain_stack` -> `isometric_workspace` (Accounting + Inventory + HR) -> `doc_pipeline_drop` -> `bookmark_follow_cta`
8. **"Instant WhatsApp Order from Website"**: `phone_mockup_interactive` -> `notification_toast_over_phone` -> `hero_mac_window` (Odoo SO created) -> `comment_keyword_cta`

### Category C: Developer & Engineering Tips
9. **"3 Mistakes Slowing Down Your Code"**: `chat_pain_stack` -> `terminal_code_diff` -> `metric_kpi` -> `bookmark_follow_cta`
10. **"How I Built This Tool in 10 Minutes"**: `chat_typing_hook` -> `isometric_workspace` -> `plugin_selector_card` -> `phone_mockup_interactive` -> `comment_keyword_cta`
