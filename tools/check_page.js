#!/usr/bin/env node
/* 公開前の品質チェック。
 *   node tools/check_page.js [出力先=/tmp/ksr-check]
 * 今のページを「基準（12/21版）」「前回公開版（origin/main）」と同じ条件で撮影して横に並べ、
 * 画像切れ・横はみ出し・スクリプトのエラー・更新日時も調べる。
 * スマホ相当のスクロールの重さも測る（tools/scroll_load.js、40秒ほど）。問題があれば終了コード 1。
 */
const { execSync } = require("child_process");
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
const checkScroll = require("./scroll_load");

const BASE = "3cf6f7bfbf268d070dc6a207f52ce6ff5f956752";
const root = path.resolve(__dirname, "..");
const out = path.resolve(process.argv[2] || "/tmp/ksr-check");
fs.mkdirSync(out, { recursive: true });
const unpack = (ref, dir) => {
  const d = path.join(out, dir);
  fs.mkdirSync(d, { recursive: true });
  execSync(`git archive ${ref} | tar x -C "${d}"`, { cwd: root, shell: "/bin/bash" });
  return d;
};
const pages = { base: unpack(BASE, "base"), prev: unpack("origin/main", "prev"), today: root };

(async () => {
  const b = await chromium.launch();
  const bad = [];
  for (const [view, width, height] of [["desktop", 1280, 800], ["mobile", 390, 844]]) {
    const shots = [];
    for (const [name, dir] of Object.entries(pages)) {
      const p = await b.newPage({ viewport: { width, height }, reducedMotion: "reduce" });
      const errs = [];
      p.on("pageerror", e => errs.push("スクリプトエラー: " + e.message));
      await p.goto("file://" + dir + "/index.html");
      const r = await p.evaluate(async () => {
        document.querySelectorAll("img").forEach(i => (i.loading = "eager"));
        await Promise.all([...document.images].map(i => i.decode().catch(() => 0)));
        await document.fonts.ready;
        const small = new Set();
        for (const e of document.querySelectorAll("body *")) {
          const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
          if (own && !["SCRIPT", "STYLE"].includes(e.tagName) && parseFloat(getComputedStyle(e).fontSize) < 12.5) small.add(e.textContent.trim().slice(0, 16));
        }
        return {
          broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.getAttribute("src")),
          noalt: [...document.images].filter(i => !i.alt).length,
          over: document.documentElement.scrollWidth - innerWidth,
          small: [...small],
          updated: document.querySelector("#last-updated")?.dateTime || "",
          jp: new Date().toLocaleDateString("sv-SE", { timeZone: "Asia/Tokyo" })
        };
      });
      await p.waitForTimeout(1500); // 出現アニメーションが終わるのを待つ
      const f = path.join(out, `${name}-${view}.png`);
      await p.screenshot({ path: f, fullPage: true });
      shots.push(f);
      if (name === "today") {
        r.broken.forEach(s => errs.push("画像切れ: " + s));
        if (r.noalt) errs.push("alt の無い画像: " + r.noalt);
        if (r.over > 0) errs.push("横はみ出し: " + r.over + "px");
        if (r.small.length) errs.push("小さすぎる文字: " + r.small.join(" / "));
        if (!r.updated.startsWith(r.jp)) errs.push("最終自動更新が今日ではない: " + r.updated);
        errs.forEach(e => bad.push(`[${view}] ${e}`));
      }
      await p.close();
    }
    const c = await b.newPage({ viewport: { width: 1920, height: 600 } });
    const cell = f => `<figure><figcaption>${path.basename(f)}</figcaption><img src="data:image/png;base64,${fs.readFileSync(f).toString("base64")}"></figure>`;
    await c.setContent(`<style>body{margin:0;display:flex;gap:12px;align-items:start;background:#888}figure{margin:0;flex:1}img{width:100%;display:block}</style>${shots.map(cell).join("")}`);
    await c.waitForTimeout(300);
    await c.screenshot({ path: path.join(out, `compare-${view}.png`), fullPage: true });
  }
  await b.close();
  bad.push(...await checkScroll(pages.prev, pages.today));
  console.log(bad.length ? "要修正:\n" + bad.join("\n") : "自動チェックは問題なし");
  console.log(`見比べる画像: ${out}/compare-desktop.png, ${out}/compare-mobile.png（左から 基準12/21・前回・今日）`);
  process.exit(bad.length ? 1 : 0);
})();
