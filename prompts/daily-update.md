# きさらぎ駅HP 毎日更新プロンプト（Claude用）

以前は GitHub Actions（`.github/workflows/pages-scheduled-update.yml`）が毎日 00:00 JST に実行していた処理を、Claude の予定タスクで行うための指示です。

## 毎日の手順

1. リポジトリ `tomtpjp/kisaragi-station` の `main` を最新にする。
2. リポジトリのルートで `node scripts/daily-update.js` を実行する。
   - `index.html` / `styles.css` / `assets/generated-hero.svg` / `scripts/element-state.json` が日付をシードに再生成されます。
   - 配色・レイアウト・フォント・ヒーロー画像・各種文言が日替わりになり、任意要素（お知らせ・時刻表・凡例・フッター）が1日1つずつ追加または削除されます。
3. 変更を確認する（HTML が壊れていないこと、`最終自動更新` の日時が今日の JST になっていること）。
4. 上記4ファイルだけを `git add` し、メッセージ `chore: scheduled homepage update` でコミットして `main` に push する。変更が無ければ何もしない。
5. GitHub Pages は `main` ブランチのルートから配信されるので、push 後数分で https://tomtpjp.github.io/kisaragi-station/ に反映される。反映を確認する。

## 更新内容を変えたいとき

- お知らせ文言: `scripts/daily-update.js` の `notices`
- ヒーロー画像: 同 `generateHeroSvg`
- 見た目: 同 `themeVariants` / `layoutVariants` / `fontVariants`
- 日替わりで増減する要素: 同 `allOptionalElements`
