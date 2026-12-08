/*  motion_kit.jsx — reusable After Effects moves measured from the reference videos.
    ExtendScript (ES3): no let/const/arrow functions.

    Usage inside a build script:
        #include "motion_kit.jsx"
        app.beginUndoGroup("Build");
        var comp = MK.comp("01 Scene", 1920, 1080, 24, 10);
        MK.gridPaper(comp, "#F7F0E6", "#E3DACD", 40);
        var t = MK.text(comp, "MARS", {font:"Inter-Bold", size:64, color:"#4A3A2E", pos:[960,200]});
        MK.typeOn(t, 24, 0.5);
        app.endUndoGroup();

    Timing arguments are in SECONDS. Recipes were measured in frames at 24 fps; MK.f(n) = n/24 s.
*/

var MK = (function () {
    var K = {};

    // ---------- basics ----------
    K.f = function (n) { return n / 24; };

    // ---------- Bisho brand (see references/brand-identity.md) ----------
    // White solid + black grid at low opacity; only black & red on top; smooth eased keys.
    K.BRAND = {
        bg: "#FFFFFF", grid: "#000000", gridOpacity: 4, gridLine: 3, cellRatio: 9.2,   // cell = min(w,h)/9.2 ≈ 117px @1080
        red: "#D82E2C", redLight: "#FA4A4A", ink: "#0A0A0A", ghost: "#BDBDBD",
        // English → Helvetica, Arabic → Lyon Arabic Display (PostScript names, installed on Bisho's Mac)
        fonts: {
            en: { bold: "Helvetica-Bold", light: "Helvetica-Light", regular: "Helvetica" },
            ar: { bold: "LyonArabicDisplay-Bold", light: "LyonArabicDisplay-Regular", regular: "LyonArabicDisplay-Regular" }
        }
    };
    // char-code test (ExtendScript's regex engine doesn't handle \u ranges in classes reliably)
    K.isArabic = function (s) {
        s = String(s);
        for (var i = 0; i < s.length; i++) {
            var c = s.charCodeAt(i);
            if ((c >= 0x0600 && c <= 0x06FF) || (c >= 0x0750 && c <= 0x077F) || (c >= 0xFB50 && c <= 0xFDFF) || (c >= 0xFE70 && c <= 0xFEFF)) return true;
        }
        return false;
    };
    /* brand font for a string: weight 'bold' | 'light' | 'regular' */
    K.font = function (str, weight) {
        var set = K.isArabic(str) ? K.BRAND.fonts.ar : K.BRAND.fonts.en;
        return set[weight || "bold"];
    };
    // Easing presets as {out: outgoing influence of first key, inf: incoming influence of last key}
    K.EASE = {
        expoOut: { out: 12, inf: 90 },   // brand default: full speed start, long smooth deceleration
        sCurve:  { out: 33, inf: 80 },   // hero moves: gentle start, longer landing
        soft:    { out: 60, inf: 60 },   // easy ease
        settle:  { out: 10, inf: 92 }    // 3D card settle / big camera moves
    };
    K.brandMode = true;                  // smooth, non-bouncy versions of pop/shake/drop

    K.hex = function (h) {
        h = h.replace("#", "");
        return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255, parseInt(h.substr(4, 2), 16) / 255];
    };

    function mul(v, s) {
        if (!(v instanceof Array)) return v * s;
        var o = [];
        for (var i = 0; i < v.length; i++) o.push(v[i] * s);
        return o;
    }
    function add(a, b) {
        var o = [];
        for (var i = 0; i < a.length; i++) o.push(a[i] + (b[i] || 0));
        return o;
    }
    function easeArr(n, inf) {
        var a = [];
        for (var i = 0; i < n; i++) a.push(new KeyframeEase(0, Math.max(0.1, Math.min(100, inf))));
        return a;
    }
    function dimsOf(prop, k) {
        var v = prop.keyValue(k);
        if (prop.isSpatial) return 1;
        return (v instanceof Array) ? v.length : 1;
    }
    function easeKey(prop, k, inInf, outInf) {
        var cands = [dimsOf(prop, k), 1, 2, 3];
        for (var i = 0; i < cands.length; i++) {
            try {
                prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.BEZIER, KeyframeInterpolationType.BEZIER);
                prop.setTemporalEaseAtKey(k, easeArr(cands[i], inInf), easeArr(cands[i], outInf));
                return;
            } catch (e) {}
        }
    }

    /* keys(prop, [t...], [v...], {inf:85, out:85, linear:false, hold:false}) */
    K.keys = function (prop, times, values, o) {
        o = o || {};
        var inInf = (o.inf === undefined) ? 85 : o.inf;
        var outInf = (o.out === undefined) ? inInf : o.out;
        for (var i = 0; i < times.length; i++) prop.setValueAtTime(times[i], values[i]);
        for (var j = 0; j < times.length; j++) {
            var k = prop.nearestKeyIndex(times[j]);
            if (o.hold) prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.HOLD, KeyframeInterpolationType.HOLD);
            else if (o.linear) prop.setInterpolationTypeAtKey(k, KeyframeInterpolationType.LINEAR, KeyframeInterpolationType.LINEAR);
            else easeKey(prop, k, inInf, outInf);
        }
        return prop;
    };

    // 3D layers expose Z Rotation instead of Rotation
    function rotOf(layer) { return layer.threeDLayer ? layer.transform.zRotation : layer.transform.rotation; }
    K.rot = rotOf;

    function blurOn(layer) {
        try { layer.motionBlur = true; layer.containingComp.motionBlur = true; } catch (e) {}
    }
    function rectOf(layer, t) {
        try {
            if (layer instanceof TextLayer || layer instanceof ShapeLayer) {
                var r = layer.sourceRectAtTime(t, false);
                return { left: r.left, top: r.top, width: r.width, height: r.height };
            }
        } catch (e) {}
        return { left: 0, top: 0, width: layer.width, height: layer.height };
    }
    function setFx(fx, name, val) { try { fx.property(name).setValue(val); } catch (e) {} }

    // ---------- creation ----------
    K.comp = function (name, w, h, fps, dur) {
        return app.project.items.addComp(name, w || 1920, h || 1080, 1, dur || 10, fps || 24);
    };

    K.solid = function (comp, color, name, w, h) {
        return comp.layers.addSolid(K.hex(color), name || "Solid", w || comp.width, h || comp.height, 1);
    };

    /* text(comp, str, {font, size, color, pos, justify:'center'|'left'|'right', tracking}) */
    K.text = function (comp, str, o) {
        o = o || {};
        var L = comp.layers.addText(str);
        var sp = L.property("Source Text");
        var td = sp.value;
        try { td.font = o.font || K.font(str, o.weight || "bold"); } catch (e) {}
        td.fontSize = o.size || 60;
        td.fillColor = K.hex(o.color || K.BRAND.ink);
        td.applyFill = true;
        td.applyStroke = false;
        if (o.tracking !== undefined) td.tracking = o.tracking;
        td.justification = (o.justify === "left") ? ParagraphJustification.LEFT_JUSTIFY :
                           (o.justify === "right") ? ParagraphJustification.RIGHT_JUSTIFY :
                           ParagraphJustification.CENTER_JUSTIFY;
        sp.setValue(td);
        if (o.pos) L.transform.position.setValue(o.pos);
        return L;
    };

    /* ellipse / ring shape. o: {fill, stroke, width, pos} */
    K.ellipse = function (comp, diameter, o) {
        o = o || {};
        var L = comp.layers.addShape();
        var g = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
        var c = g.property("ADBE Vectors Group");
        c.addProperty("ADBE Vector Shape - Ellipse").property("ADBE Vector Ellipse Size").setValue([diameter, diameter]);
        if (o.stroke) {
            var s = c.addProperty("ADBE Vector Graphic - Stroke");
            s.property("ADBE Vector Stroke Color").setValue(K.hex(o.stroke));
            s.property("ADBE Vector Stroke Width").setValue(o.width || 6);
            try { s.property("ADBE Vector Stroke Line Cap").setValue(2); } catch (e) {}
        }
        if (o.fill) c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(K.hex(o.fill));
        L.transform.position.setValue(o.pos || [comp.width / 2, comp.height / 2]);
        return L;
    };

    /* open path line (underline, bracket, arrow shaft). pts in comp space. */
    K.line = function (comp, pts, o) {
        o = o || {};
        var L = comp.layers.addShape();
        L.transform.position.setValue([0, 0]);
        L.transform.anchorPoint.setValue([0, 0]);
        var c = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
        var sh = new Shape();
        sh.vertices = pts;
        sh.closed = false;
        c.addProperty("ADBE Vector Shape - Group").property("ADBE Vector Shape").setValue(sh);
        var s = c.addProperty("ADBE Vector Graphic - Stroke");
        s.property("ADBE Vector Stroke Color").setValue(K.hex(o.color || "#E89A82"));
        s.property("ADBE Vector Stroke Width").setValue(o.width || 5);
        try { s.property("ADBE Vector Stroke Line Cap").setValue(2); } catch (e) {}
        return L;
    };

    // ---------- backgrounds & finish ----------
    K.gridPaper = function (comp, bg, lineColor, cell) {
        var B = K.solid(comp, bg, "Paper");
        var G = K.solid(comp, bg, "Grid");
        var fx = G.property("ADBE Effect Parade").addProperty("ADBE Grid");
        setFx(fx, "Grid Size From", 3);           // Width & Height Sliders
        setFx(fx, "Width", cell || 40);
        setFx(fx, "Height", cell || 40);
        setFx(fx, "Border", 1.2);
        setFx(fx, "Color", K.hex(lineColor || "#E3DACD"));
        G.moveToEnd(); B.moveToEnd();             // paper at the very bottom, grid just above it
        return B;
    };

    K.grain = function (comp, amount) {
        var A = comp.layers.addSolid([0.5, 0.5, 0.5], "Grain", comp.width, comp.height, 1);
        A.adjustmentLayer = true;
        var fx = A.property("ADBE Effect Parade").addProperty("ADBE Noise");
        setFx(fx, "Amount of Noise", amount || 4);
        return A;
    };

    K.shadow = function (layer, dist, soft) {
        var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Drop Shadow");
        setFx(fx, "Distance", dist || 6);
        setFx(fx, "Softness", soft || 18);
        return fx;
    };

    // ---------- entrances ----------
    K.pop = function (layer, t, overshoot) {
        var s = layer.transform.scale, b = s.valueAtTime(t, false);
        if (K.brandMode && !overshoot) {      // brand: no bounce, smooth expo-out
            K.keys(s, [t, t + K.f(10)], [mul(b, 0), b], K.EASE.expoOut);
            return;
        }
        K.keys(s, [t, t + K.f(4), t + K.f(7)], [mul(b, 0), mul(b, (overshoot || 110) / 100), b], { inf: 85 });
    };

    K.dropIn = function (layer, t) {
        var p = layer.transform.position, tgt = p.valueAtTime(t, false), comp = layer.containingComp;
        K.keys(p, [t, t + K.f(10)], [add(tgt, [0, -comp.height * 0.6]), tgt], { inf: 90, out: 30 });
        K.keys(rotOf(layer), [t, t + K.f(8), t + K.f(12)], [-12, 3, 0], { inf: 80 });
        blurOn(layer);
    };

    K.riseIn = function (layer, t, tilt) {
        var p = layer.transform.position, tgt = p.valueAtTime(t, false);
        K.keys(p, [t, t + K.f(11)], [add(tgt, [0, 300]), tgt], { inf: 88, out: 40 });
        K.keys(rotOf(layer), [t, t + K.f(11)], [(tilt || 0) + 6, tilt || 0], { inf: 85 });
        K.keys(layer.transform.opacity, [t, t + K.f(3)], [0, 100], { linear: true });
        blurOn(layer);
    };

    /* dir: 'left' (comes from left), 'right', 'up' (from below), 'down' (from above) */
    K.slideIn = function (layer, t, dir, frames) {
        var p = layer.transform.position, tgt = p.valueAtTime(t, false), comp = layer.containingComp;
        var off = { left: [-comp.width * 0.6, 0], right: [comp.width * 0.6, 0], up: [0, comp.height * 0.6], down: [0, -comp.height * 0.6] }[dir || "left"];
        K.keys(p, [t, t + K.f(frames || 8)], [add(tgt, off), tgt], { inf: 90, out: 40 });
        blurOn(layer);
    };

    K.slideOut = function (layer, t, dir, frames) {
        var p = layer.transform.position, from = p.valueAtTime(t, false), comp = layer.containingComp;
        var off = { left: [-comp.width * 0.6, 0], right: [comp.width * 0.6, 0], up: [0, -comp.height * 0.6], down: [0, comp.height * 0.6] }[dir || "left"];
        K.keys(p, [t, t + K.f(frames || 8)], [from, add(from, off)], { inf: 40, out: 90 });
        blurOn(layer);
    };

    /* rectangular mask wipe; dir 'right' reveals left→right. torn=true adds Roughen Edges */
    K.wipeReveal = function (layer, t, dir, torn, frames) {
        var r = rectOf(layer, t), x0 = r.left, y0 = r.top, x1 = r.left + r.width, y1 = r.top + r.height;
        var m = layer.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        var a = new Shape(), b = new Shape();
        var right = (dir || "right") === "right";
        var xs = right ? x0 : x1;
        a.vertices = [[xs, y0], [xs, y0], [xs, y1], [xs, y1]]; a.closed = true;
        b.vertices = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; b.closed = true;
        K.keys(m.property("ADBE Mask Shape"), [t, t + K.f(frames || 8)], [a, b], { inf: 85, out: 40 });
        if (torn) {
            var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Roughen Edges");
            setFx(fx, "Border", 8);
            setFx(fx, "Scale", 40);
        }
    };

    /* axis 'y' grows height from 0 (photo unfold), 'x' grows width (connector bar) */
    K.unfold = function (layer, t, axis, frames) {
        var s = layer.transform.scale, b = s.valueAtTime(t, false), st = b.slice(0);
        st[(axis === "x") ? 0 : 1] = 0;
        K.keys(s, [t, t + K.f(frames || 8)], [st, b], { inf: 85 });
    };

    K.slap = function (layer, t) {
        var s = layer.transform.scale, b = s.valueAtTime(t, false), r = rotOf(layer).valueAtTime(t, false);
        K.keys(s, [t, t + K.f(3)], [mul(b, 1.2), b], { inf: 70, out: 0.1 });
        K.keys(rotOf(layer), [t, t + K.f(3)], [r + 4, r], { inf: 70 });
        K.keys(layer.transform.opacity, [t, t + K.f(1)], [0, 100], { hold: true });
    };

    K.stagger = function (layers, t, gapFrames, fn) {
        for (var i = 0; i < layers.length; i++) fn(layers[i], t + K.f(gapFrames * i));
    };

    // ---------- emphasis ----------
    K.shake = function (layer, t) {
        var p = layer.transform.position, b = p.valueAtTime(t, false), d = [0, 18, -14, 9, -4, 0], ts = [], vs = [];
        for (var i = 0; i < d.length; i++) { ts.push(t + K.f(i * (K.brandMode ? 2.4 : 1.6))); vs.push(add(b, [d[i], 0])); }
        K.keys(p, ts, vs, K.brandMode ? K.EASE.soft : { linear: true });
        blurOn(layer);
    };

    K.breath = function (layer, t, amount) {
        var s = layer.transform.scale, b = s.valueAtTime(t, false);
        K.keys(s, [t, t + K.f(14), t + K.f(30)], [b, mul(b, (amount || 112) / 100), b], { inf: 60 });
    };

    K.tintFlash = function (layer, t, color) {
        var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Tint");
        setFx(fx, "Map Black To", mul(K.hex(color || "#B40C0C"), 0.35));
        setFx(fx, "Map White To", K.hex(color || "#B40C0C"));
        K.keys(fx.property("Amount to Tint"), [t, t + K.f(2)], [0, 100], { linear: true });
        return fx;
    };

    K.echo = function (layer, echoes, decay) {
        var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Echo");
        setFx(fx, "Echo Time (seconds)", -K.f(1));
        setFx(fx, "Number Of Echoes", echoes || 3);
        setFx(fx, "Decay", decay || 0.5);
        setFx(fx, "Echo Operator", 7);   // Composite In Back
        return fx;
    };

    /* rect {x, y, w, h} in comp space; sweeps left→right */
    K.highlight = function (comp, rect, t, color, frames) {
        var L = comp.layers.addSolid(K.hex(color || "#B8C0E0"), "Highlight", Math.round(rect.w), Math.round(rect.h), 1);
        L.blendingMode = BlendingMode.MULTIPLY;
        L.transform.anchorPoint.setValue([0, rect.h / 2]);
        L.transform.position.setValue([rect.x, rect.y + rect.h / 2]);
        K.keys(L.transform.scale, [t, t + K.f(frames || 14)], [[0, 100], [100, 100]], { inf: 60, out: 30 });
        return L;
    };

    // ---------- text ----------
    /* cps: characters per second (24 ≈ 1 char/frame for labels, 30–40 for body). Works for Arabic. */
    K.typeOn = function (textLayer, cps, delay) {
        textLayer.property("Source Text").expression =
            "var cps=" + (cps || 24) + "; var d=" + (delay || 0) + ";\n" +
            "var n=Math.max(0, Math.floor((time-inPoint-d)*cps));\n" +
            "text.sourceText.substr(0, n)";
    };

    /* Digit roll counter. Builds one precomp per digit (the precomp crops the slide).
       o: {font, size, color, ghost:'#9A9A9A', pos:[x,y], cellW} */
    K.digitRoll = function (comp, fromStr, toStr, t, o) {
        o = o || {};
        var size = o.size || 220, cellW = o.cellW || Math.round(size * 0.66), cellH = Math.round(size * 1.15);
        var n = Math.max(fromStr.length, toStr.length), x0 = (o.pos ? o.pos[0] : comp.width / 2) - (n * cellW) / 2 + cellW / 2;
        var y = o.pos ? o.pos[1] : comp.height / 2, made = [];
        for (var i = 0; i < n; i++) {
            var a = fromStr.charAt(i), b = toStr.charAt(i);
            var dc = K.comp("Digit " + (i + 1) + " " + a + "→" + b, cellW, cellH, comp.frameRate, comp.duration);
            var tOld = K.text(dc, a, { font: o.font, size: size, color: o.color, pos: [cellW / 2, cellH * 0.78] });
            if (a !== b) {
                var tNew = K.text(dc, b, { font: o.font, size: size, color: o.color, pos: [cellW / 2, cellH * 0.78 + cellH] });
                var ti = t + K.f(2 * i);
                K.keys(tOld.transform.position, [ti, ti + K.f(6)], [[cellW / 2, cellH * 0.78], [cellW / 2, cellH * 0.78 - cellH]], { inf: 85, out: 60 });
                K.keys(tNew.transform.position, [ti, ti + K.f(6)], [[cellW / 2, cellH * 0.78 + cellH], [cellW / 2, cellH * 0.78]], { inf: 85, out: 60 });
                K.echo(tOld, 3, 0.55); K.echo(tNew, 3, 0.55);
            }
            var L = comp.layers.add(dc);
            L.transform.position.setValue([x0 + i * cellW, y]);
            made.push(L);
        }
        return made;
    };

    // ---------- draw-on ----------
    K.drawOn = function (shapeLayer, t, frames) {
        var grp = shapeLayer.property("ADBE Root Vectors Group").property(1).property("ADBE Vectors Group");
        var tr = grp.addProperty("ADBE Vector Filter - Trim");
        K.keys(tr.property("ADBE Vector Trim End"), [t, t + K.f(frames || 10)], [0, 100], { inf: 80, out: 40 });
        return tr;
    };

    K.boil = function (layer, amount, fps) {
        var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Turbulent Displace");
        setFx(fx, "Amount", amount || 6);
        setFx(fx, "Size", 30);
        try { fx.property("Evolution").expression = "posterizeTime(" + (fps || 8) + "); random(360)"; } catch (e) {}
        return fx;
    };

    // ---------- transitions ----------
    /* concentric rings scale out from centre; last colour = new background. o: {torn:true, frames:15, gap:3} */
    K.ringIris = function (comp, t, colors, o) {
        o = o || {};
        var diag = Math.sqrt(comp.width * comp.width + comp.height * comp.height) * 1.05, made = [];
        for (var i = 0; i < colors.length; i++) {
            var L = K.ellipse(comp, diag, { fill: colors[i] });
            L.name = "Ring " + (i + 1);
            var ti = t + K.f((o.gap || 3) * i);
            K.keys(L.transform.scale, [ti, ti + K.f(o.frames || 15)], [[0, 0], [100, 100]], { inf: 85, out: 20 });
            L.inPoint = ti;
            if (o.torn) {
                var fx = L.property("ADBE Effect Parade").addProperty("ADBE Roughen Edges");
                setFx(fx, "Border", 20); setFx(fx, "Scale", 60);
            }
            made.push(L);
        }
        return made;
    };

    /* rip the layer into two halves that pull apart; place the next shot underneath */
    K.tornReveal = function (layer, t, frames) {
        var r = rectOf(layer, t), cx = r.left + r.width / 2, steps = 14, left = [], right = [];
        for (var i = 0; i <= steps; i++) {
            var yy = r.top + r.height * i / steps, jag = (i % 2 ? 1 : -1) * (10 + Math.random() * 18);
            left.push([cx + jag, yy]);
        }
        var L = [[r.left, r.top]].concat(left).concat([[r.left, r.top + r.height]]);
        var R = [[r.left + r.width, r.top]].concat(left).concat([[r.left + r.width, r.top + r.height]]);
        var halves = [layer, layer.duplicate()], shapes = [L, R], dirs = [-1, 1];
        for (var h = 0; h < 2; h++) {
            var m = halves[h].property("ADBE Mask Parade").addProperty("ADBE Mask Atom"), s = new Shape();
            s.vertices = shapes[h]; s.closed = true;
            m.property("ADBE Mask Shape").setValue(s);
            var p = halves[h].transform.position, b = p.valueAtTime(t, false);
            K.keys(p, [t, t + K.f(frames || 8)], [b, add(b, [dirs[h] * (r.width / 2 + 160), 20])], { inf: 30, out: 70 });
            var rot = rotOf(halves[h]), rb = rot.valueAtTime(t, false);
            K.keys(rot, [t, t + K.f(frames || 8)], [rb, rb + dirs[h] * 6], { inf: 30, out: 70 });
            blurOn(halves[h]);
        }
        return halves;
    };

    // ---------- camera ----------
    K.punchIn = function (layer, t, toScale, hold) {
        var s = layer.transform.scale, b = s.valueAtTime(t, false), k = (toScale || 200) / 100, hd = hold || 2;
        K.keys(s, [t, t + K.f(10), t + K.f(10) + hd, t + K.f(20) + hd],
            [b, mul(b, k), mul(b, k * 1.03), b], { inf: 70 });
    };

    K.pan = function (layer, t, dx, dy, frames) {
        var p = layer.transform.position, b = p.valueAtTime(t, false);
        K.keys(p, [t, t + K.f(frames || 20)], [b, add(b, [dx || 0, dy || 0])], { inf: 60 });
        blurOn(layer);
    };

    K.drift = function (layer, amp) {
        layer.transform.position.expression = "wiggle(0.3, " + (amp || 6) + ")";
    };

    K.stopMotion = function (layer, fps, jitter) {
        var e = "posterizeTime(" + (fps || 12) + "); wiggle(" + (fps || 12) + ", " + (jitter || 1.5) + ")";
        layer.transform.position.expression = e;
        rotOf(layer).expression = "posterizeTime(" + (fps || 12) + "); wiggle(" + (fps || 12) + ", 0.6)";
    };

    // ---------- edit rhythm ----------
    /* lay footage layers end to end; lengths in frames @24 (e.g. [12,10,8,6,4,3,3,2,2,2]) */
    K.montage = function (layers, t, lengths) {
        var cur = t;
        for (var i = 0; i < layers.length; i++) {
            var len = K.f(lengths[Math.min(i, lengths.length - 1)]);
            layers[i].startTime = cur;          // clip plays from its own first frame
            layers[i].outPoint = cur + len;
            cur += len;
        }
        return cur;
    };

    /* Red highlighter that sits ON the words and sweeps right→left in time with the voice.
       Parented to the text layer itself (so it can never drift off the line), sized from the measured
       ink width and the font size. Band = 0.66·size above the baseline to 0.06·size below it
       (measured on Lyon Arabic Display). t0/t1 = when the VO says those words. */
    K.highlightWords = function (T, size, t0, t1, color) {
        var comp = T.containingComp, r = T.sourceRectAtTime(comp.duration - 0.05, false);
        var padX = size * 0.07, w = r.width + 2 * padX, top = -0.66 * size, bot = 0.06 * size, h = bot - top;
        var ar = K.isArabic(T.property("Source Text").value.text);
        var L = comp.layers.addShape(); L.name = "Highlight – " + T.name; L.threeDLayer = T.threeDLayer;
        var c = L.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group").property("ADBE Vectors Group");
        var rc = c.addProperty("ADBE Vector Shape - Rect");
        rc.property("ADBE Vector Rect Size").setValue([w, h]);
        rc.property("ADBE Vector Rect Position").setValue([ar ? -w / 2 : w / 2, 0]);   // grows from the reading start
        c.addProperty("ADBE Vector Graphic - Fill").property("ADBE Vector Fill Color").setValue(K.hex(color || K.BRAND.redLight));
        L.parent = T;
        L.transform.anchorPoint.setValue([0, 0, 0]);
        L.transform.position.setValue([ar ? r.left + r.width + padX : r.left - padX, top + h / 2, 0]);
        L.moveAfter(T);
        K.keys(L.transform.scale, [t0, t1], [[0, 100, 100], [100, 100, 100]], { out: 18, inf: 45 });
        L.inPoint = t0;
        return L;
    };

    // ---------- Bisho brand moves ----------
    /* White solid + black grid at 4% (layer opacity), at the bottom of the stack. */
    K.brandBackground = function (comp, o) {
        o = o || {};
        var B = K.BRAND, cell = o.cell || Math.round(Math.min(comp.width, comp.height) / B.cellRatio);
        var W = K.solid(comp, B.bg, "BG White");
        var G = K.solid(comp, B.bg, "Grid");
        var fx = G.property("ADBE Effect Parade").addProperty("ADBE Grid");
        setFx(fx, "Grid Size From", 3);
        setFx(fx, "Width", cell);
        setFx(fx, "Height", cell);
        setFx(fx, "Border", o.line || B.gridLine);
        setFx(fx, "Color", K.hex(B.grid));
        G.transform.opacity.setValue(o.opacity || B.gridOpacity);   // white parts vanish on white; lines = black @ 4%
        G.moveToEnd(); W.moveToEnd();
        return { bg: W, grid: G };
    };

    /* Parent everything to a null and push in like a camera dolly. scale: 100 → toScale (%) */
    K.dolly = function (comp, layers, t, toScale, frames, focus) {
        var N = comp.layers.addNull();
        N.name = "CAM Dolly";
        N.transform.position.setValue(focus || [comp.width / 2, comp.height / 2]);
        for (var i = 0; i < layers.length; i++) layers[i].parent = N;
        N.transform.anchorPoint.setValue([50, 50]);
        K.keys(N.transform.scale, [t, t + K.f(frames || 17)], [[100, 100, 100], [toScale || 270, toScale || 270, 100]], K.EASE.expoOut);
        return N;
    };

    /* Foreground prop crossing the frame, out of focus. from/to in comp space. */
    K.depthProp = function (layer, t, from, to, frames, blur) {
        K.keys(layer.transform.position, [t, t + K.f(frames || 22)], [from, to], K.EASE.expoOut);
        var fx = layer.property("ADBE Effect Parade").addProperty("ADBE Gaussian Blur 2");
        setFx(fx, "Blurriness", blur || 45);
        try { fx.property("Repeat Edge Pixels").setValue(1); } catch (e) {}
        blurOn(layer);
        return layer;
    };

    /* Hero prop on an arc: enters from offset, rotates into place, S-curve ease. */
    K.heroArc = function (layer, t, offset, rotFrom, frames) {
        var p = layer.transform.position, tgt = p.valueAtTime(t, false), fr = frames || 34;
        var off = offset || [520, 620], start = add(tgt, off);
        K.keys(p, [t, t + K.f(fr)], [start, tgt], K.EASE.sCurve);
        try {   // bend the path into an arc: leave the start going up, arrive at the target sideways
            var k1 = p.nearestKeyIndex(t), k2 = p.nearestKeyIndex(t + K.f(fr));
            p.setSpatialTangentsAtKey(k1, [0, 0], [0, -off[1] * 0.55]);
            p.setSpatialTangentsAtKey(k2, [off[0] * 0.5, 0], [0, 0]);
        } catch (e) {}
        var r = rotOf(layer), rb = r.valueAtTime(t, false);
        K.keys(r, [t, t + K.f(fr)], [rb + (rotFrom || 35), rb], K.EASE.sCurve);
        blurOn(layer);
    };

    /* Cut to a card tilted in 3D, settle flat. */
    K.settle3D = function (layer, t, frames) {
        layer.threeDLayer = true;
        var fr = K.f(frames || 22), s = layer.transform.scale, b = s.valueAtTime(t, false);
        K.keys(layer.transform.xRotation, [t, t + fr], [32, 0], K.EASE.settle);
        K.keys(layer.transform.yRotation, [t, t + fr], [-18, 0], K.EASE.settle);
        K.keys(s, [t, t + fr], [mul(b, 1.15), b], K.EASE.settle);
        blurOn(layer);
    };

    /* Sheet folds over from the left (Y rotation around its left edge), revealing what is under it. */
    K.foldReveal = function (layer, t, frames, fromLeft) {
        layer.threeDLayer = true;
        var r = rectOf(layer, t), left = (fromLeft !== false);
        layer.transform.anchorPoint.setValue([left ? r.left : r.left + r.width, r.top + r.height / 2]);
        // assumes the anchor was centred (solids/footage default) and scale 100%
        var p = layer.transform.position.valueAtTime(t, false);
        layer.transform.position.setValue(add(p, [left ? -r.width / 2 : r.width / 2, 0]));
        K.keys(layer.transform.yRotation, [t, t + K.f(frames || 11)], [left ? 90 : -90, 0], { out: 20, inf: 85 });
    };

    /* Letters fade in left→right with a soft edge (Text Animator: Opacity 0, Range Start 0→100, Ramp Up). */
    K.letterFade = function (textLayer, t, frames) {
        try {
            var anims = textLayer.property("ADBE Text Properties").property("ADBE Text Animators");
            var an = anims.addProperty("ADBE Text Animator");
            an.name = "Letter Fade";
            an.property("ADBE Text Animator Properties").addProperty("ADBE Text Opacity").setValue(0);
            var sel = an.property("ADBE Text Selectors").addProperty("ADBE Text Selector");
            try { sel.property("ADBE Text Range Advanced").property("ADBE Text Range Shape").setValue(2); } catch (e1) {}
            var n = textLayer.property("Source Text").value.text.length;
            K.keys(sel.property("ADBE Text Percent Start"), [t, t + K.f(frames || Math.max(10, n * 2))], [0, 100], K.EASE.soft);
            return an;
        } catch (e) {
            K.typeOn(textLayer, 12, t - textLayer.inPoint);   // fallback
        }
    };

    /* Two-weight wordmark: "Texture" Bold + "labs" Light, both brand red, sitting side by side. */
    /* Two-weight wordmark in ONE text layer: "Texture"(Bold)+"labs"(Light), or Arabic "عزيزة"(Bold)+" أمير"(Regular).
       Uses TextDocument.characterRange (AE 24.3+), so the text engine handles order, spacing and RTL.
       Returns [layer]. Falls back to a single bold layer if per-character fonts aren't supported. */
    K.wordmark = function (comp, boldPart, lightPart, o) {
        o = o || {};
        var size = o.size || 120, ar = K.isArabic(boldPart + lightPart);
        var str = ar ? (boldPart + " " + lightPart) : (boldPart + lightPart);
        var L = K.text(comp, str, { font: o.boldFont || K.font(boldPart, "bold"), size: size, color: K.BRAND.red,
                                    pos: o.pos || [comp.width / 2, comp.height * 0.25] });
        try {
            var sp = L.property("Source Text"), td = sp.value;
            if (ar) { try { td.direction = ParagraphDirection.DIRECTION_RIGHT_TO_LEFT; } catch (e1) {} }
            var from = boldPart.length + (ar ? 1 : 0);
            var cr = td.characterRange(from, str.length);
            cr.font = o.lightFont || K.font(lightPart, "light");
            sp.setValue(td);
        } catch (e) { L.comment = "two-weight not applied: " + e.toString(); }
        L.name = "Wordmark – " + str;
        return [L];
    };

    return K;
})();
