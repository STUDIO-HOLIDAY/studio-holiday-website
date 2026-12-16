# GitHub Pages 切り替え 手順書（studioholiday.jp を GitHub から配信する）

更新日: 2026-12-16（方針決定を受けて作成）

## 方針

- `studioholiday.jp` の Web だけを GitHub Pages から配信する。正式なURLは `https://studioholiday.jp/` のまま。
- **メールはエックスサーバーに残す。** DNS で変えるのは Web の行（ルートの A/AAAA と `www`）だけ。MX・メール用の名前・TXT（SPF など）・サブドメイン（`lab`、`minnadegohan`、`substack`）の行は変えない。
- 公開の仕組みは `.github/workflows/deploy-pages.yml`。毎朝 6:45 と `main` の更新時に、microCMS と Substack の最新でページを作り直して公開する。zip の上げ直しは要らなくなる。
- エックスサーバーの `public_html` の新サイト一式は、切り戻し用に残す（消さない）。

## 0. 前提

| 項目 | 内容 |
| --- | --- |
| リポジトリの公開範囲 | 無料プランでは、Pages で配信するリポジトリは公開（Public）にする必要がある。非公開のままなら有料プラン |
| 持ち主 | 会社の GitHub へ移管してから切り替える場合は、移管後のリポジトリで以下を行う |
| `.htaccess` | エックスサーバー用。GitHub Pages では使われない。`http`→`https` と `www` の転送は GitHub が行う |

## 1. メールを守る準備（DNS を変える前に必ず）

1. DNS をどこで管理しているか確かめる（エックスサーバーのサーバーパネル「DNSレコード設定」か、別のドメイン会社か）。
2. 今の DNS レコードを全部書き出して控える（切り戻しに使う）。
3. MX の行き先を見る。行き先が `studioholiday.jp` そのものなら、エックスサーバーのホスト名（サーバーパネルのサーバー情報）か、メール専用の名前へ向け直す。**Web の切り替えより先に済ませ、送受信を確かめる。**
4. メールソフトの受信・送信サーバーに `studioholiday.jp` を入れている人は、エックスサーバーのホスト名へ変えてもらう（39アカウント）。
5. 変えられるなら、Web の行の TTL を前日までに短くしておく。

## 2. リハーサル

1. Settings → Pages の Source が「GitHub Actions」か確かめる。
2. Deploy site to GitHub Pages を手動実行し、github.io のリハーサル版で全ページを確かめる。
   `python3 scripts/check_live.py --base <リハーサル版のURL> --no-redirects --no-dns`
3. GitHub の設定（会社の Organization なら Organization の設定）で、`studioholiday.jp` を Pages の確認済みドメインに登録する（DNS に確認用の TXT を1行足す）。

## 3. 切り替え当日

1. Variables に `SITE_BASE_URL=https://studioholiday.jp` と `SITE_NOINDEX=off` を入れる。
   Google アナリティクスを入れるなら、GA4 のプロパティで作った測定ID（`G-` で始まる）を `SITE_GA_ID` に入れる。全ページに計測タグが付く（検索除けの時は付かない）。
2. Settings → Pages → Custom domain に `studioholiday.jp` を入れる。
3. Deploy site to GitHub Pages を手動実行する。
4. DNS の Web の行だけを変える。
   - ルート（`studioholiday.jp`）の A: `185.199.108.153`、`185.199.109.153`、`185.199.110.153`、`185.199.111.153`
   - IPv6 も使うなら AAAA: `2606:50c0:8000::153`、`2606:50c0:8001::153`、`2606:50c0:8002::153`、`2606:50c0:8003::153`
   - `www`: CNAME で `<アカウント名>.github.io`
5. 証明書が出たら（Pages の画面に表示される）、Enforce HTTPS を ON にする。
6. `python3 scripts/check_live.py` で配信中のサイトを検査する。
7. メールの送受信を、社内外で数人に確かめてもらう。
8. Search Console でサイトマップを送り直す。

## 4. 切り戻し

1. 控えておいた値に、DNS の Web の行（ルートの A/AAAA と `www`）だけを戻す。エックスサーバーの `public_html` には新サイト一式が残っているので、反映されれば元に戻る（TTL の分だけ時間がかかる）。
2. Settings → Pages → Custom domain を外す。
3. メールの向け直し（1章）は戻さなくてよい。

## 5. 切り替え後

- microCMS で事例・メンバーを足したり直したりしたら、翌朝 6:45 に反映される。すぐ出したいときは Deploy site to GitHub Pages を手動実行する。
- エックスサーバーの Web 用の無料SSLは、Web が向いていないため更新されなくなる。メールソフトの暗号化でドメイン名の証明書を使っている人がいれば、ホスト名の側に寄せる（1章の4と一緒に行う）。
- 安定するまで（目安1か月）、エックスサーバーの `public_html` の一式は消さない。
