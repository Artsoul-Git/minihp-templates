# -*- coding: utf-8 -*-
"""
Pixabay API で業種別画像を取得し、10テンプレ + index.html に反映するスクリプト。

【重要】
- 取得URLは webformatURL (cdn.pixabay.com / 640px / 永続URL)
- largeImageURL は署名付き一時URL（24時間で期限切れ）なので使わない
- 60秒に100件までのレート制限を考慮（時間あたり sleep 配置）

事前準備:
  1. _tools/.env.example を _tools/.env にリネーム
  2. .env の PIXABAY_API_KEY= の右側にAPIキーを記入
  3. py _tools/fetch_pixabay_images.py で実行

API消費: 1回実行で約90回（10業種×8シーン + 10サムネ）
無料月5000回まで → 月55回まで再取得可能
"""
import os
import re
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ENV_FILE = Path(__file__).resolve().parent / ".env"

# ============================================================
# .env 読み込み
# ============================================================
def load_env():
    if not ENV_FILE.exists():
        print(f"[エラー] .env が見つかりません: {ENV_FILE}")
        return {}
    env = {}
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip().strip('"').strip("'")
    return env

env = load_env()
API_KEY = env.get("PIXABAY_API_KEY", "")
if not API_KEY or API_KEY == "YOUR_KEY_HERE":
    print("[エラー] PIXABAY_API_KEY が .env に設定されていません")
    exit(1)
print(f"[OK] APIキー読込完了（先頭4文字: {API_KEY[:4]}***）")


# ============================================================
# 業種別 × シーン別 検索クエリ（テンプレ本体用）
# ============================================================
PIXABAY_QUERIES = {
    "01-warm": {
        "hero":  "vintage shop interior",
        "about": "old workshop",
        "g1":    "vintage tools",
        "g2":    "antique radio",
        "g3":    "electronics repair",
        "g4":    "vintage storefront",
        "g5":    "vintage interior",
        "g6":    "craftsman hands",
    },
    "02-mono": {
        "hero":  "modern office building",
        "about": "lawyer desk documents",
        "g1":    "minimalist office",
        "g2":    "legal books library",
        "g3":    "modern architecture",
        "g4":    "corporate meeting",
        "g5":    "businessman suit",
        "g6":    "monochrome architecture",
    },
    "03-fresh": {
        "hero":  "dental clinic white",
        "about": "dentist patient care",
        "g1":    "dental equipment",
        "g2":    "modern clinic interior",
        "g3":    "doctor smile",
        "g4":    "medical hospital clean",
        "g5":    "healthy teeth smile",
        "g6":    "clinic reception",
    },
    "04-blossom": {
        "hero":  "hair salon interior",
        "about": "salon chair mirror",
        "g1":    "hairstyle elegant",
        "g2":    "salon interior modern",
        "g3":    "haircut scissors stylist",
        "g4":    "cosmetics flatlay",
        "g5":    "flowers bouquet decor",
        "g6":    "hairdresser woman",
    },
    "05-industrial": {
        "hero":  "construction site building",
        "about": "carpenter woodwork",
        "g1":    "construction crane",
        "g2":    "wood workshop",
        "g3":    "house frame structure",
        "g4":    "carpenter tools",
        "g5":    "japanese house traditional",
        "g6":    "renovation interior",
    },
    "06-nature": {
        "hero":  "farm field countryside",
        "about": "fresh organic vegetables",
        "g1":    "vegetable basket harvest",
        "g2":    "garden farm green",
        "g3":    "fresh leaves plant",
        "g4":    "seedling soil hands",
        "g5":    "tomato fresh red",
        "g6":    "countryside agriculture",
    },
    "07-luxe": {
        "hero":  "whisky bar dark",
        "about": "whisky glass elegant",
        "g1":    "whisky bottles shelf",
        "g2":    "cocktail bar glass",
        "g3":    "luxury bar counter",
        "g4":    "cigar whisky gentleman",
        "g5":    "luxury interior dark",
        "g6":    "elegant drink",
    },
    "08-pop": {
        "hero":  "children playing colorful",
        "about": "kids learning smile",
        "g1":    "children fun outdoor",
        "g2":    "classroom kids school",
        "g3":    "kids art craft",
        "g4":    "children reading book",
        "g5":    "colorful toys",
        "g6":    "kindergarten kids",
    },
    "09-tech": {
        "hero":  "modern office laptop",
        "about": "startup team meeting",
        "g1":    "developer code screen",
        "g2":    "modern workspace",
        "g3":    "computer technology screen",
        "g4":    "startup meeting",
        "g5":    "abstract technology blue",
        "g6":    "coworking space",
    },
    "10-wafu": {
        "hero":  "japanese ryokan traditional",
        "about": "japanese tatami interior",
        "g1":    "japanese washoku food",
        "g2":    "onsen hot spring japan",
        "g3":    "japanese garden zen",
        "g4":    "tatami room traditional",
        "g5":    "kimono japan culture",
        "g6":    "japanese tea sweets",
    },
}

