#!/usr/bin/env python3
"""Checks the AI News content: feeds.json, mix.json, topics.json and cities/*.json (Phase NR, 2026-12-08).

    python3 news/validate_news.py                 # offline: shape of every file (the test suite runs this)
    python3 news/validate_news.py --live [ids…]   # fetch feeds: HTTP 200, parses, fresh story, feed title
    python3 news/validate_news.py --live --cities # the same for the city packs
    python3 news/validate_news.py --replay        # what shipped apps (first 12 sources, newest first) show today

Shipped apps (iOS 2.11 / Mac 1.07 and older) decode every source with the nine REQUIRED fields below and read
the FIRST 12 matching sources in file order for a tab. So file order is the default mix for every shipped user:
keep the first 12 English sources spread across sections, and keep each section's best feeds at its top.

Public repo: nothing personal. A person's own feeds stay on their device (AI News → Sources → Add a feed).
"""
import argparse, collections, concurrent.futures as cf, json, re, sys, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUIRED = ('id', 'name', 'country', 'language', 'rssURL', 'category', 'latitude', 'longitude', 'icon')
SHIPPED_CATEGORIES = {'General', 'World', 'Tech', 'Sports', 'Business', 'Health', 'Science', 'Entertainment', 'Local', 'Videos'}
KINDS = {'rss', 'youtube', 'gnews-topic', 'gnews-local', 'reddit', 'bluesky', 'mastodon', 'podcast', 'newsletter'}
PERSPECTIVES = {'left', 'right', 'center', 'libertarian'}
PLACEHOLDERS = {'HL', 'GL', 'CEID', 'QUERY'}
ID = re.compile(r'^[a-z0-9][a-z0-9-]{1,40}$')
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 '
      '(KHTML, like Gecko) Version/17.0 Safari/605.1.15')


def load(name):
    return json.loads((HERE / name).read_text())


def city_packs():
    return {p.stem: json.loads(p.read_text()) for p in sorted((HERE / 'cities').glob('*.json')) if not p.name.startswith('_')}


# ── Offline shape checks ─────────────────────────────────────────────────────

def source_problems(src, where, categories, seen):
    found = []
    sid = src.get('id', '?')
    for key in REQUIRED:
        if key not in src:
            found.append(f'{where} {sid}: missing required `{key}` (shipped apps drop the whole catalog without it)')
    if not ID.match(str(sid)):
        found.append(f'{where} {sid}: id must be a lowercase slug')
    if sid in seen:
        found.append(f'{where} {sid}: duplicate id')
    seen.add(sid)
    if src.get('category') not in categories:
        found.append(f'{where} {sid}: category {src.get("category")!r} is not in mix.json categories')
    if src.get('kind', 'rss') not in KINDS:
        found.append(f'{where} {sid}: unknown kind {src.get("kind")!r}')
    for token in re.findall(r'\{([A-Z]+)\}', src.get('rssURL', '')):
        if token not in PLACEHOLDERS:
            found.append(f'{where} {sid}: unknown placeholder {{{token}}}')
    if not str(src.get('rssURL', '')).startswith('https://'):
        found.append(f'{where} {sid}: rssURL must be https (cleartext fails in release builds)')
    for key in ('latitude', 'longitude'):
        if key in src and not isinstance(src[key], (int, float)):
            found.append(f'{where} {sid}: {key} must be a number')
    if 'defaultFollowed' in src and not isinstance(src['defaultFollowed'], bool):
        found.append(f'{where} {sid}: defaultFollowed must be true or false')
    if src.get('perspective') and src['perspective'] not in PERSPECTIVES:
        found.append(f'{where} {sid}: perspective must be one of {sorted(PERSPECTIVES)}')
    if src.get('category') == 'Opinion' and src.get('defaultFollowed', True):
        found.append(f'{where} {sid}: Opinion sources are off by default (defaultFollowed: false)')
    if src.get('category') == 'Local' and where == 'feeds.json' and src.get('kind') != 'gnews-local':
        found.append(f'{where} {sid}: a city outlet belongs in news/cities/, not feeds.json '
                     '(shipped apps would show it to every user in the world)')
    return found


