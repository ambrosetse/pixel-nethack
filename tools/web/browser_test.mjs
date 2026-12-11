// Plays a web export in a headless browser (Playwright): Chromium, or
// Firefox with BROWSER=firefox. Serve the export with tools/web/serve.py
// first: the threaded build needs its COOP/COEP headers.
//
//   node tools/web/browser_test.mjs smoke http://127.0.0.1:8061/
//       the "Web smoke test" export: waits for the smoke test's verdict
//   node tools/web/browser_test.mjs play http://127.0.0.1:8060/ SCREENS_DIR
//       the "Web" export: title, new game, a few moves, save, reload the
//       page, continue, then a tap and a click on the map; then, with
//       Traditional Chinese and the DawnLike tileset chosen, the title and a
//       new game; a screenshot at each step
//   BROWSER=webkit node tools/web/browser_test.mjs touch http://127.0.0.1:8060/ SCREENS_DIR
//       the "Web" export on an emulated iPhone (WebKit, touch only): taps
//       Settings, a tileset, Close, About and New Game on the title, then
//       the map, checking the page never reloads or crashes; prints the wasm
//       heap, the canvas and WebKit's own memory at the title and in a game
//
// Needs the playwright package and its browsers (npx playwright install
// --with-deps chromium firefox webkit). Exits 0 on pass.

