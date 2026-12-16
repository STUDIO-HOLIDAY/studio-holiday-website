# STUDIO HOLIDAY コーポレートサイト

https://studioholiday.jp/ のソースです。リポジトリのルートは、本番で公開しているファイルと同じ並びになっています。

| | URL | 更新のされ方 |
| --- | --- | --- |
| 本番 | https://studioholiday.jp/ | エックスサーバーに zip を上げた時だけ変わる（[本番を更新する](#本番を更新する)）。GitHub に push しても変わらない |
| 確認用 | https://studio-holiday.github.io/studio-holiday-website/ | `main` に push した時と毎朝、microCMS の最新で作り直して公開される。本番と同じ中身で、検索除けが付いている |

事例とメンバーの中身は microCMS で編集します。設定とAPIの項目は [docs/cms-setup.md](docs/cms-setup.md) にあります。

## 手元で見る

ルートで静的サーバーを立てて、`http://localhost:8931/` を開きます。Claude Code では `.claude/launch.json` の `static` で同じものが立ち上がります。

```bash
python3 -m http.server 8931
```

まだ公開していない事業ページ（下の表を参照）も、手元では見られます。

## ファイルの置き場所

| 場所 | 中身 |
| --- | --- |
| `index.html` | TOP |
| `works/` | 事例の一覧と詳細ページ（microCMS から生成） |
| `members/` | メンバーの一覧と詳細ページ（microCMS から生成） |
| `work.html` | 旧URL（`work.html?id=…`）を事例ページへ転送するページ |
| `design-process.html`、`food-design.html`、`community-space.html` | 事業ページ。まだ公開していないので、本番と確認用には出ない（`scripts/build_site.py` の `HIDDEN_PAGES`） |
| `styles.css` | 全ページの基本のスタイル |
| `design/` | 今のデザインの見た目と動き。`pb.css`・`pb.js` が TOP、`pb-sub.css`・`pb-sub.js` が下層ページ、`pb-core.js` が全ページ共通の動き |
| `site.js` | microCMS からの読み込み（事例カード、TOP の MEMBERS、フッター）とスマホのメニュー |
| `main.js` | TOP の壁（ステッカー）、事例のドロワー、ニュースレターの電光掲示板 |
| `cms-config.js` | microCMS の接続設定（読み取り専用のキー） |
| `assets/` | 画像 |
| `data/` | ニュースレターの記事一覧（`newsletter.json`）と、microCMS を読めない時の代わりのデータ |
| `scripts/` | ページの生成、本番用の一式の作成、検査 |
| `docs/` | 手順書 |

### 手で直さないところ

次の部分はスクリプトが毎回作り直すので、直接書き換えても消えます。

- `works/` と `members/` の中のすべてのページ
- 全ページのヘッダーと、`index.html` 以外のページのフッター。定義は `scripts/site_chrome.py` にある
- `index.html` の MEMBERS の一覧と、フッターの WORKs 欄

それ以外（`index.html` の本文や、事業ページの本文など）は、HTML を直接直します。

## ページを作り直す

microCMS の内容でページを作り直すコマンドです。毎朝 GitHub Actions も同じことをして、変わった分をコミットします。

```bash
python3 scripts/build_works.py   # 事例 → works/
python3 scripts/build_pages.py   # メンバー → members/、ヘッダー・フッターと TOP の MEMBERS
```

## 本番を更新する

1. ページを作り直してから、本番用の一式を `_site/` に作り、microCMS と突き合わせて検査します。検査は「問題なし」で終わることを確かめます。

   ```bash
   python3 scripts/build_works.py && python3 scripts/build_pages.py
   python3 scripts/build_site.py --apache
   python3 scripts/check_site.py _site
   ```

2. `_site/` の中身を zip にします（`.htaccess` も入ります）。

   ```bash
   (cd _site && zip -qr ../studioholiday-site.zip .)
   ```

3. エックスサーバーのサーバーパネルでファイルマネージャを開き、`public_html` に zip を上げて、その場で展開します（上書き）。展開したら zip は消します。
4. microCMS で事例やメンバーを削除した場合は、サーバーの `works/` と `members/` から、そのIDのフォルダも消します。上書きでは消えないので、残すと URL を直接打った時に見えてしまいます。

上げ直しが要るかどうかは、変えたものによって違います。

| 変えたもの | 上げ直し |
| --- | --- |
| microCMS の、既存の事例・メンバーの文章や画像 | TOP と一覧はすぐ変わる。詳細ページは上げ直すまで古いまま |
| microCMS の事例・メンバーの追加 | 要る。上げ直すまで、カードを押しても詳細ページが無い（404） |
| microCMS の事例・メンバーの削除・非公開 | 要る（手順4も） |
| Substack の記事 | 不要。ただし電光掲示板の一覧は、上げ直すまで前回のまま |
| デザインや文言 | 要る |

## 毎朝の自動処理（GitHub Actions）

| 時刻（JST） | ワークフロー | やること |
| --- | --- | --- |
| 6:00 | `newsletter-sync.yml` | Substack の記事一覧を `data/newsletter.json` に取り込んでコミット |
| 6:30 | `works-sync.yml` | microCMS から `works/`・`members/` などを作り直してコミット |
| 6:45 | `deploy-pages.yml` | 確認用サイトを作り直して公開（`main` への push でも動く） |

どれも本番（studioholiday.jp）は変えません。

## 手順書

- [docs/cms-setup.md](docs/cms-setup.md) … microCMS の API の項目と設定
- [docs/production-migration.md](docs/production-migration.md) … 2026-11-26 に旧サイト（WordPress）から切り替えた時の記録。旧サイトへ戻す方法もここにある
