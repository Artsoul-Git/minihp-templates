# -*- coding: utf-8 -*-
"""
各テンプレートのHero画像URLを抽出し、index.html のサムネイル画像URLを同期する。
fetch_pixabay_images.py の後始末で、index.html がうまく置換されなかった場合の補完用。
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

TPL_KEYS = [
    "01-warm", "02-mono", "03-fresh", "04-blossom", "05-industrial",
    "06-nature", "07-luxe", "08-pop", "09-tech", "10-wafu",
]

# 各テンプレから Hero 背景画像URLを抽出
hero_urls = {}
for key in TPL_KEYS:
    fpath = BASE / f"template-{key}.html"
    if not fpath.exists():
        continue
    content = fpath.read_text(encoding="utf-8")
    # hero-bg の background-image: url('...') を探す
    m = re.search(r"\.hero-bg\s*\{[^}]*background-image:\s*url\(['\"]?([^'\")\s]+)", content)
    if not m:
        # 別パターン (background-image: url() がhero-bg外の場合)
        m = re.search(r"background-image:\s*url\(['\"]?(https://cdn\.pixabay\.com/[^'\")\s]+)", content)
    if m:
        hero_urls[key] = m.group(1)
        print(f"[OK] {key} -> {m.group(1)[:80]}...")
    else:
        print(f"[NG] {key} Hero URL not found")

# index.html を更新
idx = BASE / "index.html"
if not idx.exists():
    print("[NG] index.html not found")
    exit(1)
content = idx.read_text(encoding="utf-8")

# 順序固定で順次置換
# loremflickr URL は10個並んでいる前提で、順番に置換
pattern = r"https://loremflickr\.com/\d+/\d+/[\w,\-]+\?lock=\d+"
matches = list(re.finditer(pattern, content))
print(f"\n[info] index.html 内の loremflickr URL: {len(matches)} 個")

# 後ろから置換（インデックスがずれないように）
for i, m in enumerate(reversed(matches)):
    key = TPL_KEYS[len(matches) - 1 - i]
    new_url = hero_urls.get(key)
    if new_url:
        content = content[:m.start()] + new_url + content[m.end():]

idx.write_text(content, encoding="utf-8")
print(f"\n[完了] index.html を更新しました")
