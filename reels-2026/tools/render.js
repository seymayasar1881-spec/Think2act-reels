// node render.js <reel_dir> frames <out_dir> <f1,f2,...>   -> PNG stills
// node render.js <reel_dir> video <out.mp4> <music.wav>    -> final MP4
const { chromium } = require('playwright');
const path = require('path');
const { spawn } = require('child_process');

(async () => {
  const [dir, mode, out, extra] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errs = [];
  page.on('pageerror', (e) => errs.push(e.message));
  await page.goto('file://' + path.join(dir, 'reel.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.evaluate(() => Promise.all([...document.images].map((i) => (i.complete ? 0 : new Promise((r) => (i.onload = i.onerror = r))))));
  const total = await page.evaluate(() => window.TOTAL_FRAMES);
  const stage = await page.$('#stage');

  if (mode === 'frames') {
    for (const f of extra.split(',').map(Number)) {
      await page.evaluate((f) => renderFrame(f), f);
      await stage.screenshot({ path: path.join(out, String(f).padStart(4, '0') + '.png') });
    }
  } else {
    const ff = spawn('ffmpeg', ['-v', 'error', '-y',
      '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-',
      '-i', extra,
      '-filter_complex', '[0:v]split[g][c];[g]noise=alls=9:allf=t,format=yuv420p[v];[c]scale=270:480,format=yuv420p[chk];[1:a]loudnorm=I=-14:TP=-1.5:LRA=7,aresample=48000,alimiter=limit=0.82:level=false:attack=1:release=40[a]',
      '-map', '[v]', '-map', '[a]',
      '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', '14M', '-maxrate', '16M', '-bufsize', '24M',
      '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-shortest', '-movflags', '+faststart', out,
      '-map', '[chk]', '-c:v', 'libx264', '-crf', '12', '-preset', 'fast', out.replace('.mp4', '-nograin-check.mp4')],
      { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = 0; f < total; f++) {
      await page.evaluate((f) => renderFrame(f), f);
      const buf = await stage.screenshot({ type: 'jpeg', quality: 95 });
      if (!ff.stdin.write(buf)) await new Promise((r) => ff.stdin.once('drain', r));
    }
    ff.stdin.end();
    await new Promise((r) => ff.on('close', r));
  }
  if (errs.length) console.log('PAGE ERRORS', errs);
  console.log('done', mode, total, 'frames');
  await browser.close();
})();