def problems():
    found = []
    mix = load('mix.json')
    categories = set(mix.get('categories', []))
    if not SHIPPED_CATEGORIES <= categories:
        found.append(f'mix.json: categories must keep every shipped category {sorted(SHIPPED_CATEGORIES - categories)}')
    for key in ('fetch', 'rank', 'dedupe'):
        if not isinstance(mix.get(key), dict):
            found.append(f'mix.json: `{key}` must be an object')

    feeds = load('feeds.json')
    seen = set()
    for src in feeds.get('sources', []):
        found += source_problems(src, 'feeds.json', categories, seen)
    english = [s for s in feeds['sources'] if s.get('language') == 'en' and s.get('healthStatus') != 'dead']
    first = english[:12]
    sections = {s['category'] for s in first}
    if len(sections) < 6:
        found.append(f'feeds.json: the first 12 English sources (shipped apps\' All tab) cover only {sorted(sections)}; '
                     'spread them across 6+ sections')
    publishers = collections.Counter(s.get('publisher', s['name']) for s in first)
    if publishers and publishers.most_common(1)[0][1] > 2:
        found.append(f'feeds.json: one publisher holds {publishers.most_common(1)[0]} of the first 12 English sources')
    if any(s.get('defaultFollowed') is False for s in first):
        found.append('feeds.json: an off-by-default source sits in the first 12 English (shipped apps ignore defaultFollowed)')

    index = load('cities/_index.json')
    packs = city_packs()
    for entry in index.get('cities', []):
        cid = entry.get('id')
        if cid not in packs:
            found.append(f'cities/_index.json: {cid} has no cities/{cid}.json')
        if not entry.get('names') or not isinstance(entry.get('center'), dict):
            found.append(f'cities/_index.json {cid}: needs `names` and `center`')
    for cid, pack in packs.items():
        if cid not in {e.get('id') for e in index.get('cities', [])}:
            found.append(f'cities/{cid}.json: not listed in cities/_index.json')
        for src in pack.get('sources', []):
            found += source_problems(src, f'cities/{cid}.json', categories, seen)

    topics = load('topics.json')
    tids = set()
    for topic in topics.get('topics', []):
        tid = topic.get('id', '?')
        if tid in tids:
            found.append(f'topics.json: duplicate topic {tid}')
        tids.add(tid)
        if not topic.get('label') or not topic.get('examples') or not topic.get('keywords'):
            found.append(f'topics.json {tid}: needs label, examples and keywords')
        if any(k != k.lower() for k in topic.get('keywords', [])):
            found.append(f'topics.json {tid}: keywords are lowercase')
    return found


# ── Live checks ──────────────────────────────────────────────────────────────

def resolve(url, city='Seattle'):
    return (url.replace('{HL}', 'en-US').replace('{GL}', 'US').replace('{CEID}', 'US:EN')
               .replace('{QUERY}', urllib.parse.quote(city)))


def when(text):
    if not text:
        return None
    text = text.strip()
    try:
        d = parsedate_to_datetime(text)
    except Exception:
        try:
            d = datetime.fromisoformat(text.replace('Z', '+00:00'))
        except Exception:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def read_feed(url, timeout=15):
    """→ (status, feed title, [(date, title)], error)."""
    try:
        req = urllib.request.Request(resolve(url), headers={'User-Agent': UA, 'Accept': '*/*'})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status, raw = resp.status, resp.read()
        root = ET.fromstring(raw)
    except urllib.error.HTTPError as e:
        return e.code, None, [], f'HTTP {e.code}'
    except Exception as e:
        return 0, None, [], f'{type(e).__name__}: {str(e)[:70]}'
    feed_title, items = None, []
    for el in root.iter():
        tag = el.tag.split('}')[-1]
        if tag == 'title' and feed_title is None:
            feed_title = (el.text or '').strip()
        if tag not in ('item', 'entry'):
            continue
        title, date = None, None
        for c in el:
            t = c.tag.split('}')[-1]
            if t == 'title' and title is None:
                title = (c.text or '').strip()
            if t in ('pubDate', 'published', 'updated', 'date') and date is None:
                date = when(c.text)
        items.append((date, title))
    return status, feed_title, items, None


