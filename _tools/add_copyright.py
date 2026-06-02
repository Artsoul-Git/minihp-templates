# -*- coding: utf-8 -*-
"""
全HTMLのフッター（Pixabayクレジット直後）に
著作権表記とCC BY 4.0ライセンス表記を追加する。
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

COPYRIGHT_HTML = '<p class="__copyright">© 2026 有限会社アートソウル ／ <a href="https://creativecommons.org/licenses/by/4.0/deed.ja" target="_blank" rel="noopener noreferrer">CC BY 4.0</a></p>'

COPYRIGHT_CSS = """
  /* ========== 著作権表記 ========== */
  .__copyright {
    text-align: center;
    font-size: 11px;
    letter-spacing: 0.12em;
    color: rgba(0, 0, 0, 0.36);
    margin: 4px 0 16px;
    padding: 4px;
  }
  .__copyright a {
    color: inherit;
    text-decoration: underline;
    text-decoration-color: rgba(0, 0, 0, 0.22);
  }
  .__copyright a:hover { color: rgba(0, 0, 0, 0.6); }
"""

COPYRIGHT_CSS_DARK = """
  /* ========== 著作権表記（暗背景版） ========== */
  .__copyright {
    text-align: center;
    font-size: 11px;
    letter-spacing: 0.12em;
    color: rgba(255, 255, 255, 0.42);
    margin: 4px 0 16px;
    padding: 4px;
  }
  .__copyright a {
    color: inherit;
    text-decoration: underline;
    text-decoration-color: rgba(255, 255, 255, 0.28);
  }
"""

DARK_TEMPLATES = {"template-07-luxe.html"}


def add_copyright(content: str, dark: bool = False) -> str:
    if 'class="__copyright"' in content:
        return content
    # Pixabayクレジット直後に挿入
    if '__pixabay-credit' in content:
        # </p> のあとに著作権を入れる
        import re
        content = re.sub(
            r'(<p class="__pixabay-credit">.*?</p>)',
            r'\1\n  ' + COPYRIGHT_HTML,
            content,
            count=1,
            flags=re.DOTALL,
        )
    elif '</footer>' in content:
        content = content.replace('</footer>', f'  {COPYRIGHT_HTML}\n</footer>', 1)
    else:
        content = content.replace('</body>', f'<footer style="text-align:center;padding:16px;">{COPYRIGHT_HTML}</footer>\n</body>', 1)
    # CSS追加
    css = COPYRIGHT_CSS_DARK if dark else COPYRIGHT_CSS
    if '__copyright' not in content.split('</style>')[0]:
        content = content.replace('</style>', css + '\n</style>', 1)
    return content


target_files = sorted(BASE.glob("template-*.html")) + [BASE / "index.html", BASE / "color-guide.html"]
for fpath in target_files:
    if not fpath.exists():
        continue
    is_dark = fpath.name in DARK_TEMPLATES
    content = fpath.read_text(encoding="utf-8")
    new_content = add_copyright(content, dark=is_dark)
    if new_content != content:
        fpath.write_text(new_content, encoding="utf-8")
        print(f"[OK] {fpath.name}")
    else:
        print(f"[SKIP] {fpath.name}")
print("Done.")