import { mkdirSync, readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { inflateSync } from "node:zlib";
import { chromium, devices, firefox, webkit } from "playwright";

const [mode, url, screens = "web-screens"] = process.argv.slice(2);
if (!["smoke", "play", "touch"].includes(mode) || !url) {
  console.error("usage: browser_test.mjs smoke|play|touch URL [SCREENS_DIR]");
  process.exit(2);
}

const log = [];
const failures = [];
const check = (cond, what) => {
  console.log((cond ? "  ok   " : "  FAIL ") + what);
  if (!cond) failures.push(what);
};
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// HEADED=1 shows the window (under Xvfb in CI): headless Firefox has no
// WebGL 2 without a GPU.
const headless = !process.env.HEADED;
const browser = process.env.BROWSER === "firefox"
  ? await firefox.launch({ headless, firefoxUserPrefs: { "webgl.force-enabled": true } })
  : process.env.BROWSER === "webkit"
  ? await webkit.launch({ headless })
  : await chromium.launch({ headless, args: ["--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader"] });
// The touch run is an iPhone held landscape, as itch.io opens the game on a
// phone: its screen, pixel ratio and touch, and no mouse.
const context = await browser.newContext(mode === "touch"
  ? devices["iPhone 15 landscape"]
  : { viewport: { width: 1280, height: 800 }, hasTouch: true });
// Every wasm memory the page makes, to read the heap's size from.
await context.addInitScript(() => {
  const Memory = WebAssembly.Memory;
  self.__wasmMemories = [];
  WebAssembly.Memory = function (desc) {
    const m = new Memory(desc);
    self.__wasmMemories.push(m);
    return m;
  };
  WebAssembly.Memory.prototype = Memory.prototype;
  // A lost WebGL context, counted before Godot makes its canvas's context.
  // The event does not bubble, so it is caught on its way down.
  self.__contextsLost = 0;
  // Every worker the page starts: Emscripten's pool, and any beyond it.
  const Worker = self.Worker;
  self.__workers = 0;
  self.Worker = function (...args) {
    self.__workers++;
    return new Worker(...args);
  };
  self.Worker.prototype = Worker.prototype;
  addEventListener("webglcontextlost", () => { self.__contextsLost++; }, true);
});
const page = await context.newPage();
let crashed = false;
page.on("crash", () => {
  crashed = true;
  console.log("  [crash] the page's web process died");
});
// Godot answers a lost WebGL context with alert(), which Playwright would
// dismiss without a word: every dialog is a failure.
const dialogs = [];
page.on("dialog", async (d) => {
  dialogs.push(d.message());
  console.log("  [dialog] " + d.message());
  await d.dismiss().catch(() => {});
});
page.on("console", (m) => {
  log.push(m.text());
  console.log("  [page] " + m.text());
});
// Firefox reports the requests it cuts off while leaving a page as errors
// of that page: those are logged, not counted.
let navigating = false;
page.on("pageerror", (e) => {
  if (!navigating) log.push("pageerror: " + e.message);
  console.log("  [pageerror" + (navigating ? ", leaving the page" : "") + "] " + (e.stack || e.message));
});

async function waitFor(pred, ms, what) {
  const end = Date.now() + ms;
  while (Date.now() < end) {
    if (await pred()) return true;
    await sleep(250);
  }
  check(false, what + " (timed out)");
  return false;
}

// Godot's page shell hides #status once the engine is running.
async function open() {
  navigating = true;
  await page.goto(url, { waitUntil: "load" });
  navigating = false;
  check(await page.evaluate(() => self.crossOriginIsolated), "the page is cross-origin isolated");
  await waitFor(async () => log.some((l) => l.includes("features required to run Godot")) || page.evaluate(() => {
    const s = document.getElementById("status");
    return !s || getComputedStyle(s).display === "none" || s.style.visibility === "hidden";
  }), 120000, "the engine starts");
  check(!log.some((l) => l.includes("features required to run Godot")), "the browser has what Godot needs");
}

// user:// is Emscripten's IDBFS mounted at /userfs: its IndexedDB database.
function storedFiles() {
  return page.evaluate(() => new Promise((resolve, reject) => {
    const req = indexedDB.open("/userfs");
    req.onerror = () => reject(req.error);
    req.onsuccess = () => {
      const db = req.result;
      if (!db.objectStoreNames.contains("FILE_DATA")) return resolve([]);
      const keys = db.transaction("FILE_DATA", "readonly").objectStore("FILE_DATA").getAllKeys();
      keys.onsuccess = () => resolve(keys.result.map(String));
      keys.onerror = () => reject(keys.error);
    };
  }));
}

let shot = 0;
async function screenshot(name) {
  mkdirSync(screens, { recursive: true });
  const file = join(screens, String(++shot).padStart(2, "0") + "-" + name + ".png");
  await page.screenshot({ path: file });
  console.log("  screenshot " + file);
}

async function key(k, wait = 600) {
  await page.keyboard.press(k);
  await sleep(wait);
}

async function smoke() {
  await open();
  if (failures.length) return;
  await waitFor(() => log.some((l) => /SMOKE TEST (PASSED|FAILED)/.test(l)), 300000, "the smoke test finishes");
  check(log.some((l) => l.includes("SMOKE TEST PASSED")), "the smoke test passes in the browser");
}

async function play() {
  await open();
  if (failures.length) return;
  await sleep(3000);
  const canvas = page.locator("#canvas");
  const box = await canvas.boundingBox();
  await screenshot("title");

  // New Game has the focus on a first run: Random character is the control
  // before it, so no role menus come up.
  await key("Shift+Tab");
  await key("Space");
  await key("Tab");
  await key("Enter", 8000);
  await screenshot("new-game");
  check((await storedFiles()).some((f) => f.endsWith("/pixelnethack/profile.cfg")),
        "the player profile is stored in IndexedDB");

  // The intro text, NetHack's tutorial question (b: just start play; if it
  // is not asked, a harmless step), then a few steps.
  await key("Escape", 1500);
  await screenshot("intro-closed");
  await key("b", 1500);
  for (const k of ["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp", "ArrowRight"]) await key(k, 700);
  await screenshot("moved");

  // NetHack's save command, confirmed; the game ends and the title returns.
  await key("Shift+S", 1500);
  await screenshot("save-prompt");
  await key("y", 8000);
  await screenshot("saved");
  await waitFor(async () => (await storedFiles()).some((f) => f.includes("/nethack/save/")),
                15000, "the save file reaches IndexedDB");

  navigating = true;
  await page.reload({ waitUntil: "load" });
  await open();
  await sleep(3000);
  await screenshot("reloaded-title");
  const kept = await storedFiles();
  check(kept.some((f) => f.includes("/nethack/save/")), "the save survives a page reload");
  check(kept.some((f) => f.endsWith("/pixelnethack/profile.cfg")), "the profile survives a page reload");

  // Continue has the focus when there is a save.
  await key("Enter", 10000);
  await screenshot("restored");
  await key("Escape", 1000);

  // Touch, then mouse: a tap and a click beside the hero (the map follows it).
  const cx = box.x + box.width / 2, cy = box.y + box.height / 2;
  await page.touchscreen.tap(cx + 64, cy);
  await sleep(1500);
  await screenshot("tapped");
  await page.mouse.click(cx - 64, cy);
  await sleep(1500);
  await screenshot("clicked");

  // Another language, then another tileset, each written into user:// from
  // a page of the same site that runs no game (a running one would sync over
  // it). user:// is a folder of /userfs: the one the profile is in.
  const profile = (await storedFiles()).find((f) => f.endsWith("/pixelnethack/profile.cfg"));
  const settings = profile.slice(0, -"pixelnethack/profile.cfg".length) + "settings.cfg";
  for (const [name, text] of [["zh_TW", '[language]\ncode="zh_TW"\n'],
                              ["dawnlike", '[language]\ncode="en"\n\n[tiles]\ntileset="dawnlike"\n']]) {
    navigating = true;
    await page.goto(new URL("index.icon.png", url).href);
    await page.evaluate(([path, text]) => new Promise((resolve, reject) => {
      const req = indexedDB.open("/userfs");
      req.onerror = () => reject(req.error);
      req.onsuccess = () => {
        const tx = req.result.transaction("FILE_DATA", "readwrite");
        tx.objectStore("FILE_DATA").put({ timestamp: new Date(), mode: 0o100644,
          contents: new TextEncoder().encode(text) }, path);
        tx.oncomplete = () => resolve();
        tx.onerror = () => reject(tx.error);
      };
    }), [settings, text]);
    const before = log.length;
    await open();
    check((await storedFiles()).includes(settings), name + ": the settings are where user:// is");
    await sleep(3000);
    await screenshot("title-" + name);
    // Continue or New Game, whichever has the focus: a game either way.
    await key("Enter", 10000);
    await key("Escape", 1500);
    await key("b", 1500);
    await key("ArrowRight", 1000);
    await screenshot("game-" + name);
    const errors = log.slice(before).filter((l) => /NetHackSession:|SCRIPT ERROR|pageerror|Aborted\(/.test(l));
    check(errors.length === 0, name + ": a game starts and plays" + (errors.length ? ": " + errors[0] : ""));
  }
}

// WebKit's web content processes' resident memory, current and peak, in MB
// (Linux /proc; empty elsewhere). It includes the canvas and WebGL textures
// headless WebKit keeps in that process.
function webkitMemory() {
  const out = [];
  try {
    for (const pid of readdirSync("/proc").filter((d) => /^\d+$/.test(d))) {
      try {
        const status = readFileSync(`/proc/${pid}/status`, "utf8");
        if (!/^Name:\s+(WPE|WebKit)WebProces/m.test(status)) continue;
        const kb = (k) => Number((status.match(new RegExp(`^${k}:\\s+(\\d+)`, "m")) || [])[1] || 0);
        out.push({ rss: Math.round(kb("VmRSS") / 1024), peak: Math.round(kb("VmHWM") / 1024) });
      } catch { /* the process ended */ }
    }
  } catch { /* no /proc */ }
  return out.sort((a, b) => b.rss - a.rss)[0];
}

async function memory(when) {
  const m = await page.evaluate(() => {
    const c = document.getElementById("canvas");
    return {
      heap: Math.max(0, ...(self.__wasmMemories || []).map((x) => x.buffer.byteLength)) / 1048576,
      canvas: c ? `${c.width}x${c.height} at ${devicePixelRatio}x` : "none",
      workers: self.__workers,
    };
  });
  const w = webkitMemory();
  console.log(`  memory, ${when}: wasm heap ${m.heap.toFixed(0)} MB, canvas ${m.canvas}, ${m.workers} workers`
    + (w ? `, WebKit web process ${w.rss} MB (peak ${w.peak} MB)` : ""));
}

// Taps at a point given as fractions of the screen, then checks the page is
// the same page: not reloaded (the marker set after it opened is still
// there), not crashed, its WebGL context never lost and no dialog raised.
async function tap([fx, fy], what, wait = 3000) {
  const vp = page.viewportSize();
  await page.touchscreen.tap(Math.round(vp.width * fx), Math.round(vp.height * fy));
  await sleep(wait);
  const state = crashed ? null : await page.evaluate(() => ({
    same: self.__sameDocument === true, lost: self.__contextsLost,
  })).catch(() => null);
  const same = state !== null && state.same;
  check(same, what + ": the page does not reload");
  const intact = same && state.lost === 0 && dialogs.length === 0;
  if (same) check(intact, what + ": WebGL keeps its context and no dialog comes up");
  await screenshot(what.toLowerCase().replace(/[^a-z]+/g, "-"));
  return intact;
}

// The colour of the screen's top-left pixel of a point given as fractions of
// the screen: the first pixel of an 8-bit RGB(A) screenshot PNG of it.
async function colourAt([fx, fy]) {
  const vp = page.viewportSize();
  const png = await page.screenshot({ clip: { x: Math.round(vp.width * fx), y: Math.round(vp.height * fy), width: 1, height: 1 } });
  let at = 8;
  let channels = 4;
  const idat = [];
  while (at < png.length) {
    const len = png.readUInt32BE(at);
    const type = png.toString("ascii", at + 4, at + 8);
    if (type === "IHDR") channels = { 2: 3, 6: 4 }[png[at + 8 + 9]] || 4;
    if (type === "IDAT") idat.push(png.subarray(at + 8, at + 8 + len));
    at += 12 + len;
  }
  // One filter byte, then the row; a first row's filters need no other row,
  // and for its first pixel every filter leaves the bytes as they are.
  const row = inflateSync(Buffer.concat(idat));
  return [row[1], row[2], row[3]].slice(0, Math.min(3, channels));
}

const isRed = ([r, g, b]) => r > 120 && r > 2 * g && r > 2 * b;

// The controls the touch run taps, as fractions of the iPhone's landscape
// screen.
const TITLE = { random: [0.62, 0.48], newGame: [0.5, 0.57], settings: [0.5, 0.67], about: [0.5, 0.77] };
const SAVED_TITLE = { continueGame: [0.5, 0.34] };
const STATUS = { hpBar: [0.1, 0.047] };
const SETTINGS = { crypt: [0.5, 0.84], close: [0.5, 0.94] };
const ABOUT = { close: [0.5, 0.94] };
const INTRO = { close: [0.77, 0.78] };
const TUTORIAL = { skip: [0.5, 0.44] };
const MAP = { beside: [0.6, 0.5] };

// From the title: a new game with a random character, past the intro and the
// tutorial question, and a step on the map.
async function newGame(label) {
  if (!await tap(TITLE.random, label + ": tap Random character", 1500)) return false;
  if (!await tap(TITLE.newGame, label + ": tap New Game", 10000)) return false;
  check((await storedFiles()).some((f) => f.endsWith("/pixelnethack/profile.cfg")),
        label + ": a game started by touch stores the player profile");
  await memory(label + ", in a game");
  if (!await tap(INTRO.close, label + ": close the intro", 2000)) return false;
  if (!await tap(TUTORIAL.skip, label + ": skip the tutorial", 2000)) return false;
  return await tap(MAP.beside, label + ": tap the map", 2000);
}

async function touch() {
  await open();
  if (failures.length) return;
  await page.evaluate(() => { self.__sameDocument = true; });
  await sleep(3000);
  await screenshot("title");
  await memory("title");

  if (!await tap(TITLE.settings, "Tap Settings")) return;
  await memory("Settings open");
  if (!await tap(SETTINGS.crypt, "Choose Crypt", 5000)) return;
  await memory("Crypt chosen");
  if (!await tap(SETTINGS.close, "Close Settings")) return;
  if (!await tap(TITLE.about, "Tap About")) return;
  if (!await tap(ABOUT.close, "Close About")) return;
  await waitFor(async () => (await storedFiles()).some((f) => f.endsWith("/settings.cfg")),
                15000, "the tileset chosen by touch is stored");

  if (!await newGame("First game")) return;
  // Saving ends the game and the title comes back with Continue; continuing
  // starts a game thread again in the same page, on a worker the first one
  // left. The HP bar fills red once NetHack has restored the hero.
  await key("Shift+S", 1500);
  await key("y", 8000);
  await screenshot("saved");
  if (!await waitFor(() => storedFiles().then((files) => files.some((f) => f.includes("/nethack/save/"))),
                     15000, "the first game's save reaches IndexedDB")) return;
  if (!await tap(SAVED_TITLE.continueGame, "Tap Continue", 2000)) return;
  const restoredAt = Date.now();
  if (!await waitFor(async () => isRed(await colourAt(STATUS.hpBar)), 60000,
                     "Continue restores the saved game in the same page")) return;
  console.log(`  the saved game was back ${((Date.now() - restoredAt) / 1000).toFixed(1)} s after the tap`);
  await memory("second game, in a game");
  if (!await tap(MAP.beside, "Second game: tap the map", 2000)) return;
  await memory("after two games");
  const errors = log.filter((l) => /NetHackSession:|SCRIPT ERROR|pageerror|Aborted\(/.test(l));
  check(errors.length === 0, "games start and play by touch" + (errors.length ? ": " + errors[0] : ""));
}

try {
  await ({ smoke, play, touch })[mode]();
} catch (e) {
  check(false, "error: " + e.message);
} finally {
  const errors = log.filter((l) => /NetHackSession:|SCRIPT ERROR|pageerror|Aborted\(/.test(l));
  check(errors.length === 0, "no engine or script errors in the console" + (errors.length ? ": " + errors.slice(0, 5).join(" | ") : ""));
  check(dialogs.length === 0, "no dialog came up" + (dialogs.length ? ": " + dialogs[0] : ""));
  await browser.close();
}
console.log(failures.length ? "BROWSER TEST FAILED" : "BROWSER TEST PASSED");
process.exit(failures.length ? 1 : 0);
