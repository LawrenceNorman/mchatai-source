"""A front page for an archive that stands on its own (series_book.py archive <src> <out> --front <dir> [--look <id>]).

The archive's first page was its list of publications, every page a numbered chip. With a front it opens on
the partner's own page: a hero, faces from the papers, one person followed through them, the decades, the
covers. Everything the page says and shows is content in <dir>; this file only knows the shapes:

  front.json   brand, nav, hero, sections, shelf, notice, footer, and "looks": {id: {name, css, hero, fonts, sections}}
  faces.json   [{k, i, s, n, c, src}]: a portrait, the issue and sheet that print it, the name and caption
  looks/*.css  one look's styles over the shared ones below; fonts/*.woff2 are inlined (the hosted page's
               CSP allows only its own files and data: URIs)

A look is one word ("look" in front.json, or --look), so a partner can be shown the same working site in
several designs. The pages gain, beside the front: #/archive (publications by cover), #/archive/<id> (one
publication), #/archive/faces (every portrait), #/archive/<list>/<group> (a list opened at one group), and a
page's own portraits beside its transcript. With front.json "timeline" and "people" (12-21): #/archive/timeline is a
list of lives by decade and #/archive/people every portrait, each tied to the page that prints it. Every address
from before still opens what it opened.
"""
import base64
import json
import os

FACE_BOX, COVER_BOX, LEAD_BOX = (250, 330), (460, 640), (620, 860)


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default


def font_css(folder, fonts):
    out = []
    for f in fonts or []:
        with open(os.path.join(folder, f["file"]), "rb") as fh:
            uri = base64.b64encode(fh.read()).decode("ascii")
        out.append(f'@font-face{{font-family:"{f["family"]}";font-style:{f.get("style", "normal")};font-weight:{f.get("weight", "400")};'
                   f'font-display:swap;src:url(data:font/woff2;base64,{uri}) format("woff2")}}')
    return "\n".join(out)


def eras(src, spec):
    """A list's groups as decades: how many people, and the few named first (those with a story come first)."""
    data = load(os.path.join(src, spec["list"] + ".json"), {}) or {}
    chosen, out = spec.get("names") or {}, []
    for g in data.get("groups") or []:
        rows = sorted(g["rows"], key=lambda r: 0 if any(spec.get("storyLink") and spec["storyLink"] in l[1] for l in r["links"]) else 1)
        names = chosen.get(g["title"]) or [r["name"] for r in rows[:spec.get("show", 3) if len(rows) != spec.get("show", 3) + 1 else None]]      # never "and 1 more"
        missing = [n for n in names if n not in [r["name"] for r in g["rows"]]]
        if missing:
            raise ValueError(f'{spec["list"]} {g["title"]}: not in the list: {", ".join(missing)}')
        out.append({"t": g["title"], "n": len(g["rows"]), "names": names})
    return out


def build(folder, look, src, issues_dir, out, shrink, hosted_pictures, problems):
    """(what the page needs, {picture: where its text form is}, the html to add before </body>)."""
    front = load(os.path.join(folder, "front.json"))
    if not front:
        raise ValueError(f"--front {folder}: no front.json")
    look = look or front.get("look")
    spec = (front.get("looks") or {}).get(look)
    if not spec:
        raise ValueError(f'--front {folder}: no look "{look}" (has {", ".join(front.get("looks") or {})})')
    meta = load(os.path.join(src, "archive.json"), {})
    # front.json "portraits": false (12-25) ships no portraits at all: no faces.json rows, no pictures, no #/archive/faces
    faces = load(os.path.join(folder, "faces.json"), []) if front.get("portraits", True) else []
    by_key = {f["k"]: f for f in faces}
    rows, first = [], set()
    for f in faces:
        rel = f'resources/img/faces/{f["k"].replace(":", "-")}.jpg'
        shrink(os.path.normpath(os.path.join(folder, f["src"])), os.path.join(out, rel), FACE_BOX)
        rows.append({"k": f["k"], "i": f["i"], "s": f["s"], "n": f["n"], "c": f["c"], "p": rel})
    shown = {r["k"]: r for r in rows}

    def face(k):
        if k not in by_key:
            problems.append(f"front.json names a face that is not in faces.json: {k}")
            return None
        first.add(shown[k]["p"])
        return shown[k]

    # a cover per publication: its first sheet, or the one front.json names, cropped when the scan has a black edge
    covers = {}
    for x in meta.get("issues") or []:
        if not x:
            continue
        c = (front.get("covers") or {}).get(str(x["id"]), {})
        page = os.path.join(issues_dir, x.get("slug") or "", "pages", f'{c.get("sheet", 1):03d}.jpg')
        if not os.path.isfile(page):
            problems.append(f"no cover for {x.get('slug') or x['id']}")
            continue
        rel = f'resources/img/covers/{x["id"]}.jpg'
        shrink(page, os.path.join(out, rel), COVER_BOX, crop=c.get("crop"))
        covers[x["id"]] = rel
        first.add(rel)
    data = {k: v for k, v in front.items() if not k.startswith("_") and k not in ("looks", "facesSkip", "facesNames", "covers", "wall", "eras")}
    data["look"] = {"id": look, "hero": spec["hero"], "sections": spec["sections"]}
    data["wall"] = [r for r in map(face, front.get("wall") or []) if r]
    for step in ((data.get("follow") or {}).get("steps") or []) + [(data.get("paper") or {}).get("lead") or {}]:
        if step.get("face") and face(step["face"]):        # shown large: its own copy, not the wall's
            step["pic"] = f'resources/img/front/{step["face"].replace(":", "-")}.jpg'
            shrink(os.path.normpath(os.path.join(folder, by_key[step["face"]]["src"])), os.path.join(out, step["pic"]), LEAD_BOX)
            first.add(step["pic"])
    data["covers"] = covers
    data["faceCount"] = len(rows)
    if front.get("eras"):
        data["eras"] = dict(front["eras"], rows=eras(src, front["eras"]))
    if front.get("title"):                                 # the inner pages name the archive as the front does
        meta["title"] = front["title"]
        with open(os.path.join(out, "resources", "archive", "archive.json"), "w", encoding="utf-8") as fh:
            json.dump(meta, fh, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(out, "resources", "archive", "faces.json"), "w", encoding="utf-8") as fh:
        json.dump([[r["k"], r["i"], r["s"], r["n"], r["c"], r["p"]] for r in rows], fh, ensure_ascii=False, separators=(",", ":"))
    pics = hosted_pictures(out, [("front", first), ("faces", {r["p"] for r in rows} - first)], problems)
    css = font_css(os.path.join(folder, "fonts"), spec.get("fonts"))
    with open(os.path.join(folder, "looks", spec["css"]), encoding="utf-8") as fh:
        css += "\n" + SHARED_CSS + "\n" + fh.read()
    mount = f"<style>\n{css}\n</style>\n<script>{SCRIPT}</script>\n"
    return data, pics, mount


