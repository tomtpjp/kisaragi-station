/* スマホ相当の画面で実際にスクロールし、描画の重さを測る（prompts/daily-update.md「軽さの基準」）。
 * tools/check_page.js から呼ばれる。
 *
 * 重さ = スクロール中に描画プロセスが使った CPU 時間を、同じページから装飾を外した状態と比べた倍率。
 * 実機の fps ではなく目安。引っ掛かりの出た 12/25 の初版と、直したあとの差がはっきり出るように選んである。
 */
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

const MAX_LOAD = 2;
const MAX_IMAGE_KB = 900;
const MAX_BLOCK_MS = 100;
const DISTANCE = 4000;
const PLAIN = "*,*::before,*::after{animation:none!important;backdrop-filter:none!important;filter:none!important;mix-blend-mode:normal!important}" +
  "body>[aria-hidden]{display:none!important}";

// ページの中で実行: 重くなると分かっている書き方を探す
function findHeavy() {
  const found = new Set(), screen = innerWidth * innerHeight;
  const area = e => { const r = e.getBoundingClientRect(); return r.width * r.height; };
  const name = e => e.tagName.toLowerCase() + (e.id ? "#" + e.id : "") + [...e.classList].map(c => "." + c).join("");
  for (const e of document.querySelectorAll("*")) {
    for (const pseudo of [null, "::before", "::after"]) {
      const c = getComputedStyle(e, pseudo);
      if (pseudo && c.content === "none") continue;
      const n = name(e) + (pseudo || "");
      const blur = Math.max(0, ...[...c.boxShadow.matchAll(/(?:-?[\d.]+px ){2}([\d.]+)px/g)].map(m => +m[1]));
      if (!pseudo && blur > 16 && area(e) > screen / 4) found.add(`大きな要素の影のぼかし ${blur}px: ` + n);
      if ((c.backdropFilter || "none") !== "none") found.add("backdrop-filter: " + n);
      if (c.position === "fixed" && c.display !== "none" && (pseudo || area(e) > screen / 3)) found.add("画面に固定した大きな層: " + n);
      if (c.backgroundAttachment.includes("fixed")) found.add("background-attachment: fixed: " + n);
      if (!pseudo && area(e) > 12000 && (c.filter !== "none" || c.mixBlendMode !== "normal")) found.add("大きな要素の filter / mix-blend-mode: " + n);
    }
  }
  for (const a of document.getAnimations()) {
    const t = a.effect.target;
    if (t && a.effect.getTiming().iterations === Infinity) found.add("終わらないアニメーション: " + name(t) + (a.effect.pseudoElement || ""));
  }
  return [...found];
}

async function scrollOnce(browser, dir, css) {
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  const p = await ctx.newPage();
  await p.goto("file://" + dir + "/index.html");
  if (css) await p.addStyleTag({ content: css });
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(1500); // 出現アニメーションが終わるのを待つ
  const heavy = await p.evaluate(findHeavy);
  const page = await ctx.newCDPSession(p);
  const sys = await browser.newBrowserCDPSession();
  const gpu = async () => (await sys.send("SystemInfo.getProcessInfo")).processInfo.filter(i => i.type === "GPU").reduce((s, i) => s + i.cpuTime, 0);
  await page.send("Emulation.setCPUThrottlingRate", { rate: 4 });
  await p.evaluate(() => {
    window.__long = [0];
    new PerformanceObserver(l => l.getEntries().forEach(e => window.__long.push(Math.round(e.duration)))).observe({ type: "longtask" });
  });
  const from = await gpu();
  // touch の合成ではスクロールしないことがあるので mouse（ホイール）で送る
  await page.send("Input.synthesizeScrollGesture", { x: 195, y: 600, yDistance: -DISTANCE, speed: 1500, gestureSourceType: "mouse" });
  const cpu = (await gpu()) - from;
  const r = await p.evaluate(() => ({
    y: scrollY,
    room: document.documentElement.scrollHeight - innerHeight,
    block: Math.max(...window.__long),
    images: [...new Set([...document.images].map(i => i.getAttribute("src").split("?")[0]))]
  }));
  await ctx.close();
  if (r.y < Math.min(DISTANCE, r.room) - 50) throw new Error(`計測中にスクロールできていない: ${r.y}px`);
  return { cpu, heavy, block: r.block, images: r.images };
}

async function measure(browser, dir) {
  const full = [], plain = [];
  for (let i = 0; i < 2; i++) {
    full.push(await scrollOnce(browser, dir));
    plain.push(await scrollOnce(browser, dir, PLAIN));
  }
  const least = a => Math.min(...a.map(r => r.cpu)); // ほかの処理の混入が少ない方
  return { load: least(full) / least(plain), block: Math.min(...full.map(r => r.block)), heavy: full[0].heavy, images: full[0].images };
}

/** 前回と今日のページを測り、今日のページの問題点を配列で返す */
module.exports = async function checkScroll(prevDir, todayDir) {
  // 実際の描画に近い、通常版の Chromium で測る（軽量版は合成処理が違う）
  const browser = await chromium.launch({ channel: "chromium" });
  try {
    const prev = await measure(browser, prevDir), today = await measure(browser, todayDir);
    const bad = [...today.heavy];
    if (today.load > MAX_LOAD) bad.push(`スクロール時の描画が重い: ${today.load.toFixed(1)}倍（上限 ${MAX_LOAD}倍）`);
    if (today.block > MAX_BLOCK_MS) bad.push(`スクロール中に処理が ${today.block}ms 止まる（上限 ${MAX_BLOCK_MS}ms、CPU 4倍遅延時）`);
    const local = today.images.filter(f => !/^(data|https?):/.test(f)).map(f => path.join(todayDir, f)).filter(f => fs.existsSync(f));
    const kb = Math.round(local.reduce((s, f) => s + fs.statSync(f).size, 0) / 1024);
    if (kb > MAX_IMAGE_KB) bad.push(`画像の合計が ${kb}KB（上限 ${MAX_IMAGE_KB}KB）`);
    console.log(`スマホでのスクロールの重さ（装飾なし = 1.0）: 前回 ${prev.load.toFixed(1)} → 今日 ${today.load.toFixed(1)} ／ 最長の停止 ${today.block}ms ／ 画像 ${kb}KB`);
    return bad.map(b => "[軽さ] " + b);
  } finally {
    await browser.close();
  }
};
