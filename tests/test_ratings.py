"""Self-checks for our own club ratings and the club-name fixes. They use made-up games only and need no internet.
Run:  python3 -m unittest discover -s tests -v     (from the main folder)"""
import math, os, random, sys, tempfile, unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import update as U


def pois(r, lam):
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= r.random()
        if p <= L:
            return k
        k += 1


def league_games(names, strength, seed, rounds=4):
    """Pretend league as (date, home, away, home goals, away goals). strength[team] is the real strength, in goals."""
    r = random.Random(seed)
    d, out = datetime(2026, 8, 1), []
    for _ in range(rounds):
        for h in names:
            for a in names:
                if h != a:
                    d += timedelta(hours=8)
                    gap = strength[h] - strength[a]
                    out.append((d.strftime('%Y-%m-%d'), h, a, pois(r, max(0.2, 1.35 + 0.6 * gap)), pois(r, max(0.2, 1.05 - 0.6 * gap))))
    return out


def make_built():
    names = ['T%d' % i for i in range(8)]
    strength = {t: (i - 3.5) / 7 * 1.6 for i, t in enumerate(names)}      # T7 is the strongest, T0 the weakest
    return {'E0': {'games': league_games(names, strength, 3), 'names': names,
                   'lg': {'hw': 0.45, 'dw': 0.26, 'h1share': 0.44, 'g_team': 1.3}}}


class RatingMaths(unittest.TestCase):
    def test_winner_gains_exactly_what_loser_loses(self):
        R = U.rating_run([('2026-09-01', 'E0:A', 'E0:B', 2, 0)], 60.0)
        start = U.RATING_START['E0']
        self.assertGreater(R['E0:A']['elo'], start)
        self.assertLess(R['E0:B']['elo'], start)
        self.assertAlmostEqual(R['E0:A']['elo'] + R['E0:B']['elo'], 2 * start, places=6)

    def test_bigger_win_moves_a_rating_more(self):
        small = U.rating_run([('2026-09-01', 'E0:A', 'E0:B', 1, 0)], 60.0)['E0:A']['elo']
        big = U.rating_run([('2026-09-01', 'E0:A', 'E0:B', 4, 0)], 60.0)['E0:A']['elo']
        self.assertGreater(big, small)

    def test_unlisted_club_starts_low_and_counts_its_games(self):
        R = U.rating_run([('2026-09-01', 'XYZ:A', 'E0:B', 0, 0), ('2026-09-08', 'XYZ:A', 'E0:C', 1, 1)], 60.0)
        self.assertEqual(R['XYZ:A']['n'], 2)
        self.assertLess(R['XYZ:A']['elo'], U.RATING_START['E0'])

    def test_stronger_team_ends_up_rated_higher(self):
        built = make_built()
        R = U.rating_run(U.rating_games(built, None), 60.0)
        self.assertGreater(R['E0:T7']['elo'], R['E0:T0']['elo'] + 100)
        order = sorted(R, key=lambda k: R[k]['elo'])
        self.assertIn(order[0], ('E0:T0', 'E0:T1', 'E0:T2'))
        self.assertIn(order[-1], ('E0:T5', 'E0:T6', 'E0:T7'))


class Linking(unittest.TestCase):
    def test_espn_names_link_to_league_clubs_and_other_competitions_are_skipped(self):
        built = {'E0': {'games': [], 'names': ['Man United', 'Arsenal']}, 'SP1': {'games': [], 'names': ['Real Madrid']}}
        arch = {'games': {'a': ['UEL', '2026-11-01', 'Manchester United', 'Real Madrid', 1, 0, 0, 0],
                          'b': ['MLS', '2026-11-02', 'Team X', 'Team Y', 1, 0, 0, 0],
                          'c': ['FAC', '2026-11-03', 'Some Village FC', 'Arsenal', 0, 3, 0, 1]}}
        g = U.rating_games(built, arch)
        self.assertIn(('2026-11-01', 'E0:Man United', 'SP1:Real Madrid', 1, 0), g)
        self.assertEqual(len(g), 2)                                    # the MLS game is not used
        self.assertTrue(any(x[1] == 'FAC:Some Village FC' and x[2] == 'E0:Arsenal' for x in g))   # an unknown club keeps its own key

    def test_espn_spellings_link_to_football_data_names(self):
        cases = [('Amed SFK', ['Amedspor', 'Goztep'], 'Amedspor'), ('FC Cologne', ['FC Koln', 'Mainz'], 'FC Koln'),
                 ('Sporting CP', ['Sp Lisbon', 'Benfica', 'Sp Braga'], 'Sp Lisbon'), ('KAA Gent', ['Gent', 'Anderlecht'], 'Gent'),
                 ('AEK Athens', ['AEK', 'Aris'], 'AEK'), ('York City', ['York', 'Oldham'], 'York'),
                 ('Real Sociedad II', ['Sociedad B', 'Cordoba'], 'Sociedad B'), ('Istanbul Basaksehir', ['Buyuksehyr', 'Goztep'], 'Buyuksehyr')]
        for name, cands, want in cases:
            self.assertEqual(U.espn_name({'displayName': name}, cands), want, name)

    def test_a_club_that_already_matched_still_matches_itself(self):
        for name, cands in (('Arsenal', ['Arsenal', 'Aston Villa']), ('Goztepe', ['Goztep', 'Konyaspor']), ('Cordoba', ['Cordoba', 'Eldense'])):
            self.assertIn(U.espn_name({'displayName': name}, cands), cands)