SHARED_CSS = r"""
html{scroll-behavior:smooth}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
.f-in{max-width:74rem;margin:0 auto;padding:0 20px}
body.front main,body.wide main{max-width:none;padding:0}
body.front #view>.f-sec,body.wide #view>.f-sec{padding:clamp(40px,6vw,76px) 0}
.top .in,footer{max-width:74rem;padding-left:20px;padding-right:20px}
.f-notice{margin:0;padding:8px 20px;text-align:center;font:500 13px/1.45 var(--sans);background:var(--notice-bg);color:var(--notice-ink)}
.f-sec h2{margin:0;font:var(--h2-weight,400) clamp(28px,3.6vw,44px)/1.1 var(--display);letter-spacing:var(--display-track,0);text-wrap:balance}
.f-sec .say{margin:12px 0 0;max-width:38rem;font:18px/1.55 var(--serif);color:var(--soft)}
.f-go{display:inline-block;margin-top:22px;font:600 15px/1.4 var(--sans);color:var(--accent);text-underline-offset:4px}
.f-q{display:flex;max-width:36rem;margin:22px 0 0;border:2px solid var(--q-line,var(--ink));background:var(--q-bg,#fff)}
.f-q input{flex:1;min-width:0;border:0;background:none;padding:13px 14px;font:17px/1.3 var(--sans);color:#141412}
.f-q input::placeholder{color:#66665f;opacity:1}
.f-q button{border:0;padding:0 20px;font:600 15px var(--sans);background:var(--q-btn,var(--ink));color:var(--q-btn-ink,#fff);cursor:pointer}
.f-q input:focus{outline:none}.f-q:focus-within{outline:3px solid var(--focus);outline-offset:2px}
.f-try{display:flex;flex-wrap:wrap;gap:4px 14px;margin:12px 0 0;padding:0;list-style:none;font:14.5px/1.5 var(--sans)}
.f-try a{color:inherit;text-underline-offset:3px}
a:focus-visible,button:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.f-face{position:relative;display:block;overflow:hidden;background:#8d8a78;aspect-ratio:1;color:#fff;text-decoration:none}
.f-face img{display:block;width:100%;height:100%;object-fit:cover;object-position:50% 18%;transform:scale(var(--z,1.07))}
.f-face.oval{--z:1.34}
.f-face span{position:absolute;inset:auto 0 0 0;padding:22px 8px 7px;font:600 12.5px/1.25 var(--sans);background:linear-gradient(transparent,rgba(10,10,8,.86) 46%);opacity:0;transition:opacity .16s}
.f-face span small{display:block;font-weight:400;font-size:11.5px;opacity:.9}
.f-face:hover span,.f-face:focus-visible span{opacity:1}
.f-steps{list-style:none;margin:34px 0 0;padding:0;display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));gap:0 26px}
.f-steps li{border-top:3px solid var(--rule);padding-top:12px}
.f-steps .yr{display:block;font:400 30px/1 var(--display);margin-bottom:12px}
.f-steps .pic{display:block;margin:0 0 12px;background:var(--accent-soft)}
.f-steps .pic img{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;object-position:50% 12%}
.f-steps q{display:block;quotes:"“" "”";font:17px/1.45 var(--serif)}
.f-steps .nopic q{font:23px/1.32 var(--display)}
.f-steps a.src{display:inline-block;margin-top:9px;font:500 13.5px/1.4 var(--sans);color:var(--accent);text-underline-offset:3px}
.f-eras{list-style:none;margin:30px 0 0;padding:0;columns:2;column-gap:56px}
.f-eras li{break-inside:avoid;border-top:1px solid var(--line)}
.f-eras a{display:grid;grid-template-columns:5.4rem minmax(0,1fr) auto;gap:14px;align-items:baseline;padding:13px 0;text-decoration:none;color:var(--ink)}
.f-eras b{font:400 25px/1 var(--display)}
.f-eras span{font:16.5px/1.4 var(--serif)}
.f-eras small{font:500 13.5px/1 var(--sans);color:var(--soft);font-variant-numeric:tabular-nums}
.f-eras a:hover span{color:var(--accent)}
.f-shelf{list-style:none;margin:34px 0 0;padding:0;display:grid;gap:34px 26px;grid-template-columns:repeat(5,minmax(0,1fr));align-items:start}
.f-shelf a{display:block;text-decoration:none;color:var(--ink)}
.f-shelf img{display:block;width:100%;aspect-ratio:3/4.1;object-fit:cover;object-position:50% 0;background:var(--accent-soft);border:1px solid var(--cover-line,var(--line))}
.f-shelf b{display:block;margin-top:11px;font:600 16px/1.3 var(--sans)}
.f-shelf small{display:block;margin-top:3px;font:14px/1.4 var(--sans);color:var(--soft)}
.f-shelf a:hover b{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.f-lists{list-style:none;margin:28px 0 0;padding:0;display:grid;gap:0 40px;grid-template-columns:repeat(2,minmax(0,1fr))}
.f-lists a{display:block;padding:15px 0;border-top:1px solid var(--line);text-decoration:none;color:var(--ink)}
.f-lists b{font:400 22px/1.2 var(--display)}.f-lists span{display:block;margin-top:4px;font:16px/1.45 var(--serif);color:var(--soft)}
.f-lists a:hover b{color:var(--accent)}
.f-two{display:grid;gap:40px 64px;grid-template-columns:repeat(2,minmax(0,1fr));align-items:start}
.f-names{margin:20px 0 0;padding:0;list-style:none;columns:2;column-gap:30px;font:17px/1.4 var(--serif)}
.f-names li{break-inside:avoid;padding:5px 0}
.f-about{margin:16px 0 0;max-width:34rem;font:20px/1.5 var(--serif)}
.f-strip{display:grid;gap:6px;margin:30px 0 0;grid-template-columns:repeat(10,minmax(0,1fr))}
.f-foot{display:grid;gap:26px 48px;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr)}
.f-foot p{margin:0 0 10px;max-width:40rem}.f-foot ul{list-style:none;margin:0;padding:0;font-size:15px}.f-foot li{padding:3px 0}
.f-foot a{color:inherit;text-underline-offset:3px}
.f-head{padding:44px 0 0}.f-head h1{font-family:var(--display);font-weight:var(--h2-weight,400)}
.f-pubs{list-style:none;margin:26px 0 0;padding:0}
.f-pubs li{border-top:1px solid var(--line)}
.f-pubs a.pub{display:grid;grid-template-columns:86px minmax(0,1fr);gap:20px;padding:18px 0;text-decoration:none;color:var(--ink)}
.f-pubs img{width:86px;height:116px;object-fit:cover;object-position:50% 0;border:1px solid var(--line)}
.f-pubs b{display:block;font:400 23px/1.2 var(--display)}.f-pubs a.pub:hover b{color:var(--accent)}
.f-pubs small{display:block;margin:4px 0 8px;font:14px/1.4 var(--sans);color:var(--soft)}
.f-pubs span{display:block;max-width:46rem;font:16.5px/1.5 var(--serif)}
.f-issue{display:grid;gap:30px 44px;grid-template-columns:minmax(180px,300px) minmax(0,1fr);align-items:start;margin-top:26px}
.f-issue>img{width:100%;border:1px solid var(--line)}
.f-all{display:grid;gap:26px 14px;margin:26px 0 0;padding:0;list-style:none;grid-template-columns:repeat(auto-fill,minmax(132px,1fr))}
.f-all a{display:block;text-decoration:none;color:var(--ink)}
.f-all .f-face{aspect-ratio:4/5}
.f-all b{display:block;margin-top:8px;font:600 14.5px/1.3 var(--sans)}.f-all small{display:block;font:13.5px/1.35 var(--sans);color:var(--soft);overflow-wrap:anywhere}
.f-all a:hover b{color:var(--accent)}
.f-here{display:flex;flex-wrap:wrap;gap:12px;margin:18px 0 0;padding:0;list-style:none}
.f-here li{width:104px;font:600 12.5px/1.3 var(--sans)}.f-here img{display:block;width:104px;height:126px;object-fit:cover;object-position:50% 15%;margin-bottom:5px}
.p-jump{display:flex;flex-wrap:wrap;gap:6px 18px;margin:18px 0 10px;font:600 15px/1.5 var(--sans)}
.p-jump a{color:var(--accent);text-underline-offset:3px}
.p-grp{margin-top:6px}.p-grp>.sec,#portraits>.sec{margin:34px 0 4px;font-size:clamp(26px,2.6vw,32px)}
.p-row{display:grid;grid-template-columns:86px minmax(0,1fr);gap:0 20px;padding:18px 0;border-top:1px solid var(--line);scroll-margin-top:72px}
.p-row>div{grid-column:2}
.p-row .p-pic{grid-column:1;grid-row:1;width:86px;aspect-ratio:4/5;align-self:start}
.p-row h3{margin:0;font:400 23px/1.2 var(--display)}.p-row h3 small{font:400 15px/1.3 var(--sans);color:var(--soft)}
.p-row.p-here{background:color-mix(in srgb,var(--accent) 7%,transparent);box-shadow:-14px 0 0 color-mix(in srgb,var(--accent) 7%,transparent),14px 0 0 color-mix(in srgb,var(--accent) 7%,transparent)}
.f-src{margin:3px 0 0;font:13px/1.35 var(--sans)}.f-src a{color:var(--accent);text-underline-offset:3px}
.p-pub a{color:inherit;text-decoration:none}.p-pub a:hover{color:var(--accent)}
.p-row p{margin:5px 0 0;max-width:46rem;font:16.5px/1.5 var(--serif)}
.p-row .tags{font:14px/1.4 var(--sans);color:var(--soft)}
.p-row .p-in{font:14.5px/1.55 var(--sans)}.p-row .p-in a{color:var(--accent);text-underline-offset:3px}
.p-row .links{display:flex;flex-wrap:wrap;gap:4px 16px;font:14px/1.4 var(--sans)}.p-row .links a{color:var(--accent);text-underline-offset:3px}
.p-pub{margin:34px 0 0;font:600 19px/1.3 var(--sans)}
.p-more{margin-top:44px;font-size:28px}
main .story h1,.ar-hits h3{font-family:var(--display)!important;font-weight:var(--h2-weight,400)!important}
.sec{font-family:var(--display);font-weight:var(--h2-weight,400)}
.lede-s{color:var(--soft)}
.sec{scroll-margin-top:72px}
main{max-width:74rem;padding-left:20px;padding-right:20px}
@media (max-width:860px){
  .f-shelf{grid-template-columns:repeat(3,minmax(0,1fr))}
  .f-steps{grid-template-columns:1fr 1fr;gap:30px 20px}.f-eras{columns:1}.f-two,.f-foot{grid-template-columns:1fr}
  .f-strip{grid-template-columns:repeat(5,minmax(0,1fr))}
}
@media (max-width:560px){
  main{padding-left:16px;padding-right:16px}
  .top .in{padding:10px 16px}.f-in{padding:0 16px}footer{padding-left:16px;padding-right:16px}
  .top nav{flex-wrap:nowrap;overflow-x:auto;width:calc(100% + 32px);margin:0 -16px;padding:2px 16px;scrollbar-width:none;gap:12px;justify-content:space-between}
  .top nav::-webkit-scrollbar{display:none}.top nav a{white-space:nowrap;padding:6px 0}
  .f-steps{grid-template-columns:1fr}.f-steps li{display:grid;grid-template-columns:104px 1fr;gap:0 16px}.f-steps .yr{grid-column:1/-1}
  .f-steps .nopic{grid-column:1/-1}
  .f-lists{grid-template-columns:1fr}.f-shelf{grid-template-columns:1fr 1fr;gap:26px 16px}
  .f-eras a{grid-template-columns:4.4rem minmax(0,1fr) auto;gap:10px}
  .f-q input{padding:13px 12px;font-size:16px}.f-q button{padding:0 15px}
  .f-issue{grid-template-columns:1fr}.f-issue>img{max-width:210px}
  .f-all{grid-template-columns:repeat(3,minmax(0,1fr));gap:20px 10px}
  .p-row{grid-template-columns:64px minmax(0,1fr);gap:0 14px}.p-row .p-pic{width:64px}.p-row h3{font-size:20px}
}
"""

