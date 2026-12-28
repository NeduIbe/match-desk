# Naija Match Desk

A phone-first match-analysis page for football (NPFL plus top leagues, cups, Champions League) and basketball (NBA, WNBA, college).
It shows chances, goals, corners and cards, and a checklist of things that can matter. It does not place bets and it is not advice.
Only bet money you can afford to lose. 18+.

## How it works (one minute)
1. `update.py` runs 2 times a day on GitHub, at 05:30 and 17:30 Nigerian time (see `.github/workflows/daily.yml`). It reads free public data, builds the numbers and writes files into `data/`. Every push to the `main` branch also starts a run.
2. `index.html` is the whole app. It reads the files in `data/` and runs in your phone's browser. GitHub Pages hosts it.
3. Your own record (picks, odds you took, notes) is stored on your phone only. Use **Record > Save backup file** now and then.

## Optional: AI news check
Two places, both optional and both off until you paste your own API key (Claude, ChatGPT, Gemini or Perplexity):
- **Match page, Overview tab:** one game. The app asks the service to search the web for all the news it can find, then to give its own chances after weighing that news against our model and the bookmakers. You see our model, the bookmakers and the AI side by side. Our own numbers are never changed.
- **Matches list, "AI news check for several games":** tick the games you want (it follows the day and league filters) and run them all in one go. Two games are checked at a time. It stops early on a key, credit or model error.

After you paste a key the app asks that service which models the key can use, so you pick from a real list. The key stays in your browser and goes only to the service you choose; it is forgotten when you close the page unless you tick "Remember". Finished checks are kept on the phone for a day (never the key). The service bills your own account, so set a spending limit there. The AI's chances are its own judgement and were not back-tested like ours.

## What is measured and what is a guess
- **Measured from real results:** league goals, corners, cards, home advantage, how much to trust a team's record, how many recent games to use, whether home/away records should be split, club strength (ClubElo), basketball team strength.
- **Guesses from the guide (labelled in the app):** weather, pitch, travel, NPFL rules, referee moods. The Record screen checks, on your own finished picks, whether the checklist adds anything.
- If there is not enough real data for a match, the app says so and shows no chances. It does not fill the gap.

## Files
| File | What it is |
|---|---|
| `index.html` | The app. Replace this file to update the page. |
| `update.py` | The data and model builder. |
| `.github/workflows/daily.yml` | Runs the update and publishes the site. |
| `.github/workflows/check.yml` | Runs the self-checks in `tests/`. Does not touch the site. |
| `tests/test_model.py` | Self-checks using made-up numbers. |
| `data/` | Files written by `update.py`. `archive.dat` (saved finished games) is kept in the repository but not published. |
| `SETUP.md`, `START-HERE.md` | Step-by-step setup in plain words. |

## Self-checks
On GitHub: **Actions > Self-check > Run workflow**. A green tick means the maths still behaves. A red cross means do not trust the latest change.
On a computer: `python3 -m unittest discover -s tests -v`

## Known limits
- Tested here only on made-up data. The first live run is the real test; look at **Actions** for errors.
- Squad numbers: the opponent and league adjustment is now worked out "as known on that day" (only earlier days). Tests were checked on made-up data only.
- Every back-test is split in three: choose, confirm, and a last part never used for any choice. Games that kick off at the same moment cannot see each other's results.
- The bookmaker odds in the results files are an average taken before kick-off, not always the closing price.
- Corners and cards use the same recent-games number as goals but it was not tested on its own.
- Picks are saved on the phone only when the app is opened before kick-off.

## Basketball data and request limits
Basketball games come from ESPN, one request per day per league, so the number of requests per run is the days read back plus 7 days ahead. The site also runs on Netlify, which has daily and monthly limits, so the numbers are kept low on purpose. The settings are in `BB_LEAGUES` in `update.py`, and the comments there explain each one.
- **NBA:** reads 45 days back (about 53 requests per run).
- **College men and women:** read 30 days back (about 37 requests each per run).
- **WNBA:** skipped from November to April because it is off-season. It starts again by itself in May.
- **Total:** about 127 requests per run, plus up to 40 NBA injury lookups, and 2 runs a day.
- **If the NBA is missing from the app:** open `data/basketball.json` and read the `notes` field. It says what ESPN refused. A past cause was asking ESPN for 7 days at once, which it answered with "HTTP 400 Bad Request". The fix was to ask for 1 day at a time.
- **To use fewer requests:** lower the days-back number in `BB_LEAGUES` (do not go under about 30, because the ratings need at least 20 finished games), or run the workflow once a day in `daily.yml`.

