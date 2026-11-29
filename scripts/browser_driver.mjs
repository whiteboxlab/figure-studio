// Standalone zero-dependency isolated headless Chromium/Edge CDP driver (Node 22+).
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join } from 'node:path';

export function locateChromiumBinary() {
  const envBin = process.env.FIGURE_STUDIO_CHROME?.trim() || process.env.CHROME_PATH?.trim();
  if (envBin && existsSync(envBin)) return envBin;

  const winCandidates = [
    `${process.env.PROGRAMFILES}\\Google\\Chrome\\Application\\chrome.exe`,
    `${process.env['PROGRAMFILES(X86)']}\\Google\\Chrome\\Application\\chrome.exe`,
    `${process.env.LOCALAPPDATA}\\Google\\Chrome\\Application\\chrome.exe`,
    `${process.env['PROGRAMFILES(X86)']}\\Microsoft\\Edge\\Application\\msedge.exe`,
    `${process.env.PROGRAMFILES}\\Microsoft\\Edge\\Application\\msedge.exe`,
  ];
  const macCandidates = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
  ];
  const candidates = process.platform === 'win32' ? winCandidates : process.platform === 'darwin' ? macCandidates : [];
  for (const p of candidates) {
    if (p && existsSync(p)) return p;
  }

  const whichCmd = process.platform === 'win32' ? 'where.exe' : 'which';
  for (const bin of ['google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge']) {
    const out = spawnSync(whichCmd, [bin], { encoding: 'utf8' });
    if (out.status === 0 && out.stdout.trim()) return out.stdout.trim().split(/\r?\n/)[0];
  }
  throw new Error('No Chromium/Chrome/Edge executable found. Set FIGURE_STUDIO_CHROME or CHROME_PATH.');
}

export class CDPSession {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.ws = null;
    this.seq = 1;
    this.inflight = new Map();
  }

  async open() {
    this.ws = new WebSocket(this.wsUrl);
    await new Promise((resolve, reject) => {
      this.ws.onopen = resolve;
      this.ws.onerror = (err) => reject(new Error(`WebSocket error: ${err?.message || err}`));
    });
    this.ws.onmessage = (ev) => {
      const msg = JSON.parse(String(ev.data));
      if (msg.id && this.inflight.has(msg.id)) {
        const { resolve, reject } = this.inflight.get(msg.id);
        this.inflight.delete(msg.id);
        if (msg.error) reject(new Error(`CDP ${msg.error.code}: ${msg.error.message}`));
        else resolve(msg.result);
      }
    };
  }

  call(method, params = {}, sessionId = undefined) {
    const id = this.seq++;
    return new Promise((resolve, reject) => {
      this.inflight.set(id, { resolve, reject });
      const packet = sessionId ? { id, method, params, sessionId } : { id, method, params };
      this.ws.send(JSON.stringify(packet));
    });
  }

  async closeBrowser() {
    if (!this.ws || this.ws.readyState !== WebSocket.OPEN) return;
    await new Promise((resolve) => {
      const t = setTimeout(resolve, 2500);
      this.ws.onclose = () => { clearTimeout(t); resolve(); };
      try { this.ws.send(JSON.stringify({ id: 999999, method: 'Browser.close' })); }
      catch { clearTimeout(t); resolve(); }
    });
  }
}

export async function withHeadlessPage(fn, { timeoutMs = 40000 } = {}) {
  const binary = locateChromiumBinary();
  const userDir = mkdtempSync(join(tmpdir(), 'figstudio-'));
  const proc = spawn(binary, [
    '--headless=new',
    '--disable-gpu-sandbox',
    '--enable-unsafe-swiftshader',
    '--remote-debugging-port=0',
    `--user-data-dir=${userDir}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-extensions',
    '--hide-scrollbars',
    '--mute-audio',
    'about:blank',
  ], { stdio: ['ignore', 'ignore', 'pipe'] });

  const portPath = join(userDir, 'DevToolsActivePort');
  const wsUrl = await new Promise((resolve, reject) => {
    let stderr = '';
    const deadline = setTimeout(() => finish(new Error('Headless browser launch timed out')), timeoutMs);
    const poll = setInterval(() => {
      try {
        const lines = readFileSync(portPath, 'utf8').trim().split('\n').map((s) => s.trim());
        if (/^\d+$/.test(lines[0]) && lines[1]?.startsWith('/devtools/browser/')) {
          finish(null, `ws://127.0.0.1:${lines[0]}${lines[1]}`);
        }
      } catch {}
    }, 80);

    const onData = (buf) => {
      stderr += String(buf);
      const m = stderr.match(/DevTools listening on (ws:\/\/\S+)/);
      if (m) finish(null, m[1]);
    };
    const onErr = (e) => finish(e);
    const onExit = (code) => finish(new Error(`Browser exited early (code=${code})`));

    function finish(err, url) {
      clearTimeout(deadline);
      clearInterval(poll);
      proc.stderr.off('data', onData);
      proc.off('error', onErr);
      proc.off('exit', onExit);
      err ? reject(err) : resolve(url);
    }

    proc.stderr.on('data', onData);
    proc.once('error', onErr);
    proc.once('exit', onExit);
  });

  const cdp = new CDPSession(wsUrl);
  try {
    await cdp.open();
    const { targetId } = await cdp.call('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await cdp.call('Target.attachToTarget', { targetId, flatten: true });
    await cdp.call('Page.enable', {}, sessionId);
    await cdp.call('Runtime.enable', {}, sessionId);
    return await fn(cdp, sessionId);
  } finally {
    await cdp.closeBrowser().catch(() => {});
    try { proc.kill(); } catch {}
    // Ensure isolated profile directory is cleanly removed
    const tag = basename(userDir);
    try {
      rmSync(userDir, { recursive: true, force: true, maxRetries: 6, retryDelay: 80 });
    } catch {
      if (process.platform === 'win32') {
        spawnSync('powershell.exe', [
          '-NoProfile', '-NonInteractive', '-Command',
          `Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine.Contains('${tag}') } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }`,
        ], { windowsHide: true, timeout: 8000 });
        try { rmSync(userDir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); } catch {}
      }
    }
  }
}
