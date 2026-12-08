#!/usr/bin/env python3
"""Samples today's headlines from the AI News catalog for the topic eval (Phase NR.5).

Takes the newest few stories from every feed a reader follows by default
(English, not YouTube) and one from each city-pack feed, so each section
and topic gets some, and writes them as JSON:
  [{"id", "source", "section", "title", "summary"}]

Label the snapshot by hand (see labeled.json for the shape), then run
eval.swift against it. Summaries are for local checks only: labeled.json
in the repo keeps titles alone.

  python3 collect.py --out /tmp/headlines.json [--per-feed 3] [--per-city-feed 1]
"""
import argparse, concurrent.futures as cf, html, json, random, re, sys, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

NEWS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(NEWS))
from validate_news import UA, city_packs, load, resolve, when  # noqa: E402


def stories(url, timeout=15):
    """→ [(date, title, summary)] newest first; [] on any failure."""
    try:
        req = urllib.request.Request(resolve(url), headers={'User-Agent': UA, 'Accept': '*/*'})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            root = ET.fromstring(resp.read())
    except Exception:
        return []
    out = []
    for el in root.iter():
        if el.tag.split('}')[-1] not in ('item', 'entry'):
            continue
        title = summary = date = None
        for c in el:
            t = c.tag.split('}')[-1]
            if t == 'title' and title is None:
                title = (c.text or '').strip()
            elif t in ('description', 'summary', 'content') and summary is None:
                summary = c.text or ''
            elif t in ('pubDate', 'published', 'updated', 'date') and date is None:
                date = when(c.text)
        if title:
            text = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', html.unescape(summary or ''))).strip()
            out.append((date, html.unescape(title), text[:200]))
    out.sort(key=lambda s: s[0].timestamp() if s[0] else 0, reverse=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--per-feed', type=int, default=3)
    ap.add_argument('--per-city-feed', type=int, default=1)
    ap.add_argument('--seed', type=int, default=8)
    args = ap.parse_args()

    feeds = [(s, args.per_feed) for s in load('feeds.json')['sources']
             if s.get('language', 'en') == 'en' and s.get('defaultFollowed', True) is not False
             and s.get('kind') != 'youtube' and s['category'] != 'Local']
    for pack in city_packs().values():
        feeds += [(s, args.per_city_feed) for s in pack['sources'] if s.get('defaultFollowed', True) is not False]

    rows, seen = [], set()
    with cf.ThreadPoolExecutor(8) as pool:
        for (src, n), got in zip(feeds, pool.map(lambda f: stories(f[0]['rssURL']), feeds)):
            for _, title, summary in got[:n]:
                key = re.sub(r'\W+', ' ', title.lower()).strip()
                if key in seen:
                    continue
                seen.add(key)
                rows.append({'source': src['id'], 'section': src['category'], 'title': title, 'summary': summary})
    random.Random(args.seed).shuffle(rows)
    for i, r in enumerate(rows, 1):
        r['id'] = f'h{i:03d}'
    Path(args.out).write_text(json.dumps(rows, indent=1, ensure_ascii=False) + '\n')
    print(f'{len(rows)} headlines from {len(feeds)} feeds → {args.out}')


if __name__ == '__main__':
    main()