SCRIPT = r"""
// The front page of an archive (history/tools/archive_front.py). Runs after the page's own script: it takes over
// the archive's first page, the list of publications and the menu, and leaves search, lists and pages as they are.
(() => {
const F = AR.front, K = F.look;
document.documentElement.dataset.theme = "light";
document.body.classList.add("look-" + K.id);
const ext_ = u => /^https?:/.test(u) ? ' target="_blank" rel="noopener"' : "";
const a_ = ([t, u], cls) => `<a${cls ? ` class="${cls}"` : ""} href="${esc(u)}"${ext_(u)}>${esc(t)}</a>`;
const pic = (p, alt) => `<img data-src="${esc(p)}" alt="${esc(alt || "")}">`;
const isOval = k => (F.ovals || []).includes(+k.split(":")[0]);
const line = c => String(c || "").split("\n")[0].replace(/\.$/, "");
const faceA = (r, cap) => `<a class="f-face${isOval(r.k) ? " oval" : ""}" href="#/archive/${r.i}/${r.s}" aria-label="${esc(r.n + (r.c ? ", " + line(r.c) : "") + ", " + arYear(r.i))}">${pic(r.p)}${cap === false ? "" : `<span>${esc(r.n)}<small>${esc(line(r.c).slice(0, 70) || arYear(r.i))}</small></span>`}</a>`;
const arYear = i => { const m = /\d{4}/.exec(((ARC || {}).issues || [])[i] ? ARC.issues[i].date : ""); return m ? m[0] : ""; };
const form = () => `<form class="f-q" id="arq" role="search"><input type="search" id="arqi" placeholder="${esc(F.search.placeholder)}" aria-label="Search the archive"><button type="submit">Search</button></form>`
  + (F.search.tries ? `<ul class="f-try"><li>${esc(F.search.tryLabel || "Try")}</li>${F.search.tries.map(t => `<li><a href="#/archive/search/${encodeURIComponent(t)}">${esc(t)}</a></li>`).join("")}</ul>` : "");
const sec = (id, body) => `<section class="f-sec s-${id}" id="${id}"><div class="f-in">${body}</div></section>`;
const head = (s, more) => `<h2>${esc(s.title)}</h2>${s.say ? `<p class="say">${esc(s.say)}</p>` : ""}${more || ""}`;
const go = l => l ? a_(l, "f-go") : "";

const HERO = {
  wall: () => `<section class="f-hero f-wall"><div class="wall">${F.wall.map(r => faceA(r)).join("")}
    <div class="plate"><p class="by">${esc(F.hero.by)}</p><h1>${esc(F.hero.title)}</h1><p class="tag">${esc(F.hero.tag)}</p><p class="say">${esc(F.hero.say)}</p>${form()}</div></div></section>`,
  paper: () => { const P = F.paper, L = P.lead; return `<section class="f-hero f-paper"><div class="f-in">
    <div class="ears"><span>${esc(F.hero.tag)}</span><span>${esc(F.hero.by)}</span></div>
    <h1>${esc(F.hero.title)}</h1>
    <div class="dateline"><span>${esc(P.left)}</span><span>${esc(P.mid)}</span><span>${esc(P.right)}</span></div>
    <div class="cols"><div class="c1">${P.clips.map(c => `<article><h3>${esc(c.head)}</h3><p>${esc(c.text)}</p><p class="cite">${a_([c.cite, c.href])}</p></article>`).join("")}</div>
      <article class="c2"><h2>${esc(L.head)}</h2><a href="${esc(L.href)}" class="leadpic">${pic(L.pic, L.alt)}</a><p class="cap">${esc(L.cap)}</p><p>${esc(L.text)}</p>${go(L.go)}</article>
      <aside class="c3"><h3>${esc(P.findHead)}</h3><p>${esc(F.hero.say)}</p>${form()}<h3>${esc(P.indexHead)}</h3><ul>${P.index.map(([t, u, n]) => `<li><a href="${esc(u)}"${ext_(u)}><span>${esc(t)}</span><i></i><span>${esc(n.replace("{faces}", F.faceCount))}</span></a></li>`).join("")}</ul></aside></div>
  </div></section>`; },
  shelf: () => `<section class="f-hero f-cover"><div class="f-in"><div class="words"><p class="by">${esc(F.hero.by)}</p><h1>${esc(F.hero.title)}</h1><p class="tag">${esc(F.hero.tag)}</p><p class="say">${esc(F.hero.say)}</p>${form()}</div>
    <div class="fan">${F.fan.map(i => `<a href="#/archive/${i}" aria-label="${esc(arName(i))}">${pic(F.covers[i])}</a>`).join("")}</div></div></section>`,
};
const SEC = {
  faces: () => sec("faces", head(F.faces) + `<div class="f-strip">${F.wall.slice(0, 20).map(r => faceA(r)).join("")}</div>` + go([F.faces.go.replace("{n}", F.faceCount), "#/archive/faces"])),
  allfaces: () => "",
  follow: () => { const W = F.follow; return sec("follow", head(W) + `<ol class="f-steps" style="--n:${W.steps.length}">${W.steps.map(s =>
    `<li><span class="yr">${esc(s.year)}</span>${s.pic ? `<a class="pic" href="${esc(s.picHref || s.href)}">${pic(s.pic, s.alt)}</a>` : ""}<div class="${s.pic ? "" : "nopic"}">${s.quote ? `<q>${esc(s.quote)}</q>` : ""}${a_([s.src, s.href], "src")}</div></li>`).join("")}</ol>` + go(W.go)); },
  eras: () => { const E = F.eras; return sec("eras", head(E) + `<ol class="f-eras">${E.rows.map(r =>
    `<li><a href="#/archive/${esc(E.list)}/${encodeURIComponent(r.t)}"><b>${esc(r.t)}</b><span>${r.names.map(esc).join(", ")}${r.n > r.names.length ? ` and ${r.n - r.names.length} more` : ""}</span><small>${r.n}</small></a></li>`).join("")}</ol>`); },
  shelf: () => sec("shelf", head(F.shelf) + `<ul class="f-shelf">${F.shelf.groups.map(g =>
    `<li><a href="#/archive/${g.cover}">${pic(F.covers[g.cover])}<b>${esc(g.title)}</b><small>${esc(g.years)}${g.n ? " · " + esc(g.n) : ""}</small></a></li>`).join("")}</ul>` + go(F.shelf.go)),
  lists: () => sec("lists", head(F.lists) + `<ul class="f-lists">${ARC.lists.map(l => `<li><a href="#/archive/${esc(l.id)}"><b>${esc(l.title)}</b><span>${esc(l.blurb || "")}</span></a></li>`).join("")}</ul>`),
  project: () => { const V = F.voices, A = F.about; return sec("project", `<div class="f-two"><div>${head(V)}<ul class="f-names">${V.names.map(n => `<li>${esc(n)}</li>`).join("")}</ul>${go(V.go)}</div><div>${head(A)}<p class="f-about">${esc(A.text)}</p>${go(A.go)}</div></div>`); },
};
function frontPage(){
  return (F.notice ? `<p class="f-notice">${esc(F.notice)}</p>` : "") + HERO[K.hero]() + K.sections.map(s => SEC[s]()).join("");
}
function publications(){
  return sec("pubs", `<header class="f-head" style="padding-top:0"><h1>${esc(F.pubs.title)}</h1></header><p class="say">${esc(F.pubs.say)}</p>`
    + (ARC.contentNote ? `<p class="refs">${esc(ARC.contentNote)}</p>` : "")
    + `<ul class="f-pubs">${(ARC.shown || []).map(id => ARC.issues[id]).map(i => `<li><a class="pub" href="#/archive/${i.id}">${pic(F.covers[i.id])}<span><b>${esc(i.title)}</b><small>${esc(i.date)} · ${i.pages.length} pages</small>${esc((F.pubs.notes || {})[i.id] || i.note || "")}</span></a></li>`).join("")}</ul>`
    + `<h2 style="margin-top:48px">How this was made</h2>` + (ARC.method || []).map(p => `<p class="say">${esc(p)}</p>`).join(""));
}
function issue(id){
  const i = ARC.issues[id];
  if (!i) return notFound();
  const same = (F.shelf.groups.find(g => (g.ids || []).includes(id)) || {}).ids || [];
  return sec("one", `<p class="kicker"><a href="#/archive">Publications</a></p><div class="f-issue">${pic(F.covers[id], "Cover of " + arName(id))}<div>
    <h1 style="font-family:var(--display);font-weight:var(--h2-weight,400)">${esc(i.title)}</h1><p class="years">${esc(i.date)} · ${i.pages.length} pages</p>
    ${i.note ? `<p class="say">${esc(i.note)}</p>` : ""}
    <p class="refs" style="margin:14px 0 0">${a_([(i.hubLabel || "This item in the Griot's Archive") + " ↗", i.hub])}</p>
    ${same.length > 1 ? `<p class="refs" style="margin:14px 0 0">Other issues: ${same.filter(n => n !== id).map(n => `<a href="#/archive/${n}">${esc(ARC.issues[n].date)}</a>`).join(" · ")}</p>` : ""}
    <h2 style="margin-top:30px;font-size:24px">Read its pages</h2>
    <ol class="ar-pages" aria-label="Pages">${i.pages.map(p => `<li><a ${arEd() ? `class="${arTier(p.a)[2]}" ` : ""}href="#/archive/${id}/${p.s}" title="${esc(p.l)}${arEd() ? `: ${p.a}%` : ""}">${esc(arShort(p.l))}</a></li>`).join("")}</ol>
    ${arEd() ? `<div class="ar-legend">${ARC.tiers.map(t => `<span><span class="conf ${t[2]}">${t[0] ? t[0] + "%+" : "below"}</span> ${esc(t[1])}</span>`).join("")}</div>` : ""}</div></div>`);
}
let FACES = null;
const faces = () => FACES ? Promise.resolve(FACES) : arGet("faces.json").then(j => (FACES = j.map(([k, i, s, n, c, p]) => ({k, i, s, n, c, p}))));
const allFaces = () => faces().then(R => sec("every", `<header class="f-head" style="padding-top:0"><h1>${esc(F.faces.title)}</h1></header><p class="say">${esc(facesSay(R))}</p>
  <form class="f-q" id="ffq" role="search"><input type="search" id="ffi" placeholder="${esc(F.faces.find)}" aria-label="${esc(F.faces.find)}"></form>
  ${[...new Set(R.map(r => r.i))].sort((x, y) => ARC.shown.indexOf(x) - ARC.shown.indexOf(y)).map(i => `<div class="f-grp"><h2 style="margin-top:44px;font-size:28px">${esc(arName(i))}</h2><ul class="f-all">${R.filter(r => r.i === i).map(r =>
    `<li data-q="${esc((r.n + " " + r.c).toLowerCase())}"><a href="#/archive/${r.i}/${r.s}"><span class="f-face${isOval(r.k) ? " oval" : ""}">${pic(r.p)}</span><b>${esc(r.n)}</b><small>${esc(line(r.c).slice(0, 80))}</small></a></li>`).join("")}</ul></div>`).join("")}`));

const facesSay = R => { const ys = R.map(r => arYear(r.i)).filter(Boolean).sort();
  return F.faces.allSay.replace("{n}", R.length).replace("{from}", ys[0] || "").replace("{to}", ys[ys.length - 1] || ""); };
const findBox = t => `<form class="f-q" id="ffq" role="search"><input type="search" id="ffi" placeholder="${esc(t)}" aria-label="${esc(t)}"></form>`;
const noneYet = `<p class="refs" id="ffnone" hidden>No one here matches. Try part of a name, or <a href="#/archive/search">search every page</a>.</p>`;
// Timeline (front.json "timeline", 12-21): a list of lives by decade, laid out like the publications. Each life shows
// its portrait when the pages print one, the archive pages that name them (people.py: count, pages), then its outside
// sources. #/archive/<its list> opens it too; #/archive/timeline/<decade or name> opens it there.
function timeline(){
  const T = F.timeline, meta = ARC.lists.find(l => l.id === T.list);
  return Promise.all([arGet(meta.file), faces()]).then(([L, R]) => {
    const byK = Object.fromEntries(R.map(r => [r.k, r]));
    const row = r => {
      const f = r.face && byK[r.face], own = r.links.filter(l => /^#\//.test(l[1])), out = r.links.filter(l => /^https:\/\//.test(l[1]));
      const ps = (r.pages || []).filter(([i]) => ARC.issues[i]), lab = ([i, s]) => arName(i) + ", " + arLabel(i, s);
      // two sheets can print the same page number (a souvenir book repeats a proclamation): name those by sheet
      const pages = ps.map(x => `<a href="#/archive/${x[0]}/${x[1]}">${esc(ps.filter(y => lab(y) === lab(x)).length > 1 ? arName(x[0]) + ", Sheet " + x[1] : lab(x))}</a>`);
      return `<article class="p-row${f ? " has-pic" : ""}" data-name="${esc(r.name)}" data-q="${esc([r.name, r.aka].concat(r.quotes.map(q => q[1]), r.tags).join(" ").toLowerCase())}">`
        + (f ? `<a class="f-face p-pic${isOval(f.k) ? " oval" : ""}" href="#/archive/${f.i}/${f.s}" aria-label="${esc(f.n)}: the page that prints this portrait">${pic(f.p, f.n)}</a>` : "")
        + `<div><h3>${esc(r.name)}${r.aka ? ` <small>${esc(r.aka)}</small>` : ""}</h3>${r.quotes.map(([, t]) => `<p>${esc(t)}</p>`).join("")}`
        + (r.tags.length ? `<p class="tags">${r.tags.map(esc).join(" · ")}</p>` : "")
        + (r.count && own.length ? `<p class="p-in"><a href="${esc(own[0][1])}"><b>${esc(own[0][0])}</b></a>${pages.length ? ` · ${pages.join(" · ")}` : ""}</p>` : "")
        + (out.length ? `<p class="links">${out.map(([n, u]) => a_([/↗$/.test(n) ? n : n + " ↗", u])).join("")}</p>` : "") + `</div></article>`;
    };
    const jump = L.groups.map(g => `<a href="#/archive/timeline/${encodeURIComponent(g.title)}">${esc(g.title)}</a>`).join("");
    const more = (T.more || []).map(id => ARC.lists.find(l => l.id === id)).filter(Boolean);
    return sec("timeline", `<header class="f-head" style="padding-top:0"><h1>${esc(T.title)}</h1></header><p class="say">${esc(T.say)}</p>`
      + findBox(T.find) + `<p class="p-jump">${jump}</p>`
      + L.groups.map(g => `<section class="p-grp ar-grp"><h2 class="sec">${esc(g.title)}</h2>${g.rows.map(row).join("")}</section>`).join("")
      + noneYet + (T.source ? `<p class="refs" style="margin-top:34px">${esc(T.source)}</p>` : "")
      + (more.length ? `<h2 class="p-more">${esc(T.moreTitle)}</h2><ul class="f-lists">${more.map(l => `<li><a href="#/archive/${esc(l.id)}"><b>${esc(l.title)}</b><span>${esc(l.blurb || "")}</span></a></li>`).join("")}</ul>` : ""));
  });
}
// People (front.json "people", 12-21): every portrait the pages print, by publication. Each opens the page that prints
// it and names that page; a portrait of someone on the Timeline (people.py "faces") links to their entry there.
function people(){
  const P = F.people, T = F.timeline, meta = T && ARC.lists.find(l => l.id === T.list);
  return Promise.all([meta ? arGet(meta.file) : null, faces()]).then(([L, R]) => {
    const life = {};
    ((L && L.groups) || []).forEach(g => g.rows.forEach(r => (r.faces || (r.face ? [r.face] : [])).forEach(k => { life[k] = life[k] || r.name; })));
    const card = r => `<li data-q="${esc([r.n, r.c, arName(r.i)].join(" ").toLowerCase())}"><a href="#/archive/${r.i}/${r.s}"><span class="f-face${isOval(r.k) ? " oval" : ""}">${pic(r.p)}</span><b>${esc(r.n)}</b><small>${esc(line(r.c).slice(0, 80))}</small></a>`
      + `<p class="f-src"><a href="#/archive/${r.i}/${r.s}">${esc(arLabel(r.i, r.s))}</a>${life[r.k] && P.onTimeline ? ` · <a href="#/archive/timeline/${encodeURIComponent(life[r.k])}">${esc(P.onTimeline)}</a>` : ""}</p></li>`;
    const groups = [...new Set(R.map(r => r.i))].sort((x, y) => ARC.shown.indexOf(x) - ARC.shown.indexOf(y)).map(i =>
      `<div class="f-grp"><h3 class="p-pub"><a href="#/archive/${i}">${esc(arName(i))}</a></h3><ul class="f-all">${R.filter(r => r.i === i).map(card).join("")}</ul></div>`).join("");
    return sec("people", `<header class="f-head" style="padding-top:0"><h1>${esc(P.title)}</h1></header><p class="say">${esc(P.say.replace("{faces}", facesSay(R)))}</p>`
      + findBox(P.find) + groups + noneYet);
  });
}
// a day-old address, #/archive/people/<decade>, opens the Timeline there
const isTimeline = p => !!F.timeline && (p[1] === "timeline" || p[1] === F.timeline.list || (p[1] === "people" && /^\d+s$/.test(p[2] || "")));
const isPeople = p => !!F.people && !isTimeline(p) && (p[1] === "people" || p[1] === "faces");

// take over the archive's own functions; every name below is the page script's
const listBase = arList, pageBase = arPage, wireBase = arWire;
const wide = h => { document.body.classList.add("wide"); return h; };
arHome = () => {
  const p = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean);
  if (!p.length){ document.body.classList.add("front"); return frontPage(); }
  if (isTimeline(p)) return timeline().then(wide);
  if (isPeople(p)) return people().then(wide);
  if (p[1] === "faces" && F.faces) return allFaces().then(wide);
  if (/^\d+$/.test(p[1] || "")) return wide(issue(+p[1]));
  return wide(publications());
};
arList = id => F.timeline && id === F.timeline.list ? timeline().then(wide) : listBase(id);
arPage = (id, s) => Promise.all([pageBase(id, s), faces()]).then(([h, R]) => {
  const here = R.filter(r => r.i === id && r.s === s);
  return here.length ? h.replace('<div class="ar-cols">', `<ul class="f-here" aria-label="Portraits on this page">${here.map(r => `<li>${pic(r.p, r.n)}${esc(r.n)}</li>`).join("")}</ul><div class="ar-cols">`) : h;
});
arWire = () => {
  wireBase(); pictures(el("view"));
  const p = location.hash.replace(/^#\/?/, "").split("/").filter(Boolean).map(decodeURIComponent);
  const to = p[2];
  if (to && ((AR.lists || []).some(l => l.id === p[1]) || isPeople(p) || isTimeline(p))){
    const h = [...el("view").querySelectorAll(".ar-grp .sec")].find(x => x.textContent === to)
      || [...el("view").querySelectorAll("article[data-name]")].find(x => x.dataset.name === to);
    if (h){ h.scrollIntoView({block: "start", behavior: "instant"}); if (h.dataset.name) h.classList.add("p-here"); }
  }
  const q = el("ffi");
  if (q){ el("ffq").addEventListener("submit", e => e.preventDefault());
    q.addEventListener("input", () => { const t = q.value.trim().toLowerCase(); let shown = 0;
      el("view").querySelectorAll(".f-grp, .p-grp").forEach(g => { let any = 0;
        g.querySelectorAll("li[data-q], article[data-q]").forEach(x => { const ok = !t || x.dataset.q.includes(t); x.hidden = !ok; any += ok; });
        g.hidden = !any; shown += any; });
      const pp = el("portraits"), none = el("ffnone");
      if (pp) pp.hidden = !!t && !pp.querySelector(".f-grp:not([hidden])");
      if (none) none.hidden = shown > 0; }); }
};
nav = cur => {
  document.body.classList.remove("front", "wide");
  const at = location.hash || "#/", p = at.replace(/^#\/?/, "").split("/").filter(Boolean);
  const here = u => u === at || (u === "#/archive/people" && isPeople(p)) || (u === "#/archive/timeline" && isTimeline(p)) || (u === "#/archive" && /^#\/archive\/\d+/.test(at));
  el("nav").innerHTML = F.nav.map(([t, u]) => `<a href="${esc(u)}"${ext_(u)}${here(u) ? ' aria-current="page"' : ""}>${esc(t)}</a>`).join("");
};
el("brand").textContent = F.brand;
el("foot").innerHTML = `<div class="f-foot"><div>${F.footer.text.map(p => `<p>${esc(p)}</p>`).join("")}<p>${esc(AR.credit)}</p></div><ul>${F.footer.links.map(l => `<li>${a_(l)}</li>`).join("")}</ul></div>`;
route();
})();
"""
