#!/usr/bin/env python3
"""配信中のサイトを外から検査する（GitHub Pages へ切り替えた後の確認用）。

    python3 scripts/check_live.py                    # https://studioholiday.jp を検査
    python3 scripts/check_live.py --base https://studio-holiday.github.io/studio-holiday-website --no-redirects
                                                     # 独自ドメイン前のリハーサル版を検査

検査すること
  - TOP が 200 で開き、検索除け（noindex）が無く、canonical が公開先のURLになっている
  - sitemap.xml に載っている全ページが 200 で開く
  - 存在しないURLが 404 を返し、404 ページが出る
  - http:// と www 付きが https://（www なし）へ転送される（--no-redirects で省略）
  - ルートの名前が GitHub Pages のアドレスを指している（--no-dns で省略）

メールの送受信は検査しない（人が確かめる）。
問題があれば一覧を出して終了コード1で終わる。依存: python3 標準ライブラリのみ。
"""
import argparse
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request

# GitHub Pages の案内にあるルートドメイン用のアドレス
PAGES_IPV4 = {'185.199.108.153', '185.199.109.153', '185.199.110.153', '185.199.111.153'}
UA = 'Mozilla/5.0 (site check)'


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch(url, follow=True):
    """(status, final_url, headers, body) を返す。"""
    opener = urllib.request.build_opener() if follow else urllib.request.build_opener(NoRedirect)
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    try:
        with opener.open(req, timeout=30) as r:
            return r.status, r.geturl(), r.headers, r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        return e.code, url, e.headers, e.read().decode('utf-8', 'replace')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--base', default='https://studioholiday.jp')
    ap.add_argument('--no-redirects', action='store_true')
    ap.add_argument('--no-dns', action='store_true')
    args = ap.parse_args()
    base = args.base.rstrip('/')
    host = urllib.parse.urlparse(base).hostname
    problems = []

    status, _, _, top = fetch(base + '/')
    if status != 200:
        problems.append(f'TOP が {status}')
    if re.search(r'<meta name="robots" content="noindex"', top):
        problems.append('TOP に検索除け（noindex）が残っている')
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', top)
    if not canon or canon.group(1).rstrip('/') != base:
        problems.append(f'TOP の canonical が公開先と違う: {canon.group(1) if canon else "無し"}')

    status, _, _, sitemap = fetch(base + '/sitemap.xml')
    urls = re.findall(r'<loc>([^<]+)</loc>', sitemap) if status == 200 else []
    if not urls:
        problems.append(f'sitemap.xml が読めない（{status}）')
    for u in urls:
        if not u.startswith(base):
            problems.append(f'sitemap に公開先以外のURL: {u}')
            continue
        s, _, _, body = fetch(u)
        if s != 200:
            problems.append(f'{u} が {s}')
        elif 'content="noindex"' in body:
            problems.append(f'{u} に検索除けが残っている')

    s, _, _, body = fetch(base + '/this-page-does-not-exist-check-live')
    if s != 404:
        problems.append(f'存在しないURLが {s}（404 になるはず）')

    if not args.no_redirects:
        for src in (f'http://{host}/', f'https://www.{host}/', f'http://www.{host}/'):
            try:
                s, final, _, _ = fetch(src)
            except Exception as e:  # noqa: BLE001
                problems.append(f'{src} を開けない: {e}')
                continue
            if final.rstrip('/') != base:
                problems.append(f'{src} の転送先が {final}（{base}/ になるはず）')

    if not args.no_dns:
        try:
            addrs = {ai[4][0] for ai in socket.getaddrinfo(host, 443, socket.AF_INET)}
        except OSError as e:
            addrs = set()
            problems.append(f'{host} の名前を引けない: {e}')
        if addrs and not addrs <= PAGES_IPV4:
            problems.append(f'{host} が GitHub Pages 以外を指している: {sorted(addrs)}')

    print(f'{base}: {len(urls)} ページを検査')
    if problems:
        print('問題:')
        for p in problems:
            print(' -', p)
        sys.exit(1)
    print('問題なし（メールの送受信は別に確かめること）')


if __name__ == '__main__':
    main()
