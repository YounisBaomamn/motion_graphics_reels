import { continueRender, delayRender, staticFile } from "remotion";

let fontsLoaded = false;

export const loadArabicFonts = () => {
  if (fontsLoaded || typeof document === "undefined") {
    return;
  }
  fontsLoaded = true;
  const handle = delayRender("Loading Arabic fonts");

  const ibmPlex = new FontFace(
    "IBMPlexSansArabic",
    `url(${staticFile("fonts/IBMPlexSansArabic-Bold.ttf")})`,
    { weight: "700", style: "normal" }
  );

  const cairo = new FontFace(
    "CairoArabic",
    `url(${staticFile("fonts/Cairo.ttf")})`,
    { weight: "400 800", style: "normal" }
  );

  Promise.all([ibmPlex.load(), cairo.load()])
    .then((loaded) => {
      loaded.forEach((font) => document.fonts.add(font));
      continueRender(handle);
    })
    .catch((err) => {
      console.error("Font load error:", err);
      continueRender(handle);
    });
};