## Optional AI analysis (football and basketball)
Every game that has not finished has an optional AI button (on the match page for football, inside each game card for basketball). It sends our numbers, the team form and the injury list to an AI service of your choice, which searches the web for news and gives its own numbers next to ours. Our own numbers are never changed by it.
- **Services:** Claude, ChatGPT, Gemini or Perplexity. Pick one in the "AI settings" box and paste your own API key.
- **The key** stays in your browser and is sent only to the AI service. It is never saved in the site files or on GitHub. The same key and settings are shared by football and basketball.
- **Cost:** each tap is paid for on your own AI account, so set a spending limit there.
- **Where the code is:** football uses `aiPrompt()` and basketball uses `bbAiPrompt()` in `index.html`. Results are kept on the phone for 24 hours.

## The simple look (colours, layout, screen sizes)
The app is designed to be easy for an average player. All of the look is in one block of styles at the end of the style section in `index.html`, under the heading "SIMPLE LOOK". To go back to the old look, delete that block.
- **Colours:** green means good or home win, amber means draw or take care, red means live or bad, grey is neutral. The colour key is shown under the match lists. Light and dark mode both use the same meanings.
- **Text:** bigger, with no tiny capital letters or code-style numbers.
- **Picks cards:** each card shows the bet, one coloured chance label (for example "Likely: 62 in 100"), the price to look for, and two buttons. The checklist and value details are under "Why this pick?".
- **Basketball:** opens on today's games, with the NBA first, then WNBA, then college.
- **Matches filters:** the screen keeps only the main controls in view (sport, search, All games / Best bets / Live now, and the day). League and the extra narrowing and ordering options are folded into one "More filters" box. A small number on it shows how many of those are active, and "Show everything" clears all filters.
- **Navigation:** the bottom bar (top bar on wide screens) has Picks, Matches, This match, Scores and My record. "This match" appears only when a match is chosen. Opening a match from Picks, Scores or the Matches list shows a Back link that returns to the screen you came from. Inside a match, the tabs (Overview, News, Odds, Checklist, Live) work with the Left, Right, Home and End keys, and all tap targets are at least 44 px.
- **Screen sizes:** checked from a small phone (320 px wide) up to a wide desktop (1280 px), in light and dark mode, with nothing sticking out sideways. The day buttons on Picks scroll sideways instead of taking five rows.
- **Touch screens and resizing:** every button, link, tab and checkbox is at least 44 px to tap. Boxes you type in use 16 px text so iPhone does not zoom the page when you tap them. Number boxes open the number keyboard. Taps respond at once, with no double-tap delay. Turning a phone sideways, resizing a window or going from tablet to desktop width keeps the screen, the match and the tab you were on, and narrowing the window again returns you to the match you were reading. The Record screen says so if the saved results cannot be loaded. On a phone about four times slower than a computer, typing in the search box and opening a game redraw in under 0.1 seconds.

## ClubElo is offline (Dec 2026)
ClubElo used to give the strength ratings for European and cup games. Its free download (`api.clubelo.com`) has been offline since about October 2026, for everyone and not only this app. Other developers report errors first, then timeouts, and one report says it moved behind a login. So the update shows ClubElo as "unavailable". That is not an app fault. Europe and cup games have no chances from this source until it comes back, and everything else works. If ClubElo returns, the app uses it again by itself. The code also reads a hand-made `data/clubelo.csv` (same columns as the old download) if you ever get one.

