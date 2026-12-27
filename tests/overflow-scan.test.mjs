// Runs skills/ui-responsive-audit/references/overflow-scan.js in a real headless browser.
// The browser comes from CHROME_PATH, else the first installed one of BROWSERS.
import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { promisify } from 'node:util';

const SCANNER = fs.readFileSync(
  fileURLToPath(new URL('../skills/ui-responsive-audit/references/overflow-scan.js', import.meta.url)), 'utf8');
const BROWSERS = [
  process.env.CHROME_PATH,
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
];
const browser = BROWSERS.find((candidate) => candidate && fs.existsSync(candidate));
assert.ok(browser, 'No Chrome or Edge found: set CHROME_PATH');

const STYLE = `
  body { margin: 0 }
  .shell { height: 400px; overflow-y: auto }
  .panel { width: 300px; height: 100px; overflow-y: auto }
  .table-wrap { width: 300px; overflow-x: auto }
  .wide { width: 600px; height: 200px }
  .past { width: 200px; height: 20px; margin-inline-start: calc(100vw - 100px) }`;

async function scan(body, dir = 'ltr') {
  const folder = fs.mkdtempSync(path.join(os.tmpdir(), 'overflow-scan-'));
  try {
    const page = path.join(folder, 'page.html');
    fs.writeFileSync(page, `<!doctype html><html dir="${dir}"><meta charset="utf-8"><style>${STYLE}</style>${body}
      <script>${SCANNER}
      document.documentElement.dataset.scan = encodeURIComponent(window.__overflowScan());</script></html>`);
    const { stdout } = await promisify(execFile)(browser, [
      '--headless=new', '--disable-gpu', '--no-sandbox', '--no-first-run', `--user-data-dir=${path.join(folder, 'profile')}`,
      '--window-size=1200,700', '--dump-dom', pathToFileURL(page).href,
    ], { timeout: 60_000, maxBuffer: 10_000_000 });
    return JSON.parse(decodeURIComponent(stdout.match(/data-scan="([^"]*)"/)[1]));
  } finally {
    fs.rmSync(folder, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
  }
}

const found = (entries, name) => entries.some(({ selector }) => selector.endsWith(name));

const OVERFLOWS = [
  ['a panel on a plain page', '<section class="panel"><div class="wide"></div></section>', 'section.panel'],
  ['a panel inside a page shell that only scrolls down',
    '<main class="shell"><section class="panel"><div class="wide"></div></section></main>', 'section.panel'],
  ['the shell itself', '<main class="shell"><div style="width: 200vw; height: 9px"></div></main>', 'main.shell'],
];
for (const [name, body, selector] of OVERFLOWS) {
  test(`reports sideways overflow of ${name}`, async () => {
    const { offenders } = await scan(body);
    assert.ok(found(offenders, selector), JSON.stringify(offenders));
  });
}

const TABLE = '<div class="table-wrap"><table class="wide"><tr><td><p class="wide">x</p></td></tr></table></div>';
for (const [name, body] of [['a plain page', TABLE], ['a page shell', `<main class="shell">${TABLE}</main>`]]) {
  test(`lists only the wrapper of a wide table on ${name}`, async () => {
    const { offenders, pastViewport } = await scan(body);
    assert.deepEqual(offenders.map(({ selector }) => selector.split(' > ').at(-1)), ['div.table-wrap']);
    assert.equal(offenders[0].overflowX, 'auto');
    assert.deepEqual(pastViewport, []);
  });
}

for (const [dir, edge] of [['ltr', 'right'], ['rtl', 'left']]) {
  test(`reports an element past the ${edge} edge in ${dir}`, async () => {
    const { pastViewport } = await scan('<div class="past"></div>', dir);
    assert.deepEqual(pastViewport.map((entry) => entry.edge), [edge]);
  });
}
