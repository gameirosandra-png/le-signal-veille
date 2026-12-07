import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import editorial


def edition():
    return {'articles': [{
        'id': 'egress', 'titre': 'Egress Firewall', 'resume': 'Résumé', 'limites': 'Bêta privée.',
        'source': 'https://vercel.com/security/egress-firewall',
        'sourcesComplementaires': ['https://vercel.com/changelog/vercel-egress-firewall-is-available-in-private-beta'],
    }]}


class EditorialSourceTests(unittest.TestCase):
    def test_unopened_secondary_source_is_dropped_not_blocking(self):
        draft = edition()
        checked = {editorial.canonical(draft['articles'][0]['source'])}
        self.assertEqual(len(editorial.unchecked_sources(draft, checked)), 1)
        editorial.drop_unchecked_secondary(draft, checked)
        editorial.require_sources(draft, checked)
        self.assertEqual(draft['articles'][0]['sourcesComplementaires'], [])
        self.assertIn('sans source complémentaire indépendante', draft['articles'][0]['limites'])

    def test_unopened_main_source_still_refuses(self):
        draft = edition()
        checked = {editorial.canonical(draft['articles'][0]['sourcesComplementaires'][0])}
        editorial.drop_unchecked_secondary(draft, checked)
        with self.assertRaises(ValueError):
            editorial.require_sources(draft, checked)

    def test_missing_urls_are_grouped_by_article(self):
        draft = edition()
        missing = editorial.unchecked_sources(draft, set())
        grouped = editorial.missing_by_article(draft, missing)
        self.assertEqual(grouped[0]['id'], 'egress')
        self.assertEqual(len(grouped[0]['urls']), 2)


if __name__ == '__main__':
    unittest.main()
