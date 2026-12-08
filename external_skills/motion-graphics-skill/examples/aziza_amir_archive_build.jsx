/*  Aziza Amir — archive-board motion (motion-graphics-skill · Bisho brand · archive style)
    Grammar of the reference video: fixed paper desk, documents rise from below into folders,
    photos in plastic sleeves, folder-tab date/name tags typed on, highlight sweeps that follow
    the voice, punch-in zooms, white paper-swing between boards, a never-still camera.
    Colours: white paper + faint black grid, black / red only, B&W photos.
    Run: File › Scripts › Run Script File… › build_aziza.jsx (keep motion_kit.jsx + media/ next to it).
    Re-running replaces the "Aziza Amir – Motion" folder.
*/
#include "motion_kit.jsx"

(function () {
    var DIR = File($.fileName).parent.fsName;
    var W = 1920, H = 1080, FPS = 50, DUR = 24;
    var RED = MK.BRAND.red, RED_L = MK.BRAND.redLight, INK = MK.BRAND.ink;
    var LOG = [];

    // ---------- clean previous build ----------
    var FOLDER_NAME = "Aziza Amir – Motion";
    for (var i = app.project.numItems; i >= 1; i--) {
        var it = app.project.item(i);
        if (it instanceof FolderItem && it.name === FOLDER_NAME) {
            for (var j = it.numItems; j >= 1; j--) { try { it.item(j).remove(); } catch (e) {} }
            it.remove();
        }
    }
    var FOLDER = app.project.items.addFolder(FOLDER_NAME);
    var comp = app.project.items.addComp("00 MAIN – Aziza Amir", W, H, 1, DUR, FPS);
    comp.parentFolder = FOLDER; comp.bgColor = [1, 1, 1]; comp.motionBlur = true;
    comp.shutterAngle = 200;

    var CACHE = {};
    function foot(name) {
        if (!CACHE[name]) {
            CACHE[name] = app.project.importFile(new ImportOptions(File(DIR + "/media/" + name)));
            CACHE[name].parentFolder = FOLDER;
        }
        return CACHE[name];
    }

    // parent WITHOUT After Effects' transform compensation (a parent that already has rotation keys
    // would otherwise give every child a hidden counter-rotation in Orientation → tilted text)
    function P(child, parent) {
        try { child.setParentWithJump(parent); } catch (e) { child.parent = parent; }
    }

    // ---------- geometry helpers ----------
    // child position = parent's anchor + offset (works for nulls, footage, text and shapes)
    function at(parent, dx, dy, z) {
        var a = parent ? parent.transform.anchorPoint.value : [W / 2, H / 2, 0];
        return [a[0] + dx, a[1] + dy, (a.length > 2 ? a[2] : 0) + (z || 0)];
    }
    var BOARD_LAYERS = [];
    function track(L) { BOARD_LAYERS.push(L); return L; }

    function boardNull(name) {
        var N = comp.layers.addNull(); N.name = name; N.threeDLayer = true;
        N.transform.anchorPoint.setValue([0, 0, 0]);
        N.transform.position.setValue([W / 2, H / 2, 0]);
        return N;
    }
    function img(file, parent, dx, dy, rot, scale, name) {
        var L = comp.layers.add(foot(file)); L.threeDLayer = true; L.motionBlur = true;
        L.name = name || file.replace(".png", "");
        if (parent) P(L, parent);
        L.transform.position.setValue(at(parent, dx, dy, 0));
        if (rot) L.transform.zRotation.setValue(rot);
        if (scale) L.transform.scale.setValue([scale, scale, 100]);
        return track(L);
    }
    function shadow(L, dist, soft) { return MK.shadow(L, dist || 9, soft || 34); }

    function rtl(T) {
        try {
            var sp = T.property("Source Text"), td = sp.value;
            try { td.direction = ParagraphDirection.DIRECTION_RIGHT_TO_LEFT; } catch (e1) {}
            sp.setValue(td);
        } catch (e) {}
    }
    // single-line text, centred on (dx, baseline dy) of parent
    function txt(str, size, weight, color, parent, dx, dy, name) {
        var T = MK.text(comp, str, { size: size, color: color || INK, weight: weight || "bold" });
        T.threeDLayer = true; T.motionBlur = true; T.name = name || str;
        if (MK.isArabic(str)) rtl(T);
        if (parent) P(T, parent);
        T.transform.position.setValue(at(parent, dx, dy, 0));
        return track(T);
    }
    // one headline line made of two words-groups (Arabic order: first part on the RIGHT)
    function line2(first, second, size, parent, cx, dy) {
        var A = txt(first, size, "bold", INK, parent, 0, dy), B = txt(second, size, "bold", INK, parent, 0, dy);
        var ra = A.sourceRectAtTime(DUR - 0.1, false), rb = B.sourceRectAtTime(DUR - 0.1, false);
        var gap = size * 0.26, total = ra.width + gap + rb.width, right = cx + total / 2;
        A.transform.position.setValue(at(parent, right - (ra.left + ra.width), dy, 0));
        B.transform.position.setValue(at(parent, right - ra.width - gap - (rb.left + rb.width), dy, 0));
        return [A, B];
    }
    // paragraph box (right-aligned Arabic body copy), centred on (dx, dy)
    function para(str, w, h, size, parent, dx, dy) {
        var T = comp.layers.addBoxText([w, h], str);
        var sp = T.property("Source Text"), td = sp.value;
        try { td.font = MK.font(str, "regular"); } catch (e) {}
        td.fontSize = size; td.fillColor = MK.hex("#1E1E1E"); td.applyFill = true; td.applyStroke = false;
        td.justification = ParagraphJustification.RIGHT_JUSTIFY;
        try { td.direction = ParagraphDirection.DIRECTION_RIGHT_TO_LEFT; } catch (e2) {}
        try { td.leading = size * 1.55; } catch (e3) {}
        sp.setValue(td);
        T.threeDLayer = true; T.name = "Body – " + str.substr(0, 18); P(T, parent);
        T.transform.opacity.setValue(82);
        var r = T.sourceRectAtTime(0, false), p = at(parent, dx, dy, 0);
        T.transform.position.setValue([p[0] - (r.left + r.width / 2), p[1] - (r.top + r.height / 2), 0]);
        return track(T);
    }
    function rule(parent, w, h, dx, dy, name) {
        var L = comp.layers.addShape(); L.name = name || "Rule"; L.threeDLayer = true;
        var c = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
        c.addProperty("ADBE Vector Shape - Rect").property("ADBE Vector Rect Size").setValue([w, h]);
        c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(MK.hex(INK));
        P(L, parent); L.transform.position.setValue(at(parent, dx, dy, 0));
        return track(L);
    }
    function rectShape(name, w, h, color, parent, dx, dy) {
        var L = comp.layers.addShape(); L.name = name; L.threeDLayer = true;
        var c = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
        c.addProperty("ADBE Vector Shape - Rect").property("ADBE Vector Rect Size").setValue([w, h]);
        c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(MK.hex(color));
        if (parent) P(L, parent);
        L.transform.position.setValue(at(parent, dx, dy, 0));
        return track(L);
    }

    /* Red highlighter that sits exactly on the words and sweeps right→left with the voice.
       Parented to the text layer itself, sized from the text's measured ink width and its font size
       (band from 0.66·size above the baseline to 0.06·size below it = measured on Lyon Arabic: it sits on the letters). */
    function highlight(T, size, t0, t1) {
        var r = T.sourceRectAtTime(DUR - 0.1, false);
        var padX = size * 0.07, w = r.width + 2 * padX, top = -0.66 * size, bot = 0.06 * size, h = bot - top;
        var L = comp.layers.addShape(); L.name = "Highlight – " + T.name; L.threeDLayer = true;
        var c = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
        var rc = c.addProperty("ADBE Vector Shape - Rect");
        rc.property("ADBE Vector Rect Size").setValue([w, h]);
        rc.property("ADBE Vector Rect Position").setValue([-w / 2, 0]);          // shape's right edge at x = 0
        c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(MK.hex(RED_L));
        P(L, T);
        L.transform.anchorPoint.setValue([0, 0, 0]);
        L.transform.position.setValue([r.left + r.width + padX, top + h / 2, 0]);   // right edge of the words
        L.moveAfter(T);                                                            // just under the text
        MK.keys(L.transform.scale, [t0, t1], [[0, 100, 100], [100, 100, 100]], { out: 18, inf: 45 });
        L.inPoint = t0;
        return track(L);
    }

    // rise from below (fast start, long soft landing) — the reference's main entrance
    function rise(L, t, dur, fromDy, rot0) {
        var p = L.transform.position, tgt = p.valueAtTime(t, false), r = L.transform.zRotation, rb = r.valueAtTime(t, false);
        MK.keys(p, [t, t + dur], [[tgt[0], tgt[1] + (fromDy || 520), tgt[2]], tgt], { out: 12, inf: 88 });
        MK.keys(r, [t, t + dur], [rb + (rot0 === undefined ? -3 : rot0), rb], { out: 20, inf: 85 });
        L.inPoint = t;
    }
    function startAt(list, t) { for (var i = 0; i < list.length; i++) list[i].inPoint = t; }

    /* Folder-tab label (date = black frame, name = red frame), white label, typed text, paperclip.
       Returns {g: group null, text: text layer}. */
    function tag(kind, str, parent, dx, dy, rot, tIn, tHl0, tHl1) {
        var frameCol = (kind === "name") ? RED : INK, size = 54;
        var G = comp.layers.addNull(); G.name = "Tag – " + str; G.threeDLayer = true;
        G.transform.anchorPoint.setValue([0, 0, 0]); P(G, parent);
        G.transform.position.setValue(at(parent, dx, dy, -2)); G.transform.zRotation.setValue(rot || 0);
        track(G);
        var T = MK.text(comp, str, { size: size, color: INK, weight: "bold" });
        T.threeDLayer = true; rtl(T); T.name = "Tag text – " + str;
        var r = T.sourceRectAtTime(0, false);
        var lw = r.width + 64, lh = size * 1.32, fw = lw + 22, fh = lh + 22;
        var tab = rectShape("Tag tab", 120, 30, frameCol, G, -fw / 2 + 78, -fh / 2 - 12);
        var fr = rectShape("Tag frame", fw, fh, frameCol, G, 0, 0);
        var lb = rectShape("Tag label", lw, lh, "#FFFFFF", G, 0, 0);
        P(T, G); T.transform.position.setValue([-(r.left + r.width / 2), size * 0.30, 0]);
        T.moveBefore(lb);
        track(T);
        var clip = img("paperclip.png", G, -fw / 2 + 16, -8, 4, 62, "Tag paperclip");
        clip.moveBefore(T);
        shadow(fr, 5, 16);
        highlight(T, size, tHl0, tHl1);
        startAt([tab, fr, lb, T, clip], tIn);
        MK.keys(G.transform.scale, [tIn, tIn + 0.3], [[88, 88, 100], [100, 100, 100]], { out: 15, inf: 85 });
        MK.typeOn(T, 30, 0.08);
        return { g: G, text: T };
    }

    function swing(cam, tStart, name) {
        // white sheet (and a grey one trailing) swinging across in front of the camera
        var made = [];
        var files = ["swing_sheet_grey.png", "swing_sheet.png"], delays = [0.06, 0];
        for (var k = 0; k < 2; k++) {
            var L = comp.layers.add(foot(files[k])); L.threeDLayer = true; L.motionBlur = true;
            L.name = name + (k ? " – sheet" : " – grey sheet");
            P(L, cam);
            L.transform.position.setValue([0, 0, 1000]);
            L.transform.scale.setValue([56, 56, 100]);
            var t = tStart + delays[k];
            var px = L.transform.position, ry = L.transform.yRotation, op = L.transform.opacity;
            MK.keys(ry, [t, t + 0.45, t + 0.8], [84, 0, -70], { out: 25, inf: 70 });
            MK.keys(px, [t, t + 0.45, t + 0.8], [[340, 0, 1000], [0, 0, 1000], [-1100, 0, 1000]], { out: 25, inf: 70 });
            MK.keys(op, [t + 0.55, t + 0.8], [100, 0], { out: 30, inf: 60 });
            L.inPoint = t; L.outPoint = t + 0.82;
            made.push(L);
        }
        return made;
    }

    // ---------- desk: white paper texture + faint black grid + faded sketches ----------
    var desk = comp.layers.add(foot("paper_bg.png")); desk.threeDLayer = true; desk.name = "Desk – Paper";
    desk.transform.position.setValue([W / 2, H / 2, 2]);
    var grid = comp.layers.addSolid([1, 1, 1], "Desk – Grid", 2700, 1520, 1);
    grid.threeDLayer = true; grid.transform.position.setValue([W / 2, H / 2, 1]);
    var gfx = grid.property("ADBE Effect Parade").addProperty("ADBE Grid");
    try { gfx.property("Grid Size From").setValue(3); gfx.property("Width").setValue(117); gfx.property("Height").setValue(117); } catch (e) {}
    try { gfx.property("Border").setValue(2.5); gfx.property("Color").setValue([0, 0, 0]); } catch (e) {}
    grid.blendingMode = BlendingMode.MULTIPLY;
    grid.transform.opacity.setValue(7);
    var sk = [["sketch_cameras_L.png", 175, 610, 34], ["sketch_reels_L.png", 1765, 610, 34],
              ["sketch_mosque.png", 1720, 150, 26], ["sketch_projector.png", 175, 1010, 26]];
    for (var s = 0; s < sk.length; s++) {
        var SL = comp.layers.add(foot(sk[s][0])); SL.threeDLayer = true; SL.name = "Desk – " + sk[s][0].replace(".png", "");
        SL.transform.position.setValue([sk[s][1], sk[s][2], 0.5]);
        SL.transform.opacity.setValue(sk[s][3]); SL.blendingMode = BlendingMode.MULTIPLY;
    }

    var T1 = 6.37, T2 = 13.66, T3 = 17.64;           // board switches (sheet fully covering)
    var body1 = "عزيزة أمير ممثلة ومنتجة مصرية، أسست شركة «إيزيس فيلم» وقدمت فيلم «ليلى» سنة ١٩٢٧، ليصبح من أوائل الأفلام الروائية الطويلة في تاريخ السينما المصرية.";
    var body2 = "عُرض فيلم «ليلى» في القاهرة سنة ١٩٢٧، واعتُبر خطوة مهمة في طريق صناعة سينما مصرية خالصة رغم قلة الإمكانيات وصعوبة الإنتاج.";
    var body3 = "بدأت عزيزة أمير مشوارها على خشبة المسرح قبل أن تتجه إلى السينما، لتصبح واحدة من رائدات الإنتاج السينمائي في مصر والعالم العربي.";

    // ================= BOARD 1 — «بداية السينما المصرية» / ست واحدة =================
    var B1 = track(boardNull("BOARD 1 – Hook"));
    var f1 = img("folder_b.png", B1, 30, 20, -1.6); shadow(f1, 10, 40);
    var k1 = img("back_sheet.png", B1, -40, -30, 2.4); shadow(k1);
    var c1 = img("clip_1.png", B1, 0, 10, 0); shadow(c1);
    rise(f1, 0.05, 0.75, 560, -2); rise(k1, 0.12, 0.72, 560, 2); rise(c1, 0.2, 0.7, 560, -3);
    var c1k = [];
    c1k.push(txt("السينما", 34, "bold", INK, c1, 0, -282));
    c1k.push(txt("القاهرة", 26, "regular", INK, c1, 410, -282));
    c1k.push(rule(c1, 940, 3, 0, -262)); c1k.push(rule(c1, 940, 1.5, 0, -255));
    var h1 = txt("بداية السينما المصرية", 96, "bold", INK, c1, 0, -150); c1k.push(h1);
    c1k.push(rule(c1, 940, 1.5, 0, -100));
    var p1 = img("portrait_2.png", c1, -300, 130, 0, 62, "Print – Aziza"); c1k.push(p1);
    c1k.push(txt("عزيزة أمير", 26, "bold", INK, c1, -300, 330));
    c1k.push(para(body1, 300, 380, 19, c1, 20, 130));
    c1k.push(para(body2, 300, 380, 19, c1, 345, 130));
    startAt(c1k, 0.2);
    highlight(h1, 96, 2.35, 3.8);
    tag("name", "ست واحدة!", c1, -300, 428, 0, 4.95, 5.35, 5.8);   // below the portrait + caption

    // ================= BOARD 2 — 1927 / عزيزة أمير / فيلم مصري طويل =================
    var B2 = track(boardNull("BOARD 2 – 1927"));
    var f2 = img("folder_a.png", B2, 20, 30, 1.2); shadow(f2, 10, 40);
    var c2 = img("clip_2.png", B2, 140, 0, 0); shadow(c2);           // waits behind the photo
    var c2k = [];
    c2k.push(txt("السينما", 28, "bold", INK, c2, 0, -222));
    c2k.push(rule(c2, 660, 2.5, 0, -205));
    var h2 = txt("فيلم مصري طويل", 78, "bold", INK, c2, 0, -120); c2k.push(h2);
    var h2b = txt("والصناعة لسه بتبدأ", 50, "bold", INK, c2, 0, -40);
    c2k.push(rule(c2, 660, 1.5, 0, -5));
    c2k.push(para(body3, 300, 230, 18, c2, 165, 130));
    c2k.push(para(body1, 300, 230, 18, c2, -165, 130));
    var ph2 = img("sleeve_p3.png", B2, 0, -10, 0, 100, "Photo – Aziza (sleeve)"); shadow(ph2, 12, 40);
    rise(ph2, T1 + 0.08, 0.7, 600, -3);
    tag("date", "عام ١٩٢٧م", ph2, 178, 362, 0, 6.72, 7.08, 7.42);   // under the photo
    tag("name", "عزيزة أمير", ph2, -178, 362, 0, 7.5, 7.92, 8.38);
    // 8.55: photo slides right & shrinks, the clipping emerges from behind moving left
    var pp = ph2.transform.position, p0 = pp.valueAtTime(8.55, false);
    MK.keys(pp, [8.55, 9.0], [p0, [p0[0] + 360, p0[1] - 10, p0[2]]], { out: 35, inf: 85 });
    MK.keys(ph2.transform.scale, [8.55, 9.0], [[100, 100, 100], [74, 74, 100]], { out: 35, inf: 85 });
    var cp = c2.transform.position, q0 = cp.valueAtTime(8.6, false);
    MK.keys(cp, [8.6, 9.1], [q0, [q0[0] - 430, q0[1], q0[2]]], { out: 35, inf: 85 });
    startAt([c2].concat(c2k), 8.6);
    highlight(h2, 78, 9.65, 11.3);
    h2b.inPoint = 11.7; MK.typeOn(h2b, 30, 0);
    highlight(h2b, 50, 12.45, 13.45);

    // ================= BOARD 3 — رغم صعوبات الإنتاج / «ليلى» =================
    var B3 = track(boardNull("BOARD 3 – Leila"));
    var f3 = img("folder_b.png", B3, -20, 25, 1.4); shadow(f3, 10, 40);
    // «ليلى» 1927 press clipping in a plastic sleeve — waits behind the newspaper, then emerges
    var lc = img("sleeve_leila.png", B3, 120, -40, 0, 100, "Photo – Leila 1927 (sleeve)"); shadow(lc, 12, 40);
    var c3 = img("clip_3.png", B3, 0, 10, 0); shadow(c3);
    rise(f3, T2 + 0.02, 0.75, 560, 2); rise(c3, T2 + 0.1, 0.7, 560, -3);
    var c3k = [];
    var h3 = line2("رغم", "صعوبات الإنتاج", 92, c3, 0, -200); c3k = c3k.concat(h3);
    c3k.push(rule(c3, 920, 2.5, 0, -150)); c3k.push(rule(c3, 920, 1.2, 0, -143));
    c3k.push(img("camera.png", c3, 0, 110, 0, 46, "Print – Film camera"));
    c3k.push(txt("عزيزة أمير", 34, "bold", INK, c3, 320, -95));
    c3k.push(img("portrait_1.png", c3, 320, 70, 0, 55, "Print – Aziza 1"));
    c3k.push(para(body2, 270, 330, 18, c3, -320, 100));
    startAt(c3k, T2 + 0.1);
    highlight(h3[1], 92, 14.25, 15.25);
    // 15.45: clipping slides right & shrinks, Leila card emerges from behind moving left
    var c3p = c3.transform.position, r0 = c3p.valueAtTime(15.45, false);
    MK.keys(c3p, [15.45, 15.9], [r0, [r0[0] + 330, r0[1] - 10, r0[2]]], { out: 35, inf: 85 });
    MK.keys(c3.transform.scale, [15.45, 15.9], [[100, 100, 100], [76, 76, 100]], { out: 35, inf: 85 });
    var lp = lc.transform.position, l0 = lp.valueAtTime(15.5, false);
    MK.keys(lp, [15.5, 16.0], [l0, [l0[0] - 450, l0[1], l0[2]]], { out: 35, inf: 85 });
    lc.inPoint = 15.5;
    // caption tag under the poster (never on top of it)
    tag("name", "فيلم ليلى", B3, -330, 362, 0, 15.95, 16.3, 17.05);

    // ================= BOARD 4 — علامة فارقة / اسم محفور =================
    var B4 = track(boardNull("BOARD 4 – Legacy"));
    var f4 = img("folder_a.png", B4, 25, 25, -1); shadow(f4, 10, 40);
    var k4 = img("back_sheet.png", B4, 50, -40, -2.5); shadow(k4);
    var c4 = img("clip_4.png", B4, 0, 10, 0); shadow(c4);
    rise(f4, T3 + 0.02, 0.75, 560, -2); rise(k4, T3 + 0.06, 0.72, 560, -2); rise(c4, T3 + 0.1, 0.7, 560, -3);
    var c4k = [];
    var h4 = txt("عزيزة أمير", 112, "bold", INK, c4, 0, -250); c4k.push(h4);
    var h4b = line2("علامة فارقة", "في تاريخ السينما المصرية", 56, c4, 0, -160); c4k = c4k.concat(h4b);
    c4k.push(rule(c4, 1020, 2.5, 0, -120)); c4k.push(rule(c4, 1020, 1.2, 0, -113));
    c4k.push(img("portrait_4.png", c4, 0, 150, 0, 44, "Print – Aziza 4"));
    c4k.push(para(body3, 300, 380, 19, c4, -360, 110));
    c4k.push(para(body1, 300, 380, 19, c4, 360, 110));
    startAt(c4k, T3 + 0.1);
    highlight(h4b[0], 56, 18.58, 19.3);
    tag("date", "عام ١٩٢٧م", c4, 430, 330, 0, 19.6, 20.0, 20.4);
    highlight(h4, 112, 21.3, 22.1);
    // red frame drawn around the portrait, outside its edges (nothing on top of the photo)
    var pw = 864 * 0.44 + 40, ph = 896 * 0.44 + 40;
    var frm = comp.layers.addShape(); frm.name = "Red Frame – Aziza"; frm.threeDLayer = true;
    var fg = frm.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
    fg.addProperty("ADBE Vector Shape - Rect").property("ADBE Vector Rect Size").setValue([pw, ph]);
    var fst = fg.addProperty("ADBE Vector Graphic - Stroke");
    fst.property("ADBE Vector Stroke Color").setValue(MK.hex(RED)); fst.property("ADBE Vector Stroke Width").setValue(7);
    P(frm, c4); frm.transform.position.setValue(at(c4, 0, 150, 0));
    MK.drawOn(frm, 22.55, 18); frm.inPoint = 22.55; track(frm);

    // ---------- board visibility windows ----------
    function windowFor(L) {
        var p = L, guard = 0;
        while (p && guard++ < 12) {
            if (p === B1) return [0, T1 + 0.03];
            if (p === B2) return [T1, T2 + 0.03];
            if (p === B3) return [T2, T3 + 0.03];
            if (p === B4) return [T3, DUR];
            p = p.parent;
        }
        return null;
    }
    for (var bl = 0; bl < BOARD_LAYERS.length; bl++) {
        var L = BOARD_LAYERS[bl], wdw = windowFor(L);
        if (!wdw) continue;
        if (L.inPoint < wdw[0]) L.inPoint = wdw[0];
        L.outPoint = wdw[1];
    }

    // ---------- fixed overlay ----------
    var hash = MK.text(comp, "#عزيزة_أمير", { size: 42, color: INK, weight: "bold" });
    hash.name = "Hashtag"; rtl(hash);
    var hr = hash.sourceRectAtTime(1, false);
    hash.transform.position.setValue([86 - hr.left, 104]);
    hash.transform.opacity.setValue(45);
    var vo = comp.layers.add(foot("vo.mp3")); vo.name = "VO";

    // ---------- 3D camera on a null ----------
    var CN = comp.layers.addNull(); CN.name = "CAM Control"; CN.threeDLayer = true;
    CN.transform.anchorPoint.setValue([0, 0, 0]);
    CN.transform.position.setValue([W / 2, H / 2, 0]);
    var cam = comp.layers.addCamera("CAM", [W / 2, H / 2]);
    cam.autoOrient = AutoOrientType.NO_AUTO_ORIENT;
    var ZOOM = cam.property("ADBE Camera Options Group").property("ADBE Camera Zoom").value;
    P(cam, CN); cam.transform.position.setValue([0, 0, -ZOOM]);
    try { cam.transform.orientation.setValue([0, 0, 0]); } catch (e) {}
    function zf(k) { return ZOOM * (1 - 1 / k); }   // null Z for a magnification k

    CN.transform.position.dimensionsSeparated = true;
    var PX = CN.transform.property("ADBE Position_0"), PY = CN.transform.property("ADBE Position_1"), PZ = CN.transform.property("ADBE Position_2");
    function camKeys(prop, list) {
        var i, k;
        for (i = 0; i < list.length; i++) prop.setValueAtTime(list[i][0], list[i][1]);
        for (i = 0; i < list.length; i++) {
            k = prop.nearestKeyIndex(list[i][0]);
            prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
            prop.setTemporalEaseAtKey(k, [new KeyframeEase(0, list[i][2])], [new KeyframeEase(0, list[i][3])]);
        }
    }
    // [time, x, y, k(magnification), in, out]
    var CK = [
        [0.0, 960, 540, 0.9, 50, 10],
        [1.3, 960, 540, 1.0, 90, 40],          // settle onto board 1
        [4.25, 960, 540, 1.035, 40, 40],       // slow push (never still)
        [4.8, 660, 760, 1.75, 85, 40],         // punch into her photo + tag — «ست واحدة»
        [T1 - 0.03, 660, 760, 1.81, 40, 50],
        [T1, 960, 540, 0.97, 50, 40],          // (under the sheet) board 2
        [8.5, 960, 540, 1.02, 40, 40],
        [11.5, 960, 540, 1.035, 40, 35],
        [12.0, 690, 470, 1.5, 85, 40],         // push to «والصناعة لسه بتبدأ»
        [T2 - 0.03, 690, 470, 1.56, 40, 50],
        [T2, 960, 540, 0.97, 50, 40],          // board 3
        [15.4, 960, 540, 1.02, 40, 40],
        [16.05, 630, 564, 1.3, 85, 40],        // punch into the Leila poster + its tag
        [T3 - 0.03, 630, 564, 1.35, 40, 50],
        [T3, 960, 540, 0.97, 50, 40],          // board 4
        [20.9, 960, 540, 1.02, 40, 35],
        [21.45, 960, 290, 1.55, 85, 40],       // up to «عزيزة أمير»
        [22.2, 960, 290, 1.6, 40, 35],
        [22.75, 960, 690, 2.1, 85, 40],        // down to her photo — «محفور في تاريخها»
        [DUR, 960, 690, 2.18, 40, 50]
    ];
    var lx = [], ly = [], lz = [];
    for (var c = 0; c < CK.length; c++) {
        lx.push([CK[c][0], CK[c][1], CK[c][4], CK[c][5]]);
        ly.push([CK[c][0], CK[c][2], CK[c][4], CK[c][5]]);
        lz.push([CK[c][0], zf(CK[c][3]), CK[c][4], CK[c][5]]);
    }
    camKeys(PX, lx); camKeys(PY, ly); camKeys(PZ, lz);
    camKeys(CN.transform.xRotation, [[0, 7, 50, 10], [1.3, 0, 90, 50]]);

    // paper swings between boards (parented to the camera so they always cover the frame)
    swing(cam, T1 - 0.45, "Swing 1");
    swing(cam, T2 - 0.45, "Swing 2");
    swing(cam, T3 - 0.45, "Swing 3");

    for (var li = 1; li <= comp.numLayers; li++) { try { if (comp.layer(li).threeDLayer) comp.layer(li).motionBlur = true; } catch (e) {} }
    comp.openInViewer();
    LOG.push("OK layers=" + comp.numLayers + " zoom=" + ZOOM);
    var lf = new File(DIR + "/build_log.txt"); lf.encoding = "UTF-8"; lf.open("w"); lf.write(LOG.join("\n")); lf.close();
})();
