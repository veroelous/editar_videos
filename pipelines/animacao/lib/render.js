// Renderiza lib/page.html + <pasta>/cenas.js quadro a quadro (15 desenhos/s, "em 2s") no Chromium e manda para o ffmpeg.
// Uso: node lib/render.js <pasta> frames <saida.mp4> [ini fim]  → vídeo mudo 30 qps (trecho opcional, para dividir em lotes)
//      node lib/render.js <pasta> sheet <dir> t1 t2 ...        → PNGs de conferência nesses tempos
//      node lib/render.js <pasta> cues <saida.json>             → cortes e sons marcados pelas cenas (para o sfx.py)
const { chromium } = require("playwright");
const { spawn } = require("child_process");
const fs = require("fs"), path = require("path");
(async () => {
  const [dirArg, mode, out, ...rest] = process.argv.slice(2);
  const dir = path.resolve(dirArg), data = fs.readFileSync(path.join(dir, "dados.json"), "utf8");
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on("pageerror", e => { console.error("ERRO na página:", e.message); process.exitCode = 1; });
  await page.addInitScript(`window.DATA = ${data};`);
  await page.goto("file://" + path.join(__dirname, "page.html") + "?d=" + path.basename(dir));
  await page.evaluate(() => document.fonts.ready);
  if (mode === "cues") { fs.writeFileSync(out, JSON.stringify(await page.evaluate(() => getCues()))); await browser.close(); return; }
  if (mode === "sheet") {
    fs.mkdirSync(out, { recursive: true });
    for (const t of rest) { await page.evaluate(x => render(x), parseFloat(t)); await page.screenshot({ path: path.join(out, `t${t}.png`) }); }
    await browser.close(); return;
  }
  const dur = await page.evaluate(() => getCues().dur);
  const f0 = Math.round(parseFloat(rest[0] || "0") * 15), f1 = Math.round(parseFloat(rest[1] || String(dur)) * 15);
  const ff = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", "15", "-i", "-", "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "16", out], { stdio: ["pipe", "inherit", "inherit"] });
  for (let f = f0; f < f1; f++) {
    await page.evaluate(x => render(x), f / 15);
    const buf = await page.screenshot({ type: "jpeg", quality: 95 });
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once("drain", r));
    if ((f - f0) % 150 === 0) console.log("quadro", f, "/", f1);
  }
  ff.stdin.end(); await new Promise(r => ff.on("close", r)); await browser.close(); console.log("ok", out);
})();
