# -*- coding: utf-8 -*-
"""
ミニホームページ・テンプレート集の一括リファイン：
1. 画像URL ─ シーン別の細分化キーワードに変更（テーマ精度向上）
2. フォントサイズ ─ 1.3倍に拡大
3. 「閉じる」ボタン ─ 新タブで開いたときの戻り口を追加
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# ============================================================
# 業種別・シーン別の画像タグ
# lock=1: Hero背景  lock=2: About  lock=3〜8: Gallery 1〜6
# ============================================================
SCENE_TAGS = {
    "01-warm": {
        "hero":  "vintage,electronics,workshop",
        "about": "oldshop,interior,radio",
        "g1":    "workshop,tools,craftsman",
        "g2":    "vintage,radio,retro",
        "g3":    "electronics,repair,handcraft",
        "g4":    "store,shop,storefront",
        "g5":    "japan,oldtown,street",
        "g6":    "craftsman,handmade,workshop",
    },
    "02-mono": {
        "hero":  "office,architecture,modern",
        "about": "lawyer,desk,documents",
        "g1":    "office,minimal,interior",
        "g2":    "legal,books,library",
        "g3":    "architecture,building,modern",
        "g4":    "meeting,office,corporate",
        "g5":    "suit,businessman,professional",
        "g6":    "monochrome,architecture,minimal",
    },
    "03-fresh": {
        "hero":  "dental,clinic,white",
        "about": "dentist,smile,care",
        "g1":    "dental,equipment,clinic",
        "g2":    "clinic,interior,modern",
        "g3":    "dentist,doctor,medical",
        "g4":    "medical,hospital,clean",
        "g5":    "teeth,smile,healthy",
        "g6":    "dental,office,reception",
    },
    "04-blossom": {
        "hero":  "hairsalon,beauty,interior",
        "about": "salon,chair,mirror",
        "g1":    "hair,style,beauty",
        "g2":    "salon,interior,elegant",
        "g3":    "haircut,scissors,stylist",
        "g4":    "cosmetics,beauty,makeup",
        "g5":    "flower,bouquet,decor",
        "g6":    "stylist,salon,care",
    },
    "05-industrial": {
        "hero":  "construction,building,architecture",
        "about": "carpenter,wood,craftsman",
        "g1":    "construction,site,building",
        "g2":    "wood,workshop,carpentry",
        "g3":    "house,frame,structure",
        "g4":    "carpenter,handcraft,tools",
        "g5":    "japanese,house,traditional",
        "g6":    "renovation,interior,construction",
    },
    "06-nature": {
        "hero":  "farm,field,countryside",
        "about": "vegetables,organic,fresh",
        "g1":    "vegetables,harvest,basket",
        "g2":    "garden,farm,green",
        "g3":    "organic,leaves,plant",
        "g4":    "soil,seedling,nature",
        "g5":    "tomato,fresh,vegetables",
        "g6":    "agriculture,countryside,farm",
    },
    "07-luxe": {
        "hero":  "bar,whisky,dark",
        "about": "whisky,glass,elegant",
        "g1":    "whisky,bottles,shelf",
        "g2":    "cocktail,glass,bar",
        "g3":    "bar,counter,luxury",
        "g4":    "cigar,whisky,gentleman",
        "g5":    "luxury,interior,nightlife",
        "g6":    "drink,glass,elegant",
    },
    "08-pop": {
        "hero":  "children,playing,colorful",
        "about": "kids,learning,smile",
        "g1":    "children,playing,fun",
        "g2":    "classroom,school,kids",
        "g3":    "art,craft,creative",
        "g4":    "english,books,reading",
        "g5":    "colorful,toys,kindergarten",
        "g6":    "school,kindergarten,kids",
    },
    "09-tech": {
        "hero":  "office,laptop,modern",
        "about": "team,startup,office",
        "g1":    "laptop,code,developer",
        "g2":    "office,modern,workspace",
        "g3":    "tech,monitor,screens",
        "g4":    "meeting,startup,team",
        "g5":    "abstract,technology,blue",
        "g6":    "coworking,office,space",
    },
    "10-wafu": {
        "hero":  "japanese,ryokan,traditional",
        "about": "japanese,interior,tatami",
        "g1":    "washoku,japanese,food",
        "g2":    "onsen,hotspring,japan",
        "g3":    "japanese,garden,zen",
        "g4":    "tatami,room,traditional",
        "g5":    "kimono,japanese,culture",
        "g6":    "japanesesweets,tea,wagashi",
    },
}

SCENE_ORDER = ["hero", "about", "g1", "g2", "g3", "g4", "g5", "g6"]


# ============================================================
# 画像URLの置換（シーン別タグ）
# ============================================================
def replace_image_urls(content: str, key: str) -> str:
    scenes = SCENE_TAGS.get(key, {})
    if not scenes:
        return content

    def repl(m):
        w, h, lock = m.group(1), m.group(2), int(m.group(3))
        idx = lock - 1
        if idx < 0 or idx >= len(SCENE_ORDER):
            return m.group(0)
        scene_key = SCENE_ORDER[idx]
        new_tags = scenes.get(scene_key, "")
        return f"loremflickr.com/{w}/{h}/{new_tags}?lock={lock}"

    pattern = r"loremflickr\.com/(\d+)/(\d+)/[\w,\-]+\?lock=(\d+)"
    return re.sub(pattern, repl, content)


# ============================================================
# フォントサイズ拡大（clamp と font-size:Npx を scale倍）
# ============================================================
def boost_fontsize(content: str, scale: float = 1.3) -> str:
    def b_clamp(m):
        a = float(m.group(1)) * scale
        b = float(m.group(2)) * scale
        c = float(m.group(3)) * scale
        return f"clamp({a:.0f}px, {b:.1f}vw, {c:.0f}px)"

    content = re.sub(
        r"clamp\((\d+(?:\.\d+)?)px,\s*(\d+(?:\.\d+)?)vw,\s*(\d+(?:\.\d+)?)px\)",
        b_clamp,
        content,
    )

    def b_px(m):
        v = float(m.group(1)) * scale
        return f"font-size: {v:.0f}px"

    content = re.sub(
        r"font-size:\s*(\d+(?:\.\d+)?)px",
        b_px,
        content,
    )
    return content


# ============================================================
# 「閉じる」ボタン挿入
# ============================================================
CLOSE_BTN_HTML = """
  <!-- 閉じるボタン（新タブで開かれたときの戻り口） -->
  <button class="__close-btn" onclick="(function(){window.close();setTimeout(function(){if(!window.closed){if(history.length>1){history.back()}else{location.href='index.html'}}},120)})()" aria-label="閉じる">
    <span class="__close-x" aria-hidden="true">✕</span><span class="__close-tx">閉じる</span>
  </button>