def live(sources, max_age_days=7, quiet=False):
    """Fetch every source; → {id: verdict dict}. A pass is HTTP 200, 3+ stories, newest within max_age_days."""
    now = datetime.now(timezone.utc)
    out = {}

    def check(src):
        status, title, items, err = read_feed(src['rssURL'])
        dated = [d for d, _ in items if d]
        age_h = round((now - max(dated)).total_seconds() / 3600, 1) if dated else None
        limit = src.get('maxAgeDays', max_age_days)
        ok = err is None and len(items) >= 3 and (age_h is None or age_h <= limit * 24)
        why = err or ('few stories' if len(items) < 3 else ('stale' if not ok else ''))
        return src['id'], dict(ok=ok, status=status, title=title, items=len(items), newest_hours=age_h, why=why)

    with cf.ThreadPoolExecutor(12) as ex:
        for sid, verdict in ex.map(check, sources):
            out[sid] = verdict
            if not quiet:
                mark = 'PASS' if verdict['ok'] else 'FAIL'
                print(f"{mark} {sid:24} {verdict['status']:>3} items={verdict['items']:>3} "
                      f"newest={verdict['newest_hours']}h  title={verdict['title']!r} {verdict['why']}")
    return out


def replay(feeds, tabs=('All', 'Sports', 'Tech', 'Business', 'Local')):
    """The shipped rule: first 12 matching English sources, 10 stories each, newest first."""
    english = [s for s in feeds['sources'] if s['language'] == 'en' and s.get('healthStatus') != 'dead']
    now = datetime.now(timezone.utc)
    for tab in tabs:
        pool = english if tab == 'All' else [s for s in english if s['category'] == tab]
        rows = []
        with cf.ThreadPoolExecutor(12) as ex:
            for src, (_, _, items, _) in zip(pool[:12], ex.map(lambda s: read_feed(s['rssURL']), pool[:12])):
                rows += [(d or datetime(1970, 1, 1, tzinfo=timezone.utc), src.get('publisher', src['name']), src['category'])
                         for d, _ in items[:10]]
        rows.sort(reverse=True)
        top = rows[:40]
        print(f'\n{tab}: {min(len(pool), 12)} of {len(pool)} sources, top 40 reach back '
              f'{((now - top[-1][0]).total_seconds() / 3600) if top else 0:.1f} h')
        print('  by publisher:', dict(collections.Counter(r[1] for r in top).most_common()))
        if tab == 'All':
            print('  by section:  ', dict(collections.Counter(r[2] for r in top).most_common()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--live', action='store_true')
    ap.add_argument('--cities', action='store_true')
    ap.add_argument('--replay', action='store_true')
    ap.add_argument('--file', help='check sources from another JSON file ({"sources": [...]}) instead')
    ap.add_argument('ids', nargs='*')
    args = ap.parse_args()

    if args.replay:
        replay(load('feeds.json'))
        return 0
    if args.live:
        if args.file:
            sources = json.loads(Path(args.file).read_text())['sources']
        elif args.cities:
            sources = [s for p in city_packs().values() for s in p.get('sources', [])]
        else:
            sources = load('feeds.json')['sources']
        if args.ids:
            sources = [s for s in sources if s['id'] in args.ids]
        verdicts = live(sources)
        failed = [k for k, v in verdicts.items() if not v['ok']]
        print(f'\n{len(verdicts) - len(failed)} pass, {len(failed)} fail' + (f': {failed}' if failed else ''))
        return 0

    found = problems()
    for p in found:
        print('✗', p)
    if not found:
        feeds = load('feeds.json')
        print(f"✓ news content OK: {len(feeds['sources'])} sources, {len(city_packs())} city packs, "
              f"{len(load('topics.json')['topics'])} topics")
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
