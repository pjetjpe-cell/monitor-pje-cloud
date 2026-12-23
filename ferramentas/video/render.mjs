// Renderiza o storyboard em MP4 vertical (1080x1920): Playwright desenha cada quadro, ffmpeg monta o vídeo.
// Uso: node render.mjs --projeto <pasta> --fontes <pasta com os .woff2> --saida <arquivo.mp4> [--audio trilha.wav] [--fps 30] [--workers 4]
//      node render.mjs --projeto <pasta> --fontes <pasta> --stills <pasta> [--em 2,8,16]   (só imagens de conferência)
// A pasta do projeto tem storyboard.json e cena.html, que expõe init(sb), total() e renderAt(t).
import { createRequire } from "node:module";
import { readFileSync, mkdirSync, rmSync, existsSync } from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath, pathToFileURL } from "node:url";
import path from "node:path";

const require = createRequire(import.meta.url);
const { chromium } = require(process.env.PLAYWRIGHT_PATH || "playwright");
const aqui = path.dirname(fileURLToPath(import.meta.url));
const arg = (n, d) => { const i = process.argv.indexOf("--" + n); return i > 0 ? process.argv[i + 1] : d; };

const projeto = path.resolve(arg("projeto", aqui)), audio = arg("audio", "");
const fontes = path.resolve(arg("fontes", path.join(aqui, "fontes")));
const saida = arg("saida", path.join(projeto, path.basename(projeto) + ".mp4"));
const stills = arg("stills", "");
const fps = +arg("fps", 30), workers = +arg("workers", 4);
const sb = JSON.parse(readFileSync(path.join(projeto, "storyboard.json"), "utf8"));

const face = (fam, peso, estilo, arq) => `@font-face{font-family:"${fam}";font-weight:${peso};font-style:${estilo};src:url("${pathToFileURL(path.join(fontes, arq))}") format("woff2")}`;
const css = [face("Playfair Display", 700, "normal", "PlayfairDisplay-700.woff2"), face("Playfair Display", 700, "italic", "PlayfairDisplay-700i.woff2"),
  face("Work Sans", 500, "normal", "WorkSans-500.woff2"), face("Work Sans", 700, "normal", "WorkSans-700.woff2")].join("\n");
for (const a of ["PlayfairDisplay-700.woff2", "PlayfairDisplay-700i.woff2", "WorkSans-500.woff2", "WorkSans-700.woff2"])
  if (!existsSync(path.join(fontes, a))) { console.error("Falta a fonte " + a + " em " + fontes); process.exit(1); }

async function abrir(browser) {
  const p = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  await p.goto(pathToFileURL(path.join(projeto, "cena.html")).href);
  await p.addStyleTag({ content: css });
  await p.evaluate(async sbj => {
    await Promise.all(['700 40px "Playfair Display"', 'italic 700 40px "Playfair Display"', '500 40px "Work Sans"', '700 40px "Work Sans"'].map(f => document.fonts.load(f)));
    await document.fonts.ready; window.init(sbj);
  }, sb);
  return p;
}

const browser = await chromium.launch();
try {
  if (stills) {
    mkdirSync(stills, { recursive: true });
    const p = await abrir(browser), total = await p.evaluate(() => window.total());
    const tempos = (arg("em", "") ? arg("em").split(",").map(Number) : sb.cenas.map((c, i, a) => a.slice(0, i).reduce((s, x) => s + x.duracao, 0) + Math.min(c.duracao - 0.5, 3.2)));
    let k = 0;
    for (const t of tempos) { await p.evaluate(x => window.renderAt(x), t); await p.screenshot({ path: path.join(stills, `still-${String(++k).padStart(2, "0")}.png`) }); }
    console.log(`Duração total: ${total}s. ${tempos.length} imagens em ${stills}`);
  } else {
    const quadros = path.join(path.dirname(saida), ".quadros-" + path.basename(saida, ".mp4"));
    rmSync(quadros, { recursive: true, force: true }); mkdirSync(quadros, { recursive: true });
    const pages = await Promise.all(Array.from({ length: workers }, () => abrir(browser)));
    const total = await pages[0].evaluate(() => window.total()), n = Math.ceil(total * fps);
    console.log(`Renderizando ${n} quadros (${total}s a ${fps} fps) com ${workers} abas...`);
    const t0 = Date.now();
    await Promise.all(pages.map(async (p, w) => {
      for (let f = w; f < n; f += workers) {
        await p.evaluate(x => window.renderAt(x), f / fps);
        await p.screenshot({ path: path.join(quadros, `q${String(f + 1).padStart(5, "0")}.jpg`), type: "jpeg", quality: 92 });
        if (f % 120 === w) console.log(`  quadro ${f}/${n}  (${Math.round((Date.now() - t0) / 1000)}s)`);
      }
    }));
    const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(fps), "-i", path.join(quadros, "q%05d.jpg"),
      ...(audio ? ["-i", audio] : ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]), "-t", String(total), "-c:v", "libx264", "-preset", "slow", "-crf", "18",
      "-pix_fmt", "yuv420p", "-r", String(fps), "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", saida], { stdio: "inherit" });
    if (r.status !== 0) process.exit(r.status || 1);
    rmSync(quadros, { recursive: true, force: true });
    console.log("Vídeo pronto: " + saida);
  }
} finally { await browser.close(); }