# ============================================================
# index.html のサムネ専用クエリ（デザインコンセプト寄り）
# テンプレの世界観・配色を伝える「カード化したくなる画像」優先
# ============================================================
INDEX_THUMB_QUERIES = {
    "01-warm":       "warm beige cozy interior brown",
    "02-mono":       "minimal monochrome architecture white",
    "03-fresh":      "fresh pastel blue clean minimal",
    "04-blossom":    "pink rose elegant pastel flower",
    "05-industrial": "yellow black industrial workshop",
    "06-nature":     "green nature leaves organic",
    "07-luxe":       "gold black luxury dark elegant",
    "08-pop":        "colorful pink yellow cyan pop",
    "09-tech":       "cyan blue digital technology abstract",
    "10-wafu":       "japanese red lantern zen traditional",
}

SCENE_ORDER = ["hero", "about", "g1", "g2", "g3", "g4", "g5", "g6"]

# テンプレキーの順序（index.htmlカード順）
TPL_KEYS = list(PIXABAY_QUERIES.keys())


# ============================================================
# Pixabay API 呼び出し
# ============================================================
cache = {}

def fetch_pixabay(query: str):
    if query in cache:
        return cache[query]

    params = urllib.parse.urlencode({
        "key": API_KEY,
        "q": query,
        "image_type": "photo",
        "orientation": "horizontal",
        "per_page": 20,
        "safesearch": "true",
        "order": "popular",
        "min_width": 800,
    })
    url = f"https://pixabay.com/api/?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Kai/PixabayFetcher)"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        hits = data.get("hits", [])
        # webformatURL = cdn.pixabay.com の永続URL（640px幅）
        urls = [h.get("webformatURL") for h in hits if h.get("webformatURL")]
        cache[query] = urls
        return urls
    except Exception as e:
        print(f"  [API失敗] '{query}': {e}")
        cache[query] = []
        return []


# ============================================================
# 既存テンプレ内の画像URLを全パターンに対応する正規表現で検出
# 対応形式:
#   https://loremflickr.com/W/H/tags?lock=N
#   https://pixabay.com/get/...   (旧版・期限切れURL)
#   https://cdn.pixabay.com/photo/.../...
# ============================================================
IMG_URL_PATTERN = re.compile(
    r"https://(?:loremflickr\.com/\d+/\d+/[\w,\-]+\?lock=\d+"
    r"|pixabay\.com/get/[^\"'\s)]+"
    r"|cdn\.pixabay\.com/photo/[^\"'\s)]+)"
)


# ============================================================
# 各テンプレに画像URLを反映
# ============================================================
hero_url_per_template = {}

for key, queries in PIXABAY_QUERIES.items():
    fpath = BASE / f"template-{key}.html"
    if not fpath.exists():
        print(f"[SKIP] {fpath.name}")
        continue

    print(f"\n[処理中] {fpath.name}")
    scene_urls = {}
    used_urls = set()
    for scene_key in SCENE_ORDER:
        q = queries.get(scene_key, "")
        if not q:
            scene_urls[scene_key] = None
            continue
        urls = fetch_pixabay(q)
        chosen = None
        for u in urls:
            if u not in used_urls:
                chosen = u
                used_urls.add(u)
                break
        if not chosen and urls:
            chosen = urls[0]
        scene_urls[scene_key] = chosen
        print(f"  {scene_key:6s} '{q}' -> {'OK' if chosen else 'NG'}")
        time.sleep(0.6)  # 100 req/60秒 制限に十分余裕

    if scene_urls.get("hero"):
        hero_url_per_template[key] = scene_urls["hero"]

    # ファイル内の画像URLを順番に置換
    content = fpath.read_text(encoding="utf-8")
    matches = list(IMG_URL_PATTERN.finditer(content))
    # 後ろから置換（インデックスずれ防止）
    for idx_m, m in enumerate(reversed(matches)):
        ordinal = len(matches) - 1 - idx_m  # 元の順番
        if ordinal >= len(SCENE_ORDER):
            continue
        scene_key = SCENE_ORDER[ordinal]
        new_url = scene_urls.get(scene_key)
        if new_url:
            content = content[:m.start()] + new_url + content[m.end():]
    fpath.write_text(content, encoding="utf-8")


# ============================================================
# index.html のサムネを「デザインコンセプト寄り」の専用クエリで取得
# ============================================================
print(f"\n[処理中] index.html (サムネ専用クエリ)")
thumb_urls = {}
for key, query in INDEX_THUMB_QUERIES.items():
    urls = fetch_pixabay(query)
    thumb_urls[key] = urls[0] if urls else None
    print(f"  {key:14s} '{query}' -> {'OK' if thumb_urls[key] else 'NG'}")
    time.sleep(0.6)

# index.html を更新（カード順 = TPL_KEYS の順）
idx = BASE / "index.html"
if idx.exists():
    content = idx.read_text(encoding="utf-8")
    matches = list(IMG_URL_PATTERN.finditer(content))
    print(f"  index.html 内画像URL: {len(matches)} 個")
    # カード順に対応するURLで置換（後ろから処理）
    for idx_m, m in enumerate(reversed(matches)):
        ordinal = len(matches) - 1 - idx_m
        if ordinal < len(TPL_KEYS):
            new_url = thumb_urls.get(TPL_KEYS[ordinal])
            if new_url:
                content = content[:m.start()] + new_url + content[m.end():]
    idx.write_text(content, encoding="utf-8")
    print(f"  index.html 更新完了")

print(f"\n=== 完了 ===")
print(f"API呼出: {len(cache)} 回")
print(f"テンプレ更新: {len(hero_url_per_template)}/10")
print(f"サムネ更新: {sum(1 for u in thumb_urls.values() if u)}/10")
