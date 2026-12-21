# NEXT STEPS (pinned Dec 2026)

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
