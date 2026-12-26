"""Self-checks for the referee lookup and the club-name matching. They use made-up data only and need no internet.
Run:  python3 -m unittest discover -s tests -v     (from the main folder)"""
import json, math, os, random, sys, unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import update as U


class Referee(unittest.TestCase):
    def test_only_the_main_referee_is_taken(self):
        j = {'gameInfo': {'officials': [
            {'fullName': 'Gary Beswick', 'position': {'displayName': 'Assistant Referee'}},
            {'fullName': 'Michael Oliver', 'position': {'displayName': 'Referee'}},
            {'fullName': 'Chris Kavanagh', 'position': {'displayName': 'Video Assistant Referee'}},
            {'fullName': 'Anthony Taylor', 'position': {'displayName': 'Fourth Official'}}]}}
        self.assertEqual(U.espn_referee(j), 'Michael Oliver')

    def test_no_guessing_when_the_role_is_missing(self):
        self.assertIsNone(U.espn_referee({'gameInfo': {'officials': [{'fullName': 'Someone', 'order': 1}]}}))
        self.assertIsNone(U.espn_referee({'gameInfo': {}}))
        self.assertIsNone(U.espn_referee({}))

    def test_full_names_find_the_football_data_spelling(self):
        refs = {'M Oliver': 1, 'A Taylor': 1, 'M Salisbury': 1, 'A Mateu Lahoz': 1, 'C Turpin': 1}
        self.assertEqual(U.ref_match('Michael Oliver', refs), 'M Oliver')
        self.assertEqual(U.ref_match('Antonio Miguel Mateu Lahoz', refs), 'A Mateu Lahoz')
        self.assertEqual(U.ref_match('Clement Turpin', refs), 'C Turpin')
        self.assertIsNone(U.ref_match('Mike Dean', refs))              # not in the list
        self.assertIsNone(U.ref_match('Oliver', refs))                 # one word is not enough to be sure

    def test_two_referees_that_fit_means_no_match(self):
        self.assertEqual(U.ref_match('Michael Smith', {'M Smith': 1, 'Martin Smith': 1}), 'M Smith')     # Martin is a different first name
        self.assertIsNone(U.ref_match('Michael Smith', {'M Smith': 1, 'M. Smith': 1}))                    # two entries fit equally well: do not guess

    def test_a_strict_or_lenient_referee_moves_the_cards_chances_and_nothing_else(self):
        r = random.Random(4)
        T = ['T%d' % i for i in range(12)]

        def pois(lam):
            L, k, p = math.exp(-lam), 0, 1.0
            while True:
                p *= r.random()
                if p <= L:
                    return k
                k += 1
        ms, d = [], datetime(2025, 8, 1)
        for _ in range(3):
            for h in T:
                for a in T:
                    if h != a:
                        d += timedelta(hours=9)
                        ms.append(dict(h=h, a=a, hg=pois(1.5), ag=pois(1.2), hhg=pois(.6), hag=pois(.5), hc=pois(5.5), ac=pois(4.5), hy=pois(1.8), ay=pois(2.0),
                                       hr=int(r.random() < .05), ar=int(r.random() < .05), hst=pois(5), ast=pois(4), d=d, ref=None))
        lg = U.league_avgs(ms)
        prof = {t: U.profile(sorted([m for m in ms if t in (m['h'], m['a'])], key=lambda m: m['d'], reverse=True)[:16], t) for t in T}
        base = U.predict(prof['T1'], prof['T2'], lg)
        built = {'E0': {'refs': {'M Oliver': {'n': 30, 'avg': lg['tk'] * 1.5}, 'A Taylor': {'n': 30, 'avg': lg['tk'] * 0.7}}, 'profiles': prof, 'lg': lg}}

        def fixture():
            return {'league': 'E0', 'home': 'E0:T1', 'away': 'E0:T2', 'model': json.loads(json.dumps(base)), 'ref': None}
        hi, lo, unk = fixture(), fixture(), fixture()
        self.assertTrue(U.apply_referee(hi, 'Michael Oliver', built))
        self.assertTrue(U.apply_referee(lo, 'Andre Taylor', built))
        self.assertFalse(U.apply_referee(unk, 'Jose Unknown', built))
        self.assertGreater(hi['model']['cards']['exp'], base['cards']['exp'])
        self.assertLess(lo['model']['cards']['exp'], base['cards']['exp'])
        self.assertEqual(unk['model']['cards']['exp'], base['cards']['exp'])
        self.assertEqual(unk['ref'], {'name': 'Jose Unknown'})
        self.assertEqual(hi['model']['p1x2'], base['p1x2'])             # the win, draw and loss chances do not move
        self.assertEqual(hi['ref']['n'], 30)


class ClubNames(unittest.TestCase):
    def test_spellings_added_in_dec_2026_link(self):
        for name, cands, want in (('FC Cologne', ['FC Koln', 'Mainz'], 'FC Koln'), ('Sporting CP', ['Sp Lisbon', 'Benfica'], 'Sp Lisbon'),
                                  ('KAA Gent', ['Gent', 'Anderlecht'], 'Gent')):
            self.assertEqual(U.espn_name({'displayName': name}, cands), want)

    def test_the_loose_last_resort_finds_a_club_inside_one_league(self):
        self.assertIsNone(U.espn_name({'displayName': 'KRC Genk'}, ['Genk', 'Gent']))             # the strict matcher cannot
        self.assertEqual(U.espn_name({'displayName': 'KRC Genk'}, ['Genk', 'Gent'], True), 'Genk')

    def test_the_loose_last_resort_never_picks_between_two_clubs(self):
        self.assertIsNone(U.espn_name({'displayName': 'Real'}, ['Real Union', 'Real Sporting'], True))

    def test_the_loose_last_resort_never_invents_a_club(self):
        self.assertIsNone(U.espn_name({'displayName': 'Dinamo Tbilisi'}, ['Gent', 'Genk', 'Anderlecht'], True))

    def test_your_own_alias_file_is_read(self):
        # data/aliases.json is read when the program starts; here we check the same rule by hand
        U.ALIAS_N[U.norm('Totally Different Name')] = 'Gent'
        try:
            self.assertEqual(U.espn_name({'displayName': 'Totally Different Name'}, ['Gent', 'Genk']), 'Gent')
        finally:
            del U.ALIAS_N[U.norm('Totally Different Name')]


if __name__ == '__main__':
    unittest.main()
