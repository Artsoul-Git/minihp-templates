# -*- coding: utf-8 -*-
"""
ミニホームページ・テンプレート集に
1. 「📋 コード取得」モーダル（HTML / CSS / :root を3タブで取得・コピー）
2. CSSアニメーション（Hero Ken Burns / Heroテキスト順次フェードイン / スクロールフェードイン）
を一括追加するスクリプト。
"""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent

# ============================================================
# コード取得モーダル ─ HTML
# ============================================================
CODE_TRIGGER_HTML = r"""
  <!-- コード取得トリガー（左上） -->
  <button class="__code-trigger" type="button" onclick="document.getElementById('__code-modal').classList.add('__open');__renderCode('html');" aria-label="このページのコード取得">
    <span class="__code-icon">&lt;/&gt;</span><span>コード取得</span>
  </button>

  <!-- コード取得モーダル -->
  <div class="__code-modal" id="__code-modal" role="dialog" aria-modal="true" aria-label="このページのコード">
    <div class="__code-modal-overlay" onclick="document.getElementById('__code-modal').classList.remove('__open');"></div>
    <div class="__code-modal-inner">
      <div class="__code-modal-header">
        <div class="__code-tabs">
          <button type="button" class="__code-tab __active" data-tab="html" onclick="__renderCode('html')">HTML 全体</button>
          <button type="button" class="__code-tab" data-tab="css" onclick="__renderCode('css')">CSS のみ</button>
          <button type="button" class="__code-tab" data-tab="root" onclick="__renderCode('root')">配色だけ (:root)</button>
        </div>
        <button type="button" class="__code-modal-close" onclick="document.getElementById('__code-modal').classList.remove('__open');" aria-label="閉じる">✕</button>
      </div>
      <div class="__code-modal-body">
        <pre id="__code-display">読み込み中…</pre>
      </div>
      <div class="__code-modal-footer">
        <span class="__code-hint">先頭の <code>:root</code> を書き換えると配色が変わります</span>
        <button type="button" class="__code-copy-btn" onclick="__copyCode()">📋 クリップボードにコピー</button>
      </div>
    </div>
  </div>
"""


