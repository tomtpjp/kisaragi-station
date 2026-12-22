# きさらぎ駅 (GitHub Pages + 定時自動更新)

このサイトは GitHub Pages（`main` ブランチのルートから配信）で公開し、Claude の予定タスクが毎日、新しい文章・レイアウト・画像を自分で作って更新します。手順と品質の基準は `prompts/daily-update.md`、写真の撮り方は `tools/render/README.md` を参照してください。

（以前は GitHub Actions で更新していましたが、ワークフローは削除しました。以下の 3〜5 は当時の手順です。）

## 1. GitHub リポジトリ作成

GitHub 上で新規リポジトリを作成してください（例: `kisaragi-station`）。

## 2. ローカルから初回Push

このフォルダで実行:

```bash
git add .
git commit -m "feat: initial kisaragi station site"
git branch -M main
git remote add origin https://github.com/<YOUR_ACCOUNT>/<YOUR_REPO>.git
git push -u origin main
```

## 3. GitHub Pages 設定

GitHub リポジトリの `Settings` -> `Pages` で:

- Build and deployment: `GitHub Actions`

## 4. 自動更新ワークフロー

ファイル: `.github/workflows/pages-scheduled-update.yml`

- 毎日 `00:00 JST`（`15:00 UTC`）に実行
- `scripts/daily-update.js` が `index.html` / `styles.css` を再生成
- お知らせ・上部ヒーロー画像に加えて、配色テーマとレイアウトも日替わりで見直し
- 上部ヒーロー画像は `assets/generated-hero.svg` を毎日ランダム生成
- 変更があれば自動コミットしてPush
- そのまま GitHub Pages へ再デプロイ

## 5. 手動実行

GitHub の `Actions` タブから `Scheduled Site Update and Deploy` を選び、`Run workflow` で即時実行できます。

## 6. 更新内容を変える

更新文言は `scripts/daily-update.js` の `notices` 配列を編集してください。

上部画像の生成ルールは `scripts/daily-update.js` の `generateHeroSvg` を編集してください。

日次の見た目（配色/タイポ/レイアウト）を変更したい場合は、同ファイル内の以下を編集してください。

- `themeVariants`
- `layoutVariants`
- `fontVariants`

## 補足

- 時刻は JST 固定で記録されます。
- 自動更新対象は `index.html` の以下マーカー範囲です。
  - `<!-- AUTO_HERO_START -->`
  - `<!-- AUTO_HERO_END -->`
  - `<!-- AUTO_NOTICE_START -->`
  - `<!-- AUTO_NOTICE_END -->`

- 生成画像ファイル:
  - `assets/generated-hero.svg`
