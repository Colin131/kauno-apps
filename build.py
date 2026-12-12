"""Run python build.py from any directory to refresh the public static pages."""
from pathlib import Path
from html import escape
import json

root = Path(__file__).resolve().parent
languages = dict(zip('zh-Hans zh-Hant en ja ko fr de es ru uk hu vi ar'.split(),
                     '简体中文 繁體中文 English 日本語 한국어 Français Deutsch Español Русский Українська Magyar Tiếng_Việt العربية'.split()))
for product in root.glob('*/content.json'):
    dest = product.parent
    content = json.loads(product.read_text(encoding='utf8'))
    config = json.loads((dest/'app.json').read_text(encoding='utf8'))
    email = escape(config['email'])
    def href(kind, lang):
        return kind + ('' if lang=='zh-Hans' else '-'+lang) + '.html'
    for lang, fields in content.items():
        app = escape(config['name'].get(lang,config['name']['en']))
        for kind in ('privacy','support'):
            policy = kind=='privacy'
            title = escape(fields['policy' if policy else 'support'])
            other = escape(fields['support' if policy else 'policy'])
            alternate = href('support' if policy else 'privacy', lang)
            switch = ' '.join(f'<a lang="{k}" hreflang="{k}" href="{href(kind,k)}">{languages[k].replace("_"," ")}</a>' for k in content if k!=lang)
            body = ''.join(f'<p>{escape(p)}</p>' for p in fields['privacy']) if policy else f'<p class="guide">{escape(fields["help"])}</p>'
            page = f"""<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang=='ar' else 'ltr'}">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer">
<title>{app} · {title}</title>
<link rel="stylesheet" href="../site.css">
<header><a href="../index.html"><span class="mark"></span>KAUNO</a><a href="{alternate}">{other} ↗</a></header>
<main>
<details><summary>{languages[lang].replace('_',' ')} · Language</summary><nav>{switch}</nav></details>
<div class="eyebrow">{app}　/　iOS　·　{config['date']}</div>
<h1>{title}</h1>
{body}
<section><p>{escape(fields['notice'])}</p>
<a dir="ltr" class="email" href="mailto:{email}">{email}</a></section>
</main>
<footer>{app}　·　<a href="{alternate}">{other}</a></footer>
</html>
"""
            (dest/href(kind,lang)).write_text(page,encoding="utf8",newline="\n")