# ============================================================
# コード取得モーダル ─ CSS
# ============================================================
CODE_MODAL_CSS = r"""
  /* ========== コード取得トリガー ========== */
  .__code-trigger {
    position: fixed; top: 18px; left: 18px; z-index: 9998;
    background: rgba(20, 20, 20, 0.84); color: #fff;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 999px;
    padding: 11px 22px 11px 16px;
    font-family: inherit; font-size: 14px; font-weight: 600;
    letter-spacing: 0.08em;
    cursor: pointer;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.22);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    transition: transform 0.2s, box-shadow 0.2s, background 0.2s;
    display: inline-flex; align-items: center; gap: 8px;
  }
  .__code-trigger:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.34);
    background: rgba(0, 0, 0, 0.92);
  }
  .__code-icon {
    display: inline-block; width: 26px; height: 22px; line-height: 22px;
    border-radius: 4px; background: rgba(255,255,255,0.18);
    text-align: center; font-weight: 700; font-size: 11px;
    font-family: "SF Mono", "Consolas", monospace;
  }
  @media (max-width: 600px) {
    .__code-trigger { top: 12px; left: 12px; padding: 9px 16px 9px 12px; font-size: 13px; }
  }

  /* ========== モーダル ========== */
  .__code-modal {
    position: fixed; inset: 0; z-index: 10000;
    display: none; align-items: center; justify-content: center;
    padding: 20px;
  }
  .__code-modal.__open { display: flex; }
  .__code-modal-overlay {
    position: absolute; inset: 0;
    background: rgba(0, 0, 0, 0.62);
    backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  }
  .__code-modal-inner {
    position: relative;
    background: #1e1e1e; color: #e0e0e0;
    width: 100%; max-width: 920px; max-height: 85vh;
    border-radius: 8px;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.5);
    display: flex; flex-direction: column;
    overflow: hidden;
    font-family: "Hiragino Kaku Gothic ProN", "Yu Gothic", sans-serif;
  }
  .__code-modal-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 14px 16px; background: #161616;
    border-bottom: 1px solid rgba(255,255,255,0.08);
    gap: 12px; flex-wrap: wrap;
  }
  .__code-tabs { display: flex; gap: 4px; flex-wrap: wrap; }
  .__code-tab {
    background: transparent; color: #999;
    border: 1px solid rgba(255,255,255,0.12);
    padding: 9px 16px; border-radius: 4px;
    font-family: inherit; font-size: 13px; cursor: pointer;
    transition: background 0.15s, color 0.15s, border-color 0.15s;
  }
  .__code-tab:hover { background: rgba(255,255,255,0.08); color: #fff; }
  .__code-tab.__active { background: #c8392c; color: #fff; border-color: #c8392c; }
  .__code-modal-close {
    background: transparent; color: #aaa; border: none;
    width: 36px; height: 36px; font-size: 18px; cursor: pointer;
    border-radius: 50%; transition: background 0.15s, color 0.15s;
  }
  .__code-modal-close:hover { background: rgba(255,255,255,0.10); color: #fff; }
  .__code-modal-body {
    flex: 1; overflow: auto;
    padding: 16px 20px;
    background: #1e1e1e;
  }
  .__code-modal-body pre {
    margin: 0; padding: 0;
    color: #e0e0e0;
    font-family: "SF Mono", "Consolas", "Menlo", monospace;
    font-size: 12.5px; line-height: 1.7;
    white-space: pre; word-break: keep-all;
  }
  .__code-modal-footer {
    display: flex; align-items: center; justify-content: space-between;
    padding: 12px 16px; background: #161616;
    border-top: 1px solid rgba(255,255,255,0.08);
    gap: 12px;
  }
  .__code-hint {
    font-size: 12.5px; color: #999;
  }
  .__code-hint code {
    background: rgba(255,255,255,0.10); color: #ffc080;
    padding: 1px 6px; border-radius: 3px;
    font-family: "SF Mono", monospace; font-size: 11px;
  }
  .__code-copy-btn {
    background: #c8392c; color: #fff;
    border: none; padding: 10px 20px; border-radius: 4px;
    font-family: inherit; font-size: 13px; font-weight: 600;
    cursor: pointer; letter-spacing: 0.05em;
    transition: filter 0.15s, transform 0.15s, background 0.15s;
    white-space: nowrap;
  }
  .__code-copy-btn:hover { filter: brightness(1.1); transform: translateY(-1px); }
  .__code-copy-btn.__copied { background: #4a9e7e; }
  @media (max-width: 600px) {
    .__code-modal-inner { max-height: 92vh; }
    .__code-modal-body pre { font-size: 11px; }
    .__code-hint { display: none; }
  }

  /* ========== CSSアニメーション ========== */
  @keyframes __kenBurns {
    0%   { transform: scale(1.0); }
    100% { transform: scale(1.10); }
  }
  .hero-bg, .hero-image, [class*="hero"] > [class*="bg"] {
    animation: __kenBurns 24s ease-out infinite alternate;
  }

  @keyframes __fadeUp {
    0%   { opacity: 0; transform: translateY(24px); }
    100% { opacity: 1; transform: translateY(0); }
  }
  .hero-inner > *, .hero > *:not(.hero-bg):not(.hero-image) {
    opacity: 0;
    animation: __fadeUp 0.9s cubic-bezier(0.2, 0.7, 0.2, 1) forwards;
  }
  .hero-inner > *:nth-child(1), .hero > *:nth-of-type(1):not(.hero-bg):not(.hero-image) { animation-delay: 0.1s; }
  .hero-inner > *:nth-child(2), .hero > *:nth-of-type(2):not(.hero-bg):not(.hero-image) { animation-delay: 0.3s; }
  .hero-inner > *:nth-child(3), .hero > *:nth-of-type(3):not(.hero-bg):not(.hero-image) { animation-delay: 0.5s; }
  .hero-inner > *:nth-child(4), .hero > *:nth-of-type(4):not(.hero-bg):not(.hero-image) { animation-delay: 0.7s; }
  .hero-inner > *:nth-child(5), .hero > *:nth-of-type(5):not(.hero-bg):not(.hero-image) { animation-delay: 0.9s; }
  .hero-inner > *:nth-child(6) { animation-delay: 1.1s; }

  .__fade-in {
    opacity: 0; transform: translateY(32px);
    transition: opacity 0.8s cubic-bezier(0.2, 0.7, 0.2, 1),
                transform 0.8s cubic-bezier(0.2, 0.7, 0.2, 1);
  }
  .__fade-in.__visible {
    opacity: 1; transform: translateY(0);
  }

  @media (prefers-reduced-motion: reduce) {
    .hero-bg, .hero-image, [class*="hero"] > [class*="bg"] { animation: none; }
    .hero-inner > *, .hero > * { opacity: 1; animation: none; }
    .__fade-in { opacity: 1; transform: none; transition: none; }
  }
"""


