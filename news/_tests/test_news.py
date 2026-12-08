import copy, json, sys, unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import validate_news as v  # noqa: E402

FEEDS = v.load('feeds.json')
MIX = v.load('mix.json')


def source(sid):
    return copy.deepcopy(next(s for s in FEEDS['sources'] if s['id'] == sid))


class NewsContentTests(unittest.TestCase):
    def test_content_is_valid(self):
        self.assertEqual(v.problems(), [])

    def test_shipped_all_tab_is_spread_across_sections(self):
        """Shipped builds read the first 12 English sources for All: that order is their whole mix."""
        first = [s for s in FEEDS['sources'] if s['language'] == 'en'][:12]
        self.assertGreaterEqual(len({s['category'] for s in first}), 6)
        self.assertLessEqual(sum(1 for s in first if s['publisher'] == 'BBC'), 1)
        self.assertIn('gnews-local', [s['id'] for s in first])

    def test_every_source_decodes_in_shipped_builds(self):
        for s in FEEDS['sources']:
            for key in v.REQUIRED:
                self.assertIn(key, s, s['id'])

    def test_opinion_is_off_by_default_and_labelled(self):
        opinion = [s for s in FEEDS['sources'] if s['category'] == 'Opinion']
        self.assertGreaterEqual(len({s['perspective'] for s in opinion}), 2)
        self.assertTrue(all(s.get('defaultFollowed') is False for s in opinion))

    def test_a_city_outlet_in_the_national_catalog_is_refused(self):
        bad = source('npr'); bad['id'] = 'some-city-paper'; bad['category'] = 'Local'
        self.assertTrue(any('belongs in news/cities' in p for p in v.source_problems(bad, 'feeds.json', set(MIX['categories']), set())))

    def test_cleartext_feed_is_refused(self):
        bad = source('npr'); bad['rssURL'] = 'http://feeds.npr.org/1001/rss.xml'
        self.assertTrue(any('https' in p for p in v.source_problems(bad, 'feeds.json', set(MIX['categories']), set())))

    def test_seattle_pack_has_the_teams(self):
        pack = v.city_packs()['seattle']
        names = ' '.join(s['name'] for s in pack['sources'])
        for team in ('Seahawks', 'Mariners', 'Kraken', 'Sounders', 'Storm', 'Reign', 'Huskies'):
            self.assertIn(team, names)
        index = v.load('cities/_index.json')
        self.assertIn('Seattle', index['cities'][0]['names'])

    def test_off_by_default_feeds_are_not_agent_sources(self):
        sys.path.insert(0, str(HERE.parent.parent / 'sources'))
        import validate_sources as sv
        ids = {s['id'] for s in sv.news_sources(sv.load_kinds())}
        self.assertNotIn('news-rt', ids)
        self.assertNotIn('news-national-review', ids)
        self.assertIn('news-ap', ids)


if __name__ == '__main__':
    unittest.main()
