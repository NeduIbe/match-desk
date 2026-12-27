# How this app works, in plain words

Written for someone who has never seen it. Nothing here needs any technical knowledge.

## The one-sentence version
It is a helper that looks at how football and basketball teams have played recently and tells you, in plain numbers, how likely each result is. It does not place bets and it does not know the future.

## The big picture: a kitchen and a shop window
- **The kitchen** is a program called `update.py`. A free GitHub service runs it twice a day, at 05:30 and 17:30 Nigerian time. It collects information, does the maths, and writes the answers into files in the `data` folder.
- **The shop window** is the app itself, `index.html`. When you open it on your phone it reads those files and shows them. There is no live computer behind it, only files. That is why it costs almost nothing to run.
- **GitHub and Netlify** only host the files so your phone can reach them.

## Where the information comes from
- **football-data.co.uk:** past results, shots, corners, cards and referees for 18 European leagues, plus bookmaker odds.
- **ESPN:** upcoming games, lineups, injuries, live scores, cup games, other leagues (Japan, Australia, MLS, Africa and more), and all the basketball.
- **Open-Meteo:** the weather.
- **ClubElo:** it used to rate clubs but went offline in late 2026. The app now works the ratings out itself from finished games.

## How it makes its numbers
1. It reads each team's recent games: goals scored and conceded, at home and away.
2. From those it works out the score it expects, for example "home team 1.4 goals, away team 1.1".
3. From the expected score it works out the chances: "51 out of 100 that the home team wins". It does the same for goals, both teams scoring, corners and cards.
4. **Fair odds** are 1 divided by the chance. If your bookmaker pays more than the fair odds, the price is good.

What it does NOT know: injuries, most lineups, motivation, or news. It is a simple model and it has not been proven to make money.

## The screens
- **Picks:** bets where the app's chance looks strong. Each card shows how likely the bet is and the lowest price worth taking ("only bet if your bookmaker pays this or more"). You tap "Price is fine" or "Price too low".
- **Matches:** every game, with filters. The coloured bar shows home win, draw and away win.
- **This match:** one game in detail, with five tabs: Overview, News (injuries, lineups, weather), Odds (type your bookmaker's price and compare), Checklist (guide rules, not measured) and Live.
- **Scores:** live scores.
- **My record:** the app saves each pick before kick-off and marks it Won or Lost afterwards, so you can see whether the picks really pay. It lives on your phone only, with a backup button.
- **The ? and the moon:** Help in plain English, and light or dark mode.
- **Basketball:** the same idea for the NBA and US college, using this season's scores.

## Extras
- **AI button:** optional. You paste your own AI key. It searches the news and gives a second opinion beside our numbers. It costs your own money and never changes our numbers.
- **Referees:** a strict referee raises the expected cards, a lenient one lowers them. Only the cards chances change.
- **Busy week:** a club with two games close together gets a "check the lineup" warning.
- **Rotation:** the update measures how much clubs rotate in cup games, and only quotes a number when the evidence is clear.
- **Injuries and lineups:** the app measures how teams do without their regular players, but only for the big five leagues. Its own test found it did not improve predictions, so it is shown but not applied.
- **Our own club ratings:** a number per club that rises after good results and falls after bad ones, used for Europe and cup games.

## The files, in one line each
- `index.html`: the app you see.
- `update.py`: the robot that collects data and does the maths.
- `.github/workflows/daily.yml`: the alarm clock that runs the robot twice a day.
- `data/`: the robot's notes (the app reads these).
- `data/aliases.json`: your own fixes for clubs spelled differently by two sources.
- `tests/`: self-checks that make sure the maths still works after changes.
- `README.md`: technical notes. `NEXT-STEPS.md`: the plan for what to do next.

## The honest bottom line
It is a tool for thinking, not a money machine. Its chances are estimates from recent results, and a star player's injury can make any of them wrong. Betting is risky. 18+ only.