# ============================================================
# モーダル用JavaScript（フェッチ＋3タブ切替＋クリップボードコピー）
# ============================================================
CODE_MODAL_JS = r"""
<script>
(function() {
  let __cache = null;

  async function __fetchPage() {
    try {
      const res = await fetch(window.location.href, { cache: 'no-store' });
      return await res.text();
    } catch (e) {
      return '<!-- 取得エラー: ' + e.message + ' -->';
    }
  }

  async function __getContent() {
    if (!__cache) __cache = await __fetchPage();
    return __cache;
  }

  window.__renderCode = async function(tab) {
    const display = document.getElementById('__code-display');
    if (!display) return;
    const tabs = document.querySelectorAll('.__code-tab');
    tabs.forEach(t => t.classList.toggle('__active', t.dataset.tab === tab));
    display.textContent = '読み込み中…';

    const fullText = await __getContent();
    let text = '';

    if (tab === 'html') {
      text = fullText;
    } else if (tab === 'css') {
      const matches = fullText.match(/<style[^>]*>([\s\S]*?)<\/style>/g);
      if (matches) {
        text = matches.map(s => s.replace(/<\/?style[^>]*>/g, '').trim())
                      .join('\n\n/* ===== */\n\n');
      } else {
        text = '/* <style> ブロックが見つかりません */';
      }
    } else if (tab === 'root') {
      const m = fullText.match(/:root\s*\{[\s\S]*?\n\s*\}/);
      text = m ? m[0] : '/* :root が見つかりません */';
    }
    display.textContent = text;
  };

  window.__copyCode = function() {
    const text = document.getElementById('__code-display').textContent;
    const btn = document.querySelector('.__code-copy-btn');

    function fallbackCopy(txt) {
      const ta = document.createElement('textarea');
      ta.value = txt;
      ta.style.position = 'fixed'; ta.style.left = '-9999px';
      document.body.appendChild(ta);
      ta.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (e) {}
      document.body.removeChild(ta);
      return ok;
    }

    function onSuccess() {
      const orig = btn.textContent;
      btn.textContent = '✓ コピーしました';
      btn.classList.add('__copied');
      setTimeout(() => {
        btn.textContent = orig;
        btn.classList.remove('__copied');
      }, 1800);
    }

    if (navigator.clipboard && document.hasFocus()) {
      navigator.clipboard.writeText(text).then(onSuccess).catch(() => {
        if (fallbackCopy(text)) onSuccess();
        else alert('コピーに失敗しました。手動で選択してください。');
      });
    } else {
      if (fallbackCopy(text)) onSuccess();
      else alert('コピーに失敗しました。手動で選択してください。');
    }
  };

  // ESCで閉じる
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      const m = document.getElementById('__code-modal');
      if (m) m.classList.remove('__open');
    }
  });

  // スクロールフェードイン
  document.addEventListener('DOMContentLoaded', () => {
    const targets = document.querySelectorAll(
      'section.block, .about-grid, .services, .gallery, .contact-grid, .service-card, .gallery-item'
    );
    if (!('IntersectionObserver' in window)) {
      targets.forEach(el => el.classList.add('__visible', '__fade-in'));
      return;
    }
    const obs = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('__visible');
          obs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    targets.forEach(el => {
      el.classList.add('__fade-in');
      obs.observe(el);
    });
  });
})();
</script>
"""


# ============================================================
# 挿入関数
# ============================================================
def add_code_modal(content: str) -> str:
    if 'class="__code-trigger"' in content:
        return content  # 既に挿入済み
    # bodyタグ直後にトリガーHTMLを挿入（既存の閉じるボタンと共存）
    content = content.replace("<body>", "<body>\n" + CODE_TRIGGER_HTML, 1)
    # </style> 直前にCSSを挿入
    content = content.replace("</style>", CODE_MODAL_CSS + "\n</style>", 1)
    # </body> 直前にJSを挿入
    content = content.replace("</body>", CODE_MODAL_JS + "\n</body>", 1)
    return content


# ============================================================
# 実行
# ============================================================
for fpath in sorted(BASE.glob("template-*.html")):
    content = fpath.read_text(encoding="utf-8")
    new_content = add_code_modal(content)
    if new_content != content:
        fpath.write_text(new_content, encoding="utf-8")
        print(f"[OK] {fpath.name}")
    else:
        print(f"[SKIP] {fpath.name} (既に挿入済み)")

print("Done.")
