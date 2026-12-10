import { createServer } from 'node:http';
import { readFile, rename, unlink } from 'node:fs/promises';
import { resolve, join, extname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { chromium } from 'playwright';
import browserBinary from '@sparticuz/chromium';

const [specPath, outputPath] = process.argv.slice(2);
const spec = JSON.parse(await readFile(specPath, 'utf8'));
const root = fileURLToPath(new URL('.', import.meta.url));
const output = resolve(outputPath);
const scripts = new Set([
  '/shadow-stage.mjs','/shadow-state.mjs',
  '/market-stage.mjs','/wagon-state.mjs',
  '/letter-stage.mjs', '/envelope-path.mjs', '/letter-actors.mjs',
  '/index.html', '/town.mjs', '/button-stage.mjs', '/world-stage.mjs', '/kingdom-stage.mjs', '/mystery-stage.mjs', '/node_modules/three/build/three.module.js',
  '/node_modules/three/build/three.core.js',
  '/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js'
]);
const types = { '.html': 'text/html', '.mjs': 'text/javascript', '.js': 'text/javascript' };
const server = createServer(async (request, response) => {
  if (request.url === '/spec.json') {
    response.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(spec));
    return;
  }
  if (!scripts.has(request.url)) {
    response.writeHead(404).end();
    return;
  }
  try {
    const source = await readFile(join(root, request.url));
    response.writeHead(200, { 'Content-Type': types[extname(request.url)] }).end(source);
  } catch {
    response.writeHead(404).end();
  }
}).listen(0, '127.0.0.1');
await once(server, 'listening');

let browser;
try {
  browser = await chromium.launch({
    executablePath: await browserBinary.executablePath(),
    args: [...browserBinary.args.filter(arg => !/^--(?:disable-webgl|use-gl|use-angle)/.test(arg)),
      '--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
  });
  const page = await browser.newPage({ viewport: { width: spec.width, height: spec.height } });
  page.on('pageerror', error => console.error(error.message));
  await page.goto('http://127.0.0.1:' + server.address().port + '/index.html');
  await page.waitForFunction(() => typeof window.renderFrame === 'function');
  for (const [index, shot] of spec.shots.entries()) {
    const path = join(output, 'motion_' + index + '.mp4');
    const temporary = path + '.partial';
    const encode = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '25',
      '-vcodec', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-threads', '2', '-preset', 'veryfast',
      '-crf', '19', '-pix_fmt', 'yuv420p', '-f', 'mp4', temporary], { stdio: ['pipe', 'ignore', 'inherit'] });
    const done = once(encode, 'close');
    encode.stdin.on('error', () => encode.kill());
    try {
      const png = async (frame) => Buffer.from(await page.evaluate(
        ([i, progress, t]) => window.renderFrame(i, progress, t),
        [index, frame / Math.max(1, shot.frames - 1), frame / 25]), 'base64');
      for (let frame = 0; frame < shot.frames; frame++) {
        if (encode.exitCode !== null || encode.stdin.destroyed) throw new Error('Encoder closed early');
        if (!encode.stdin.write(await png(frame))) {
          await Promise.race([once(encode.stdin, 'drain'), done]);
        }
      }
      encode.stdin.end();
      const [code] = await done;
      if (code !== 0) throw new Error('FFmpeg failed on scene ' + (index + 1));
      await rename(temporary, path);
      console.log('Animated scene', index + 1, shot.setting, shot.frames);
    } catch (error) {
      encode.stdin.destroy();
      encode.kill();
      await done.catch(() => {});
      await unlink(temporary).catch(() => {});
      throw error;
    }
  }
} finally {
  if (browser) await browser.close();
  server.close();
}