"""

CLOSE_BTN_CSS = """
  /* ========== 閉じるボタン（新タブ用） ========== */
  .__close-btn {
    position: fixed; top: 18px; right: 18px; z-index: 9999;
    background: rgba(255, 255, 255, 0.92);
    color: #222;
    border: 1px solid rgba(0, 0, 0, 0.12);
    border-radius: 999px;
    padding: 11px 22px 11px 20px;
    font-family: inherit;
    font-size: 14.5px;
    font-weight: 600;
    letter-spacing: 0.08em;
    cursor: pointer;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.16);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    transition: transform 0.2s, box-shadow 0.2s, background 0.2s;
    display: inline-flex; align-items: center; gap: 8px;
  }
  .__close-btn:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.22);
    background: #fff;
  }
  .__close-btn .__close-x {
    display: inline-block;
    width: 22px; height: 22px; line-height: 22px;
    border-radius: 50%;
    background: rgba(0, 0, 0, 0.08);
    text-align: center;
    font-weight: 700;
    font-size: 13px;
  }
  @media (max-width: 600px) {
    .__close-btn { top: 12px; right: 12px; padding: 9px 16px 9px 14px; font-size: 13px; }
    .__close-btn .__close-x { width: 20px; height: 20px; line-height: 20px; font-size: 12px; }
  }
"""


def add_close_button(content: str) -> str:
    if 'class="__close-btn"' in content:
        return content
    content = content.replace("<body>", f"<body>\n{CLOSE_BTN_HTML}", 1)
    content = content.replace("</style>", f"{CLOSE_BTN_CSS}\n</style>", 1)
    return content


# ============================================================
# 実行
# ============================================================
for key in SCENE_TAGS.keys():
    fpath = BASE / f"template-{key}.html"
    if not fpath.exists():
        print(f"[SKIP] {fpath.name}")
        continue

    content = fpath.read_text(encoding="utf-8")

    content = replace_image_urls(content, key)
    content = boost_fontsize(content, scale=1.3)
    content = add_close_button(content)

    fpath.write_text(content, encoding="utf-8")
    print(f"[OK] {fpath.name}")

print("Done.")
