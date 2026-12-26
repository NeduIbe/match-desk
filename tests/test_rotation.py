"""Self-checks for the rotation measurement. They use made-up lineups only and need no internet.
Run:  python3 -m unittest discover -s tests -v     (from the main folder)"""
import os, random, sys, tempfile, unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import update as U


def season(rotation_in_cups, seed=5, weeks=24):
    """Pretend season for 8 clubs: a league game every Saturday and a cup game on the Wednesday of every second week.
    T0-T3 also play in Europe once (so they count as 'euro' clubs). In cup games rotation_in_cups core players are replaced."""
    r = random.Random(seed)
    lineups, rot, sched = {}, {}, {}
    start = datetime(2026, 1, 3)                              # a Saturday
    for t in range(8):
        key, core = 'E0:T%d' % t, ['T%dp%d' % (t, i) for i in range(11)]
        sched[key] = []
        if t < 4:
            sched[key].append(('2026-06-20', 'europe'))        # far from every other game
        for w in range(weeks):
            sat = start + timedelta(weeks=w)
            xi = [(('T%ds%d_%d' % (t, w, i)) if r.random() < 0.08 else p) for i, p in enumerate(core)]    # ordinary absences
            lineups['E0_%d_%d' % (t, w)] = {'d': sat.strftime('%Y-%m-%d'), 'h': key, 'a': None, 'H': {'xi': [[p, 'M'] for p in xi]}, 'A': None}
            sched[key].append((sat.strftime('%Y-%m-%d'), 'league'))
            if w % 2 == 0:
                wed = sat - timedelta(days=3)
                cxi = [(('T%dc%d_%d' % (t, w, i)) if r.random() < 0.08 else p) for i, p in enumerate(core)]      # the same ordinary absences as a league game
                for i in r.sample(range(11), rotation_in_cups):                                                  # plus deliberate rotation
                    cxi[i] = 'T%dc%d_%dr' % (t, w, i)
                rot['cup_%d_%d' % (t, w)] = {'d': wed.strftime('%Y-%m-%d'), 'c': 'FAC', 'h': key, 'a': None, 'H': cxi, 'A': None}
                sched[key].append((wed.strftime('%Y-%m-%d'), 'cup'))
    return lineups, rot, sched


def find(out, g, busy, tier):
    for row in out['rows']:
        if row['g'] == g and row['busy'] == busy and row['tier'] == tier:
            return row
    return None


class Measuring(unittest.TestCase):
    def test_real_cup_rotation_is_found_and_called_clear(self):
        out = U.rotation_measure(*season(4))
        cup = find(out, 'cup', None, 'euro')
        self.assertIsNotNone(cup)
        self.assertGreater(cup['diff'], 2.0)
        self.assertGreater(cup['lo'], 0)                       # the whole 95% range is above zero
        self.assertTrue(cup['clear'])
        self.assertGreaterEqual(cup['n'], U.ROT_MIN_N)

    def test_no_rotation_is_never_called_clear(self):
        out = U.rotation_measure(*season(0))
        for row in out['rows']:
            if row['g'] == 'cup':
                self.assertFalse(row['clear'], row)
                self.assertLess(abs(row['diff']), 1.0)

    def test_league_games_next_to_a_cup_game_are_not_blamed_when_nothing_changed(self):
        out = U.rotation_measure(*season(4))
        busy = find(out, 'league', True, 'euro')
        self.assertIsNotNone(busy)
        self.assertFalse(busy['clear'])                        # the Saturday lineups were normal, so no effect may be reported

    def test_a_small_group_is_never_called_clear(self):
        lineups, rot, sched = season(4, weeks=10)              # too few games
        out = U.rotation_measure(lineups, rot, sched)
        for row in out['rows']:
            if row['n'] < U.ROT_MIN_N:
                self.assertFalse(row['clear'], row)

    def test_busy_week_means_another_competition_within_three_days(self):
        out = U.rotation_measure(*season(4))
        self.assertIsNotNone(find(out, 'league', False, 'euro'))      # quiet league weeks exist
        self.assertIsNotNone(find(out, 'league', True, 'euro'))       # busy league weeks exist
        self.assertEqual(out['busyDays'], 3)


class Collecting(unittest.TestCase):
    def test_games_are_found_for_profiled_clubs_and_other_competitions_are_ignored(self):
        built = {'E0': {'names': ['Arsenal', 'Chelsea'], 'games': []}}
        arch = {'games': {'eng.fa|101': ['FAC', '2026-12-01', 'Arsenal', 'Some Village FC', 3, 0, 0, 0],
                          'usa.1|202': ['MLS', '2026-12-02', 'Team X', 'Team Y', 1, 0, 0, 0],
                          'eng.fa|303': ['FAC', '2026-12-03', 'Nobody FC', 'Other FC', 1, 1, 0, 0]}}
        g = U.rotation_games(arch, built, {'E0:Arsenal': {}})
        self.assertEqual([x['id'] for x in g], ['eng.fa_101'])
        self.assertEqual((g[0]['slug'], g[0]['eid'], g[0]['h']), ('eng.fa', '101', 'E0:Arsenal'))

    def test_lineups_are_read_once_and_the_per_run_limit_holds(self):
        built = {'E0': {'names': ['Arsenal'], 'games': []}}
        arch = {'games': {'eng.fa|%d' % i: ['FAC', '2026-12-%02d' % (i % 28 + 1), 'Arsenal', 'Village %d' % i, 1, 0, 0, 0] for i in range(10)}}
        calls = []
        old = (U.fetch, U.parse_lineup, U.DATA_DIR, U.ROT_MAX_NEW, U.LOCAL, U.NOW)
        U.fetch = lambda url, **kw: (calls.append(url) or b'{}')
        U.parse_lineup = lambda j: ({'home': {'xi': [['P%d' % i, 'M'] for i in range(11)]}, 'away': None}, [])
        U.ROT_MAX_NEW, U.LOCAL, U.NOW = 4, True, datetime(2026, 12, 30, tzinfo=U.timezone.utc)
        try:
            with tempfile.TemporaryDirectory() as d:
                U.DATA_DIR = d
                cache, new, fails, n = U.rotation_update(arch, built, {'E0:Arsenal': {}})
                self.assertEqual((new, fails, n, len(calls)), (4, 0, 10, 4))          # capped at 4 for this run
                cache2, new2, _, _ = U.rotation_update(arch, built, {'E0:Arsenal': {}})
                self.assertEqual(new2, 4)                                              # the next 4, not the same ones again
                self.assertEqual(len(cache2), 8)
                self.assertEqual(len(set(calls)), 8)
        finally:
            U.fetch, U.parse_lineup, U.DATA_DIR, U.ROT_MAX_NEW, U.LOCAL, U.NOW = old


if __name__ == '__main__':
    unittest.main()
