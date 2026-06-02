# -*- coding: utf-8 -*-
"""
ミニホームページ・テンプレート集の画像URLを
業種テーマにマッチするLoremFlickrに一括置換するスクリプト。

picsum.photos/seed/xxx-yyy/W/H
   ↓
loremflickr.com/W/H/{業種タグ}?lock={N}

実行方法: py replace_images.py
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# ============================================================
# 業種別タグマッピング（LoremFlickrでFlickr CC画像から検索）
# ============================================================
TAG_MAP = {
    "01-warm":       "shop,vintage,electronics,workshop,store",
    "02-mono":       "office,architecture,suit,minimal,law",
    "03-fresh":      "dental,clinic,medical,hospital,wellness",
    "04-blossom":    "hairsalon,beauty,salon,flower,cosmetics",
    "05-industrial": "construction,carpenter,wood,building,tools",
    "06-nature":     "farm,vegetables,organic,agriculture,garden",
    "07-luxe":       "bar,whisky,cocktail,luxury,interior",
    "08-pop":        "children,colorful,kids,school,playful",
    "09-tech":       "office,tech,laptop,modern,workspace",
    "10-wafu":       "japanese,ryokan,traditional,onsen,zen",
}

# ============================================================
# 各テンプレファイル内のpicsum URL → loremflickr URL
# ============================================================
PATTERN = re.compile(r"https://picsum\.photos/seed/[\w\-]+/(\d+)/(\d+)")

for key, tags in TAG_MAP.items():
    fpath = BASE / f"template-{key}.html"
    if not fpath.exists():
        print(f"[SKIP] {fpath.name} not found")
        continue
    content = fpath.read_text(encoding="utf-8")
    counter = [0]

    def replace(m):
        counter[0] += 1
        w, h = m.group(1), m.group(2)
        return f"https://loremflickr.com/{w}/{h}/{tags}?lock={counter[0]}"

    new_content = PATTERN.sub(replace, content)
    fpath.write_text(new_content, encoding="utf-8")
    print(f"[OK] {fpath.name}: {counter[0]} URLs replaced")

# ============================================================
# index.html のサムネ画像URLも各テンプレに対応した業種タグへ
# ============================================================
INDEX_SEEDS = {
    "yamada-warm-hero":       "01-warm",
    "tanaka-mono-hero":       "02-mono",
    "midori-fresh-hero":      "03-fresh",
    "blossom-hair-hero":      "04-blossom",
    "suzuki-industrial-hero": "05-industrial",
    "minori-nature-hero":     "06-nature",
    "noir-luxe-hero":         "07-luxe",
    "iroha-pop-hero":         "08-pop",
    "hellotech-tech-hero":    "09-tech",
    "gekkou-wafu-hero":       "10-wafu",
}

idx = BASE / "index.html"
if idx.exists():
    content = idx.read_text(encoding="utf-8")
    n = 0
    for seed, key in INDEX_SEEDS.items():
        tags = TAG_MAP[key]
        for w, h in [(800, 600), (1600, 900)]:
            old = f"https://picsum.photos/seed/{seed}/{w}/{h}"
            new = f"https://loremflickr.com/{w}/{h}/{tags}?lock=1"
            if old in content:
                content = content.replace(old, new)
                n += 1
    idx.write_text(content, encoding="utf-8")
    print(f"[OK] index.html: {n} URLs replaced")

print("Done.")
