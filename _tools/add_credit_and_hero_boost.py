# -*- coding: utf-8 -*-
"""
Pixabay利用規約遵守＋Hero視認性向上のための一括処理:
1. 全HTMLに「画像: Pixabay」クレジット表記をフッターに追加
2. 全テンプレのHero画像opacity/輝度を抑え、テキストに読みやすいシャドウを付与
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# ============================================================
# Pixabay クレジット表記（Pixabay利用規約遵守）
# https://pixabay.com/api/docs/  - "When you use the API, please give credit"
# ============================================================
CREDIT_HTML = '\n  <p class="__pixabay-credit">画像提供: <a href="https://pixabay.com/" target="_blank" rel="noopener noreferrer">Pixabay</a></p>\n'

CREDIT_CSS = """
  /* ========== Pixabay クレジット表記 ========== */
  .__pixabay-credit {
    text-align: center;
    font-size: 11.5px;
    letter-spacing: 0.18em;
    color: rgba(0, 0, 0, 0.42);
    margin: 14px 0 4px;
    padding: 4px;
  }
  .__pixabay-credit a {
    color: inherit;
    text-decoration: underline;
    text-decoration-color: rgba(0, 0, 0, 0.25);
    text-underline-offset: 2px;
  }
  .__pixabay-credit a:hover { color: rgba(0, 0, 0, 0.7); }
"""

# 暗背景テンプレ用クレジット（白文字）
CREDIT_CSS_DARK = """
  /* ========== Pixabay クレジット表記（暗背景版） ========== */
  .__pixabay-credit {
    text-align: center;
    font-size: 11.5px;
    letter-spacing: 0.18em;
    color: rgba(255, 255, 255, 0.50);
    margin: 14px 0 4px;
    padding: 4px;
  }
  .__pixabay-credit a {
    color: inherit;
    text-decoration: underline;
    text-decoration-color: rgba(255, 255, 255, 0.35);
    text-underline-offset: 2px;
  }
  .__pixabay-credit a:hover { color: rgba(255, 255, 255, 0.85); }
"""


# ============================================================
# Hero 視認性ブースト（全テンプレ共通）
# 画像 opacity を下げ、テキスト下にラジアル明色グラデで持ち上げる
# ============================================================
HERO_BOOST_CSS = """
  /* ========== Hero 視認性ブースト ========== */
  .hero-bg, .hero-image {
    opacity: 0.22 !important;
    filter: saturate(0.85) blur(1px);
  }
  .hero {
    position: relative;
  }
  .hero::before {
    content: "";
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at center,
                rgba(255,255,255,0.55) 0%,
                rgba(255,255,255,0.15) 50%,
                rgba(255,255,255,0) 80%);
    z-index: 1;
    pointer-events: none;
  }
  .hero-inner, .hero > *:not(.hero-bg):not(.hero-image)::after {
    position: relative;
    z-index: 2;
  }
  .hero-inner .name, .hero-inner h1,
  .hero-inner .title, .hero-inner h2,
  .hero-inner .eyebrow, .hero-inner .message,
  .hero-inner p, .hero-inner .lead {
    text-shadow: 0 1px 2px rgba(0, 0, 0, 0.08),
                 0 0 18px rgba(255, 255, 255, 0.7);
  }
"""

# 暗背景テンプレ（LUXE）用Hero視認性
HERO_BOOST_CSS_DARK = """
  /* ========== Hero 視認性ブースト（暗背景版） ========== */
  .hero-bg, .hero-image {
    opacity: 0.45 !important;
    filter: brightness(0.6) saturate(0.9) blur(1px);
  }
  .hero {
    position: relative;
  }
  .hero::before {
    content: "";
    position: absolute; inset: 0;
    background: radial-gradient(ellipse at center,
                rgba(0,0,0,0.55) 0%,
                rgba(0,0,0,0.30) 50%,
                rgba(0,0,0,0.10) 100%);
    z-index: 1;
    pointer-events: none;
  }
  .hero-inner {
    position: relative;
    z-index: 2;
  }
  .hero-inner .name, .hero-inner h1,
  .hero-inner .title, .hero-inner h2,
  .hero-inner .eyebrow, .hero-inner .message,
  .hero-inner p, .hero-inner .lead {
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.5),
                 0 0 24px rgba(0, 0, 0, 0.3);
  }
"""


# ============================================================
# テンプレ判定（暗背景か明背景か）
# ============================================================
DARK_TEMPLATES = {"template-07-luxe.html"}


# ============================================================
# クレジット表記をフッターに追加
# ============================================================
def add_credit(content: str, dark: bool = False) -> str:
    if 'class="__pixabay-credit"' in content:
        return content  # 既に挿入済み

    # </footer> 直前に追加
    if "</footer>" in content:
        content = content.replace("</footer>", CREDIT_HTML + "</footer>", 1)
    else:
        # footerがなければ </body> 直前に追加
        footer_html = f'<footer style="text-align:center;padding:24px;">{CREDIT_HTML}</footer>\n'
        content = content.replace("</body>", footer_html + "</body>", 1)

    # CSS追加
    css = CREDIT_CSS_DARK if dark else CREDIT_CSS
    if "__pixabay-credit" not in content.split("</style>")[0]:
        content = content.replace("</style>", css + "\n</style>", 1)
    return content


# ============================================================
# Hero 視認性ブーストCSSを追加
# ============================================================
def add_hero_boost(content: str, dark: bool = False) -> str:
    if "/* ========== Hero 視認性ブースト" in content:
        return content  # 既に挿入済み
    css = HERO_BOOST_CSS_DARK if dark else HERO_BOOST_CSS
    content = content.replace("</style>", css + "\n</style>", 1)
    return content


# ============================================================
# 実行
# ============================================================
target_files = sorted(BASE.glob("template-*.html")) + [BASE / "index.html", BASE / "color-guide.html"]

for fpath in target_files:
    if not fpath.exists():
        continue
    is_template = fpath.name.startswith("template-")
    is_dark = fpath.name in DARK_TEMPLATES

    content = fpath.read_text(encoding="utf-8")
    new_content = content

    new_content = add_credit(new_content, dark=is_dark)
    if is_template:
        new_content = add_hero_boost(new_content, dark=is_dark)

    if new_content != content:
        fpath.write_text(new_content, encoding="utf-8")
        print(f"[OK] {fpath.name} {'(暗背景版)' if is_dark else ''}")
    else:
        print(f"[SKIP] {fpath.name} (既に処理済み)")

print("Done.")
