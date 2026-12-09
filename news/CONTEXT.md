# AI News — Feed Catalog (`news/feeds.json`)

Source of truth for the **AI News** applet's news sources on iOS + macOS.

## Why this lives here (not in the app binary)

The feed list used to be a hardcoded `allSources` array in Swift (`AINews/AINewsStore.swift`). That meant every feed fix (a dead Reuters URL, a new source) required a full App Store review cycle. This file is fetched at runtime by `NewsFeedCatalogService` from
`https://raw.githubusercontent.com/LawrenceNorman/mchatai-source/main/news/feeds.json`
(no auth, ~1-day TTL cache, bundled offline fallback), so **adding/removing a feed is a zero-rebuild git PR** — see CLAUDE.md RULE #1.

## Adding a feed (humans)

1. Append a source object to `sources[]`. Required fields (all must be present — the app's `RSSFeedSource` decoder requires them): `id`, `name`, `country`, `language`, `rssURL`, `category`, `latitude`, `longitude`, `icon`.
2. `id` is a stable slug — never reuse or renumber.
3. Pick a `category` from `mix.json` → `categories`: `General, World, Tech, Sports, Business, Health, Science, Entertainment, Local, Videos, Opinion`. (`All` is a virtual "show everything" tab, not a source category.) **Never put a city outlet in this file**: shipped builds would show it to every reader in the world. City outlets go in `cities/<id>.json`.
   Optional: `publisher` (the mixer caps stories per publisher; BBC World and BBC Sport are one publisher), `defaultFollowed: false` (followable in Sources, but in no one's feed until they follow it: Opinion, state media, niche), `perspective` (Opinion only: `left | right | center | libertarian`), `maxAgeDays` (how stale the newest story may be before the check fails; default 7).
4. Set `kind` if it isn't a plain RSS feed (see below). Omit `kind` for standard RSS/Atom.
5. Bump `version` and update `lastUpdated`.
6. **Mind the order.** Shipped builds (before Phase NR) read the FIRST 12 matching sources of a tab, newest first, so file order is their whole mix: the first 12 English sources span six or more sections (one BBC at most), and each section lists its best feeds first. Never put a `defaultFollowed: false` source in the first 12 English: shipped builds ignore that field.
7. Check before committing: `python3 news/validate_news.py` (shape, order rules; also run by `news/_tests`), `python3 news/validate_news.py --live [ids…]` (fetches: HTTP 200, parses, a story within `maxAgeDays`, prints the feed's own title so a wrong YouTube channel id shows), and `--replay` (what shipped builds show today).
8. Verify the URL is live before committing: `curl -sIL <url>` should be `200`, and the body should be RSS/Atom XML. The parser (`RSSFeedParser.swift`) handles both RSS `<item>` and Atom `<entry>`, plus `media:thumbnail`/`enclosure` images.

## `kind` values

| kind | meaning | URL handling |
|---|---|---|
| *(omitted)* / `rss` | standard RSS/Atom feed | used verbatim |
| `youtube` | official per-channel YouTube feed (`.../feeds/videos.xml?channel_id=UC…`) — Atom, no auth, stable | verbatim; UI may badge as video |
| `gnews-topic` | Google News topic section | placeholders resolved on-device |
| `gnews-local` | Google News local/search headlines | placeholders resolved on-device |
| `reddit` | subreddit `.rss` feed — **rate-limit-prone** (HTTP 429 by IP); treated as `flaky`, not `dead` | verbatim |
| `podcast` | a podcast's RSS; episodes open in the Podcasts applet (Phase NR) | verbatim |
| `newsletter` | a newsletter or blog's RSS (Substack `/feed`, Ghost `/rss/`); low volume, so `maxAgeDays` 14–30 | verbatim |
| `bluesky` / `mastodon` | a person's posts: `https://bsky.app/profile/<handle>/rss`, `https://<server>/@<user>.rss`. Added by readers from Add a feed; the catalog does not pick people | verbatim |

Agent sources: English `rss`/`gnews-*` feeds here are also the iPhone agent's search sources (`sources/_kinds.json` → `newsFeeds`, compiled into `personas/_index.json` by `verbs/build_index.py`); `defaultFollowed: false` feeds are left out.

## URL placeholders (resolved on the device, per-user)

`rssURL` may contain these tokens; `NewsFeedCatalogService.resolvedURL(for:)` substitutes them from the user's `Locale` (and, for `gnews-local`, an optional user-set locality):

| token | resolves to | example |
|---|---|---|
| `{HL}` | host language | `en-US` |
| `{GL}` | geo / country | `US` |
| `{CEID}` | `country:LANG` | `US:EN` |
| `{QUERY}` | user locality (city) if set, else localized country name | `Seattle` / `United States` |

> Pass 1 localizes Google News by **region** (English-language). Per-language localization and CoreLocation-based city detection for `{QUERY}` are documented follow-ups; today `{QUERY}` reads an optional user-set city from app settings, else falls back to the country.

## Health metadata (cron-written — the app ignores unknown keys)

The weekly `news-feeds-sync` Cloud Function (mchataiweb) HTTP-checks every feed and stamps, per source: `healthStatus` (`ok` | `flaky` | `dead`), `lastChecked`, `lastHttpStatus`, `newestItemAgeHours`. The app **skips** any source marked `healthStatus: "dead"`. `reddit` sources are never marked `dead` on a lone 429 (rate-limit, not death). Humans curate additions; the cron maintains health and auto-prunes rot (it would have caught the dead Reuters feeds this migration removed).

## The other files (Phase NR, 2026-12-08)

| file | what | read by |
|---|---|---|
| `mix.json` | the tab list, how many sources a tab reads (`fetch`), and how stories are ordered (`rank`: per-publisher and per-section caps per window, home-country and city boost, max age) and deduplicated (`dedupe`) | `NewsMixer` (iOS, macOS, Android) |
| `cities/_index.json` + `cities/<id>.json` | city packs: a reader whose Local city matches `names` (or whose saved coordinates fall within `radiusKm`) gets that pack's outlets in Local, and its teams in Sports | `NewsCityPackService` |
| `topics.json` | topic chips matched on the device by keywords: one in the title, or two different ones in the summary. `mode: hybrid` would add Apple sentence embeddings against `examples`; measured too weak, so every topic ships `keywords`. Measure any keyword edit with `_tests/topic_eval/` (`collect.py` samples headlines, `labeled.json` holds 344 hand-labeled titles, `eval.swift` scores them) | `NewsTopicMatcher` |

Nothing a reader follows, mutes or adds is stored here: that stays on their devices (iCloud key-value sync).

## Change log

- **2026-12-08 (v2, Phase NW):** 157 → 219 sources: national outlets for the countries of 50M+ people the map left empty, plus a few large gaps (Mexico, Indonesia, Pakistan, Nigeria, Ethiopia, Egypt, the Philippines, Vietnam, Iran, Turkey, Thailand, Tanzania, South Africa, Italy, Myanmar, Colombia, Sudan, Uganda, Algeria, Argentina, Iraq, Ukraine, Poland, Saudi Arabia, Israel, South Korea, Russia, Brazil, Japan, Canada, Australia, DR Congo, Bangladesh, China). Usually one English feed (`World`) and one in the country's own language (`General`); all 62 fetched live. Appended at the end of the file so every tab's first 12 are unchanged for shipped builds. Exiled newsrooms (The Moscow Times, Meduza, IranWire, BBC Persian) are pinned on the country they cover, not where they work from, so browsing a region on the map finds them. China's only English feed is Sixth Tone, state-owned, so it and China News, Antara and the Tehran Times are `stateMedia` and off by default. No English feed found for Bangladesh, Algeria or DR Congo (their own-language feeds are in). Korea Herald and the Daily Monitor date stories hours ahead; the mixer counts a future date as now. Stratechery's country is now Taiwan, where its pin already was (the Mac map opens on the reader's country, and one US-labeled pin in Taipei stretched that view across the Pacific).
- **2026-12-08 (v2, Phase NR):** 62 → 157 sources. Added US national (AP and Reuters through Google News site search, since both block direct feeds; PBS, CBS, NBC, ABC, Axios, Politico, The Hill, ProPublica), per-league sports, tech and independent blogs, business, health, science, entertainment, US video channels, podcasts, and an off-by-default Opinion section (three left, three right, one libertarian, two newsletters). Reordered so shipped builds' All tab spans 8 sections (it was BBC/CBC/tech only). WSJ and NHK moved to their current feed addresses (the old ones had been stale for 680 and 122 days while still answering 200). Local search limited to the last two days (`when:2d`; it reached back 77 hours). RT kept from Android's list as off by default, marked state media. New: `mix.json`, `topics.json`, `cities/`, `validate_news.py`, `_tests/`. Topic chips ship keyword-only: on 344 labeled headlines Apple's sentence embedding found at most 12 more correct stories than keywords at 85% precision, while the reworked keyword lists hold 85–100% precision per topic (climate 83% on 6 stories) at 67–100% recall. Polysemous keywords were dropped (launch, season, director, trailer, tour, storm, galaxy, playoff, steam, rebounds).

- **2026-07-01 (v1):** Initial migration out of Swift. Removed dead feeds (Reuters world/business/health → 404; `search.cnbc.com` → 503; Korea Herald → non-XML). Added new kinds: 8 `youtube` news channels, 7 `gnews-topic` (localizing), 1 `gnews-local`, 2 `reddit`. All 62 sources health-verified live at authoring time.
