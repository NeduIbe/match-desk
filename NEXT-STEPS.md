# NEXT STEPS (pinned Dec 2026)

## PROGRESS (updated when the ratings were started)
Done:
- Our own club ratings are built and tested (`rating_games`, `rating_run` and `add_own_rating_models` in update.py, tests in
  tests/test_ratings.py). The status line is "club strength ratings (our own)". The table is written to data/ratings.dat.
- Ratings cover any future game: a fixture is rated by looking up its two clubs. They improve as the saved results grow.
- Club-name fixes: 10 ESPN spellings added to ALIASES, and a game no longer loses a matched club's stats just because the
  other club failed to match. This should give normal chances to about 12 league games that had none.

Still to do:
- Look at the first real run (checklist below). Open data/ratings.dat and check the ratings look sensible: the big clubs
  should be near the top of their leagues. The starting points in RATING_START are assumptions and may need adjusting.
- A clearly labelled cautious "big favourite" rule for a known club against an unknown small club (about 28 French Cup
  games). Not built. Our ratings give nothing for clubs with fewer than 4 games.
- Referees (see the next section).
- Test how good the cross-league ratings are once UEFA games have been played (early 2027).

## ROTATION MEASUREMENT: built, waiting for data (Dec 2026)
Built: `rotation_update`, `rotation_measure` and `rotation_run` in update.py, tests in tests/test_rotation.py, the app reads
data/rotation.json and quotes it in the "Busy week" note. It only states a number when a group has 30+ games and the 95% range
excludes zero. On made-up data it finds a real effect (2 swapped core players shows +1.5, 4 shows +3.5) and reports nothing when
there is none.
Findings from the REAL league lineups (1,386 games, Jan to Dec 2026), before any cup lineups exist:
- A loose "regular" (the 11 most frequent starters) flags 91% of games as rotated, so it measures nothing. We use core players
  (started 7 of the last 10).
- Even then 59% of league games miss 2 or more core players for ordinary reasons. Short rest (2-3 days) moved it only from
  2.00 to 2.12 on 90 games: too small to see. Real cup rotation, if it exists, needs the cup lineups.
- The app's own back-test (squads.json meta) found that adjusting the chances for missing regular starters did NOT help on
  231 unseen games (useAtt and useDef are false), so the adjustment is shown but neutral. Rotation may behave the same way.
Still to do: after a few weeks of runs check the status line "rotation (cup and European lineups)" and data/rotation.json. If a
row is clear, run a back-test before letting it move any chances. Cup lineups come from the saved results, 120 per run at most.

## INJURIES AND LINEUPS: what exists and what is missing (checked Dec 2026)
What already exists: the app measures each team's results WITH and WITHOUT its regular starters (from ESPN lineups of the
last 20 games), and moves the chances when a regular is out (ESPN injury list, or missing from a published lineup). When two
or more regulars are out it uses the pattern from all teams in that situation, so a heavily rotated lineup is covered.
The lineup effect only appears about an hour before kick-off, when ESPN publishes the lineup.

The gap is COVERAGE: only the 5 big leagues have these profiles (95 teams: E0, SP1, I1, D1, F1). In the Dec 2026 list only 49 of
302 games had profiles for both teams. Everything else (other leagues, most cups, non-European games) gets injury names
shown but no effect on the numbers.
Options, each costing requests (we keep requests low because of Netlify and ESPN limits):
1. Add more leagues to the lineup profiles (Championship, Eredivisie, Portugal, Belgium, Turkey, Scotland and so on). Needs one
   ESPN lineup page per past game, so the first fill is hundreds of requests per league (it fills over several runs, capped
   per run by SQ_MAX_NEW). First check that ESPN gives lineups for those leagues at all.
2. Measure rotation: how often big clubs change their XI in cup games and in games before or after a cup game. Needs lineups of
   cup games, which are not saved today. This would turn the new "Busy week" heads-up into a real number.
3. Weight players by importance (goals, assists, minutes) when one star is missing. The profiles already hold goals and shots
   per player, so this is possible for the 5 big leagues first.
Until then the AI analysis button on each game is the way to weigh injuries and rotation news for any league.

## DONE: referees, club names, busy weeks
- Referee lookup built (reads ESPN's match page that the update already downloads; matches to football-data card records; only
  the cards chances move). NOT YET SEEN WORKING ON LIVE DATA: after the first run check the status line "referees (ESPN)".
  If it says none named, ESPN may not name referees in advance for these leagues, and the next idea is to read it again nearer
  kick-off, in the browser.
