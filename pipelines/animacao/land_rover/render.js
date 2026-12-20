// Renderiza anim.html quadro a quadro (15 desenhos/s, "em 2s") no Chromium e manda para o ffmpeg.
// Uso: node render.js frames <saida.mp4>      → vídeo mudo 30 qps
//      node render.js sheet <pasta> t1 t2 ...  → PNGs de conferência nesses tempos
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs"), path = require("path");
(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  const dir = __dirname, data = fs.readFileSync(path.join(dir, "dados.json"), "utf8");
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  await page.addInitScript(`window.DATA = ${data};`);
  await page.goto("file://" + path.join(dir, "anim.html"));
  await page.evaluate(() => document.fonts.ready);
  if (mode === "sheet") {
    fs.mkdirSync(out, { recursive: true });
    for (const t of rest) { await page.evaluate(x => render(x), parseFloat(t)); await page.screenshot({ path: path.join(out, `t${t}.png`) }); }
    await browser.close(); return;
  }
  const DUR = parseFloat(rest[0] || "84.6"), N = Math.round(DUR * 15);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", "15", "-i", "-", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = 0; f < N; f++) {
    await page.evaluate(x => render(x), f / 15);
    const buf = await page.screenshot({ type: "jpeg", quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
    if (f % 150 === 0) console.log("quadro", f, "/", N);
  }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); await browser.close(); console.log("ok", out);
})();
