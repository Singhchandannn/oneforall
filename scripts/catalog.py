"""Build the standalone, searchable style browser without requests, fonts or a server."""
from pathlib import Path
import html
import json

ROOT = Path(__file__).resolve().parents[1]
PAGE = r"""<!doctype html>
<html lang="en">
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>oneforall · Film styles</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#101c2b;color:#f6f0e6;font:16px system-ui,sans-serif}
main{max-width:1420px;margin:auto;padding:38px 5vw}nav,header,.row{display:flex;gap:1em;align-items:center;justify-content:space-between;flex-wrap:wrap}
nav{font-weight:700;color:#92e4c7}a{color:inherit;text-underline-offset:4px}
h1{font-size:clamp(45px,6vw,90px);letter-spacing:-.065em;line-height:1;margin:.6em 0 .36em}
p{line-height:1.5;margin:.35em 0 1em;color:#c5d1dd}input,select{padding:.8em 1em;border:1px solid #647789;color:inherit;background:#172a3f;border-radius:9px;font:inherit;max-width:100%}
input{flex:1;min-width:min(17em,100%)}output{color:#94dfc4;font-variant-numeric:tabular-nums}
header{margin:1em 0 2em}.grid{display:grid;gap:2.1em 1.4em;grid-template-columns:repeat(auto-fill,minmax(min(300px,100%),1fr))}
img{width:100%;aspect-ratio:16/9;display:block;object-fit:cover;background:#22384c;border-radius:8px}
small{color:#92e4c7;font-weight:600}h2{font-size:1.22em;letter-spacing:-.02em;margin:.55em 0 .15em}h2 a{text-decoration:none}
article p{font-size:14px;margin:.35em 0 .8em}article .row{font-size:14px}.num{color:#ff946f}
a:focus-visible,input:focus,select:focus{outline:3px solid #ff946f;outline-offset:3px}
a:hover{color:#ff946f}footer{margin-top:4em;border-top:1px solid #305168;padding:1.2em 0}
</style>
<main>
<nav><span>oneforall &nbsp; / &nbsp; STYLE LIBRARY</span><a href="gallery.html">Motion gallery ↗</a></nav>
<h1>Find a film style</h1>
<p>Choose a poster to read its direction guide. Search in English or Chinese, or use a folder name.</p>
<header><input aria-label="Search styles" id="q" type="search" placeholder="Try watercolor, 水彩 or maps">
<select aria-label="Category" id="cat"><option value="">All categories</option>__OPTIONS__</select>
<output id="count" aria-live="polite"></output></header>
<div class="grid">__CARDS__</div>
<p id="none" hidden>No matches. Try another word or clear the category.</p>
<footer><a href="../README.md">Project guide</a> · <a href="../LICENSE">Credits and licenses</a></footer>
</main>
<script>
const byId=id=>document.getElementById(id), cards=[...document.querySelectorAll('article')];
function filter(){
 const terms=byId('q').value.toLowerCase().trim().split(/\s+/),cat=byId('cat').value;
 let n=0;
 for(const c of cards){
   c.hidden=!!((cat && c.dataset.cat!==cat)||!terms.every(t=>c.dataset.key.includes(t)));
   if(!c.hidden)n++;
 }
 byId('count').textContent=n+' / '+cards.length;byId('none').hidden=n>0;
}
byId('q').oninput=byId('cat').onchange=filter;filter();
</script></html>
"""


def build():
    styles = [json.loads(p.read_text(encoding="utf8")) for p in (ROOT / "styles").glob("*/style.json")
              if not p.parent.name.startswith("_")]
    styles.sort(key=lambda s: int(s["num"]))
    categories = list(dict.fromkeys(s["category_en"] for s in styles))
    esc = html.escape
    options = "".join(f"<option>{esc(c)}</option>" for c in categories)
    cards = []
    for s in styles:
        slug, name, category = esc(s["slug"]), esc(s["en"]), esc(s["category_en"])
        key = esc(json.dumps(s, ensure_ascii=False).lower())
        photo = f"../styles/{slug}/poster.jpg"
        guide = f"../styles/{slug}/STYLE.md"
        note = " · Image generation" if "image-generation" in s.get("needs", []) else ""
        cards.append(f"""<article data-cat="{category}" data-key="{key}">
<a href="{guide}"><img src="{photo}" loading="lazy" alt="{name} example"></a>
<h2><a href="{guide}">{name}</a></h2><small>{esc(s['cn'])} · {category}{note}</small>
<p>{esc(s['line'])}</p><div class="row"><a href="../styles/{slug}/DEMO.md">Production notes</a>
<span class="num">{slug}</span></div></article>""")
    return PAGE.replace("__OPTIONS__", options).replace("__CARDS__", "\n".join(cards))


if __name__ == "__main__":
    dest = ROOT / "gallery" / "styles.html"
    dest.write_text(build(), encoding="utf8", newline="\n")
    print(dest)