## Our own club ratings (replacing ClubElo)
Europe and cup games need a number for how strong each club is. The app now works this out itself, in the same way ClubElo does. Every club has a rating that goes up after a good result and down after a bad one. A big win moves it more, and the home ground gets a bonus measured from real results. It learns from two seasons of league results plus the Champions League, Europa League and cup games saved from ESPN, and it is recalculated from scratch at every update.
- **It is our estimate, not ClubElo's.** It is weaker for comparing clubs from different leagues, and it gets better by itself as more games are saved.
- **It works for future games.** A game is rated by looking up its two clubs, so games added later are covered automatically.
- **No guessing.** A club with fewer than 4 finished games gets no chances. Small French Cup clubs that appear nowhere else stay without chances.
- **The starting points are assumptions.** Every league starts at a rough typical level, so a Premier League club starts higher than a League Two club. The games then correct them. They are listed in `RATING_START` in `update.py`.
- **To check it:** open `data/ratings.dat` in the repository. It lists every club's rating, how many games it is based on, and the date of its last game. The status line "club strength ratings (our own)" in `data/fixtures.json` says how many games got chances.
- **Club names:** ESPN and football-data sometimes spell a club differently (for example "KAA Gent" and "Gent"). The fixes are in the `ALIASES` list in `update.py`. If a game has no chances, check whether a club's name is missing from that list.
- **Tests:** `python3 -m unittest discover -s tests -v` from the main folder. They use made-up games and need no internet.

## The Pitch look (colours and layout)
On top of the simple look there is a second block called "PITCH THEME" at the end of the styles in `index.html`. It gives the app a pitch-green header with a ball logo and four "Today" tiles (Live now, Today, Best bets, Tomorrow) that jump straight to the right list. Every game row has team badges (a coloured circle with the club's initials) and stacked team names. The chances use the same colours as the bar: green home, grey draw, amber away. The match page has a green ticket-style header, the chosen option on every button row is a green gradient, and a gold stripe marks the stronger picks. Movement is soft and switches off for anyone whose phone asks for less motion. Light and dark mode have their own colours. The tiles count exactly the games the list shows, and tapping one clears any search or league, so the list always matches the number on the tile. To go back to the plain look, delete the PITCH THEME block.

## Referees, club names and busy weeks
- **Referees.** The update already downloads ESPN's page for every game in the next 60 hours (for injuries), so it also reads the referee's name from it, at no extra cost. If we have that referee's card record from football-data (games refereed and average cards), the cards chances use it. A strict referee raises the expected cards and a lenient one lowers them. Only the cards part changes. The win, draw and loss chances stay as they were. The status line "referees (ESPN)" says how many games named a referee. ESPN may name referees only a day or two before kick-off, and not for every league, so the number can be small. Records exist only for the leagues football-data covers.
- **Club names.** ESPN and football-data spell some clubs differently. The update now has a stronger matcher, and the status line "club names that did not match" lists any club it could not link. To fix one yourself without touching any code, add a line to `data/aliases.json`, for example `"KAA Gent": "Gent"`. The file explains the format at the top.
- **Busy weeks.** If a club has a game in another competition within 3 days (a cup game before a league game, say), the match page shows a "Busy week" heads-up, because clubs often rest regular players. It is a warning only, and no number in the chances changes.

## Measuring rotation
The update collects the starting lineups of Europe and cup games for the clubs we have a usual team for (the 5 big leagues), at most 120 new ones per run, and keeps them in `data/rotation_cache.dat`. It then compares how many **core players** (players who started at least 7 of the club's previous 10 games) were missing in each situation: a quiet league week, a league game next to a cup or European game, a cup game, and a European game. Clubs that play in Europe are counted separately from the others. The result is written to `data/rotation.json`.
- **A number is only quoted when it is clear.** That means each group has at least 30 games and the 95% range of the difference from a quiet league week does not include zero. Otherwise the "Busy week" note says how many similar games are measured so far and that it is not enough.
- **It starts empty.** Cup and European lineups come from the saved results, which fill over several runs, so expect the first readable numbers after a few weeks. In a first test on league games only, the effect of short rest was too small to separate from ordinary absences (injuries, suspensions, form).
- **It does not change the chances.** The measured figure is shown as information. Turning it into a change in the chances would need a back-test first, like the one the app already runs for missing players.
- **Status line:** "rotation (cup and European lineups)" in `data/fixtures.json`.

## ESPN date ranges (September 2026 change)
Since mid-September 2026 ESPN refuses any request for a range of dates (for example 15 to 22 December) with "HTTP 400 Bad Request", for every sport. A single day or a whole month still works. That is why the NBA and the saved season results stopped loading. The update now asks ESPN for whole months (`dates=YYYYMM`), which is also far fewer requests, and for one day at a time for basketball. If a status line ever says "HTTP Error 400" again, check this first. The saved season results fill in over several runs, about 60 days more each time, until a whole season is saved.
