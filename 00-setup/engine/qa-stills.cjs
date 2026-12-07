const path = require("path");
const fs = require("fs");
const { bundle } = require("@remotion/bundler");
const { selectComposition, renderStill } = require("@remotion/renderer");
const BROWSER = "/home/Alucard/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const ENGINE = "/home/Alucard/Projects/vintage-dossier/00-setup/engine";
const COMP = process.argv[2];
const OUT = process.argv[3];
const FRAMES = process.argv[4].split(",").map((x) => parseInt(x, 10));
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const serveUrl = await bundle({ entryPoint: path.join(ENGINE, "src/index.ts") });
  const composition = await selectComposition({ serveUrl, id: COMP, browserExecutable: BROWSER });
  console.log("comp", COMP, composition.width + "x" + composition.height, composition.durationInFrames + "f");
  for (const f of FRAMES) {
    const out = path.join(OUT, `f${String(f).padStart(4, "0")}.png`);
    await renderStill({ composition, serveUrl, output: out, frame: f, browserExecutable: BROWSER, imageFormat: "png" });
    console.log("wrote", out);
  }
  console.log("DONE");
})().catch((e) => { console.error("FAIL", e); process.exit(1); });