class AddingChances(unittest.TestCase):
    def run_it(self, fixtures, arch=None):
        built = make_built()
        teams = {k: {'name': k.split(':', 1)[1]} for f in fixtures for k in (f['home'], f['away'])}
        leagues = {'FAC': {'comp': 'europe'}, 'E0': {'comp': 'europe'}, 'JPN': {'comp': 'other'}}
        old = U.DATA_DIR
        with tempfile.TemporaryDirectory() as d:
            U.DATA_DIR = d
            try:
                res = U.add_own_rating_models(fixtures, teams, leagues, built, arch)
                saved = os.path.exists(os.path.join(d, U.RATING_FILE))
            finally:
                U.DATA_DIR = old
        return res, teams, saved

    def test_games_without_chances_get_them_and_others_are_left_alone(self):
        keep = {'basis': 'stats', 'p1x2': [0.4, 0.3, 0.3]}
        fixtures = [{'league': 'FAC', 'home': 'E0:T7', 'away': 'E0:T0', 'model': None},
                    {'league': 'FAC', 'home': 'E0:T7', 'away': 'FAC:Village', 'model': None},        # unknown small club
                    {'league': 'E0', 'home': 'E0:T1', 'away': 'E0:T2', 'model': keep},              # already has chances
                    {'league': 'E0', 'home': 'E0:T6', 'away': 'E0:T1', 'model': None},              # a league game that lacked chances
                    {'league': 'JPN', 'home': 'JPN:A', 'away': 'JPN:B', 'model': None}]             # not Europe: not ours to fill
        res, teams, saved = self.run_it(fixtures)
        done, tried, n_games, n_clubs, missing = res
        m0 = fixtures[0]['model']
        self.assertIsNotNone(m0)
        self.assertTrue(m0['p1x2'][0] > m0['p1x2'][2])                  # the strong home team is the favourite
        self.assertAlmostEqual(sum(m0['p1x2']), 1.0, places=3)
        self.assertEqual(m0['ratingSrc'], 'own')
        self.assertIsNone(fixtures[1]['model'])                         # we never invent a rating for a club we know nothing about
        self.assertIs(fixtures[2]['model'], keep)
        self.assertIsNotNone(fixtures[3]['model'])
        self.assertIsNone(fixtures[4]['model'])
        self.assertEqual((done, tried), (2, 3))
        self.assertIn('Village', ' '.join(missing))
        self.assertTrue(saved)
        self.assertIn('elo', teams['E0:T7'])

    def test_a_club_with_too_few_games_gets_no_chances(self):
        arch = {'games': {'g%d' % i: ['FAC', '2026-11-%02d' % (i + 1), 'Village', 'Arsenal', 0, 1, 0, 0] for i in range(2)}}   # only 2 games
        fixtures = [{'league': 'FAC', 'home': 'E0:T7', 'away': 'FAC:Village', 'model': None}]
        res, _, _ = self.run_it(fixtures, arch)
        self.assertIsNone(fixtures[0]['model'])

    def test_too_little_history_stops_cleanly(self):
        with self.assertRaises(RuntimeError):
            U.add_own_rating_models([], {}, {}, {'E0': {'games': [('2026-09-01', 'A', 'B', 1, 0)], 'names': ['A', 'B'], 'lg': {'hw': .4, 'dw': .3, 'h1share': .44}}}, None)


if __name__ == '__main__':
    unittest.main()