- Club-name matching: stronger matcher for ESPN fixtures, a status line listing unmatched clubs, and data/aliases.json for
  fixes without code changes.
- "Busy week" heads-up on the match page (warning only, no number changes).

## REFEREES (found Dec 2026) - the original finding
- Referee card records ARE worked out (per referee: games and average cards, from football-data results), but 0 of 302
  upcoming games had a referee attached, so the cards prediction never used one. football-data's fixtures list does not
  name the referee, and ESPN fixtures carry none.
- Idea: read the referee name from the ESPN match page the app already opens in the browser for lineups, match it to the
  records, then show the record and adjust the cards chance. NOT VERIFIED: we have not checked that ESPN names the referee
  for these games, or how early before kick-off. It also needs a new data file of referee records (data/referees.json) and
  name matching (football-data writes "M Oliver", ESPN "Michael Oliver"). Only the 18 leagues with football-data have records.

This file is a note to ourselves. It records the work we paused so it can be picked up later, even in a new chat.
Tell Claude: "Read NEXT-STEPS.md in the match-desk folder and continue."

## Where things stand
- ClubElo (api.clubelo.com) has been offline for everyone since about October 2026. The update shows it as "unavailable".
  This is not an app fault. The website page (http://clubelo.com/YYYY-MM-DD) still opens in a browser, but we have not seen
  its layout, so no reader exists yet. Claude could not fetch it (its robots file was unreachable).
- ESPN stopped accepting date ranges in mid-September 2026 (HTTP 400). The update now asks for whole months
  (`dates=YYYYMM`) and, for basketball, one day at a time. The saved season results were dead before this and refill
  at about 60 days per run.

## The 87 games that had no chances (checked Dec 2026)
- 43 are outside Europe (Japan, Australia, South Africa, CAF, AFC, MLS). The saved-results repair should fix these.
- 28 involve a small club found only in the French Cup. No data source can rate these. Nothing to build for them.
- 16 involve clubs from leagues we already follow:
  - about 12 lack team stats, most likely because club names differ between ESPN and football-data
    (examples: Sporting CP, Olympiacos, Istanbul Basaksehir, KAA Gent).
  - 4 are French Cup games between two clubs that both have stats (for example Nice v Toulouse). They only need a small
    code change so they use the league stats.
- No UEFA games are in the upcoming list right now. They resume in early 2027.

## Our own ratings: the plan
What you asked for:
1. **Ratings must work for FUTURE games, not just games already in the data.** So we keep a table of club ratings
   (planned file `data/ratings.json`, one rating per club) that is updated every run from finished games. Any
   upcoming fixture is then rated by looking up both clubs, including games that appear days or weeks later.
   A club we have never seen gets "no chances" (or a clearly labelled cautious rule), never a made-up number.
2. **It gets better over time.** This is expected. The saved results grow every run, and more games means a steadier
   rating. A test on about 6 weeks of data (337 held-out games) gave a real but modest signal: right result 42% against
   40% for league averages, log-loss 1.068 against 1.113. Re-run this test when a full season is saved.

Method (same idea as ClubElo): an Elo rating per club, updated after each finished game, with a home-ground bonus
(about 60 points) and a bigger change for bigger wins. Run several passes over the saved games so early games are not
rated from a flat start. European games link the leagues together.

Order of work, when we come back:
1. Check the status lines after the next update (see the checklist below).
2. Fix club-name matching (the 12 clubs above) and let French Cup games between two known clubs use league stats.
3. Add a clearly labelled cautious "big favourite" rule for a known league club against an unknown small club.
4. Build the ratings table and plug it in where ClubElo used to feed the models (`clubelo_load` and the code that
   uses its result). Show these chances as "our own rating" so nobody confuses them with ClubElo.
5. Do this before UEFA games return (early 2027), once a full season of results is saved.

Honest limits: the ratings are our estimate, not ClubElo's. They are weaker for comparing clubs from different leagues.
The only way to test that is on UEFA matches, so judge them again once those have been played.

## Checklist after each update (open data/fixtures.json, field "status")
- "saved season results": should say ok with a number of games saved (not "27 competitions could not be read").
- data/basketball.json: `leagues` includes `nba` and `notes` has no HTTP 400 line.
- ClubElo: shows "unavailable". That is expected for now.
- Banner in the app: "1 data source did not load" should be gone.

## Rules we agreed
- All request counts stay low (Netlify and ESPN limits): 2 runs a day.
- Do not let anything change our own match numbers without saying so. The AI analysis is a second opinion only.
