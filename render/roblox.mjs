// The same as render.mjs, for films made by the Roblox version: node roblox.mjs shots.json outdir [shotName ...] [--still t1,t2]
import { readFileSync, writeFileSync, mkdirSync } from 'fs'; import { spawn } from 'child_process'; import { createRequire } from 'module'; import path from 'path'; import esbuild from 'esbuild';
const require = createRequire(import.meta.url); const { chromium } = require('playwright'); const here = path.dirname(new URL(import.meta.url).pathname);
const args = process.argv.slice(2), si = args.indexOf('--still'); const stills = si >= 0 ? args.splice(si, 2)[1].split(',').map(Number) : null; const [file, out, ...names] = args; mkdirSync(out, { recursive: true });
const shots = JSON.parse(readFileSync(file)).filter(s => !names.length || names.includes(s.name)); const FPS = 30;
const js = esbuild.buildSync({ entryPoints: [here + '/roblox.js'], bundle: true, write: false, format: 'iife', nodePaths: [here + '/node_modules'] }).outputFiles[0].text;
const f = n => `url(data:font/woff2;base64,${readFileSync(`${here}/node_modules/@fontsource/${n}`).toString('base64')})`;
const html = `<style>@font-face{font-family:Montserrat;font-weight:700;src:${f('montserrat/files/montserrat-latin-700-normal.woff2')}}@font-face{font-family:Montserrat;font-weight:600;src:${f('montserrat/files/montserrat-latin-600-normal.woff2')}}@font-face{font-family:"Lilita One";src:${f('lilita-one/files/lilita-one-latin-400-normal.woff2')}}@font-face{font-family:Lalezar;src:${f('lalezar/files/lalezar-latin-400-normal.woff2')};unicode-range:U+0-FF}@font-face{font-family:Lalezar;src:${f('lalezar/files/lalezar-arabic-400-normal.woff2')};unicode-range:U+600-6FF,U+FB50-FEFF}</style><canvas id=o></canvas>`;
const br = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
for (const s of shots) {
  const pg = await br.newPage(); pg.on('console', m => m.type() === 'error' && console.log('page:', m.text())); pg.on('pageerror', e => console.log('page error:', e.message)); await pg.route('http://film.local/**', r => { const u = new URL(r.request().url()); return u.pathname.startsWith('/data/') ? r.fulfill({ body: readFileSync(path.resolve(path.dirname(file), 'data', path.basename(u.pathname))) }) : r.fulfill({ contentType: 'text/html; charset=utf-8', body: html }); });
  await pg.goto('http://film.local/'); await pg.addScriptTag({ content: js }); await pg.evaluate(s => window.setup(s), s); const t0 = Date.now(); const jpg = async t => Buffer.from((await pg.evaluate(t => window.draw(t), t)).split(',')[1], 'base64');
  if (stills) { for (const t of stills) writeFileSync(`${out}/${s.name}_${t}.jpg`, await jpg(t)); }
  else { const n = Math.round(s.dur * FPS); const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-r', FPS, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'fast', '-pix_fmt', 'yuv420p', `${out}/${s.name}.mp4`], { stdio: ['pipe', 'inherit', 'inherit'] }); for (let i = 0; i < n; i++) { if (!ff.stdin.write(await jpg(i / FPS))) await new Promise(r => ff.stdin.once('drain', r)); } ff.stdin.end(); await new Promise(r => ff.on('close', r)); }
  console.log(s.name, ((Date.now() - t0) / 1000).toFixed(1) + 's'); await pg.close();
}
await br.close();
