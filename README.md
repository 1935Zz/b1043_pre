# horserace_scraper.py

# what is this codebase?
This script contains a model based on match betting strategy to take advantage of 'extra place' offers in horse racing. The initial goal of the script is to evaluate whether a given horse in the race provides a profitable edge (if the horse's odds are good in both exchanges) under the special bookmaker terms, and only in the case where they offer more place positions (eg. top 5 instead of top 4). Bets are made on a standard bookmaker (e.g. PaddyPower) and a lay exchange (e.g. Smarkets)

I will give a brief introduction, as full knowledge of this method isn't required in order to evaluate the responses of models being tested.
- In this extra placing script, it bets £20 each-way on a horse (total £40) (A bet for the horse to both win and place - top 5 in this case for placement). (Bookmaker)
- You also lay (bet against) the horse to win and place top 4, on a lay exchange. (Exchange)
- The bookmaker offers an extra place, but the exchange doesn't.
- when you lose a lay bet, it also comes with a liability, but that is somewhat unnecessary to explain for the purpose of testing the model responses.

The mismatch here creates 4 scenarios. - in the case of the script where the bookmaker offers an extra place, so 5 places total, and you lay the horse winning, and placing top 4, separately.
Essentially you are matching your own bets yet, this extra place offered provides a chance for opportunity, essentially creating edge.
----
1. Horse finishes outside the top 5, so you lose both bets from the bookmaker, but win both lays from the exchange, resulting in a small qualifying loss (QL).
2. Horse finishes 2nd to 4th, you win the place bet from the bookmaker (paid out 1/5 of the original odds), but you lose both place lays, resulting in a qualifying loss again (QL).
3. Horse WINS the race, meaning you win both the bets on the bookmaker, but you lose both of the lay bets, resulting in typically a break even or again, a small QL.
4. Horse FINISHES 5th ( the extra place ) . You win the place bet (bookmaker pays top 5), but you also win both lays (as you bet against the horse to win and place top 4), resulting in a much bigger profit.

The idea is you are expending a small qualifying loss each time you bet on a horse (a couple quid), but the QL is insignificant compared to the extra place payout, and over time you are expected to be in proft - when you do win (obviously this is not guaranteed). However you only want to be betting on the horses that have close back and lay betting odds, meaning that the QL is low, as this means you are risking less and are able to bet more, lowering your variance, which is what you want.

# All data has been manually constructed, and no real bookmaker or exchange interaction is performed. It also will remain the same throughout the evaluation
# I have made this code ONLY for the purpose of training the models, to evaluate their abilities, and see if it can understand the logic that is implemented (which has potential to be quite tricky)

# Note from here on - this codebase is actually written as part of a previous evaluation task, the IDEAL (rewrite) version, and we will see if the models will be able to correctly expand even further on this, depending on the prompt I give.

# Initial script purpose (The key outputs)
- Lay stake sizes to match the bookmaker bets
- Lay liabilites to evaluate how much liability (money in our exchange account) is required for each bet
- Qualifying Loss (QL): The cost of simply placing any bet (qualifying), regardless of a win or lose outcome. QL will be independent for each horse.
- Profit on 5th place for that select horse (if the horse finishes 5th)
- Bet rating 0 - 100 : How favourable the bet is based on QL. The lower the QL, the less capital extended thus the lower the risk.
- Ranking of each horse in order of bet rating
- Extra place probability (as a percentage): the estimated chance that horse places fifth (determined by it's own odds relevant to the odds of all the other runners)
- Liability filtering: where bets are filter if they were to exceed the bankroll cap, which is a dummy value £1000 here

# Python Dependencies ( all built-in )
- csv
- math
- decimal

# run with
python extra_place_catcher.py

# Your output should look like :


python extra_place_catcher.py

 Extra Place Opportunity Table (£1000 lay bankroll):

Rank | Race                           | Runner                 | Back   | LayW   | LayPlc  | LayW £  | LayPlc £  | Liab(£)   | QL(£)   | Rating  | P5th(£)   | EP Prob (dec) | Avail | XPlace
--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
   1 | Wolverhampton 18:30            | Gallant Flame          | 14.57  | 15.76  | 2.85    | 18.49   | 20.45     | 310.74    | 1.06    | 100.0   | 118.28    | 0.44     | Yes   | Yep
   2 | Wolverhampton 18:30            | Silver Tide            | 9.66   | 10.87  | 2.38    | 17.77   | 16.24     | 197.80    | 5.99    | 100.0   | 98.64     | 0.65     | Yes   | Yep
   3 | Wolverhampton 18:30            | Storm Ruler            | 8.19   | 8.58   | 1.60    | 19.09   | 20.47     | 156.98    | 0.44    | 100.0   | 92.76     | 0.75     | Yes   | Yep
   4 | Wolverhampton 18:30            | Crimson Blade          | 4.27   | 4.45   | 1.89    | 19.19   | 9.04      | 74.26     | 11.77   | 100.0   | 77.08     | 1.35     | Yes   | Yep
   5 | Wolverhampton 18:30            | Phantom Gale           | 6.38   | 6.61   | 2.90    | 19.30   | 8.80      | 124.99    | 11.90   | 100.0   | 85.52     | 0.95     | Yes   | Yep
   6 | Wolverhampton 18:30            | Amber Glint            | 7.61   | 8.36   | 1.81    | 18.21   | 16.82     | 147.65    | 4.97    | 100.0   | 90.44     | 0.81     | Yes   | Yep
   7 | Wolverhampton 18:30            | Rogue Horizon          | 15.01  | 16.80  | 2.73    | 17.87   | 21.99     | 320.39    | 0.14    | 100.0   | 120.04    | 0.43     | Yes   | Yep
   8 | Wolverhampton 18:30            | Obsidian Star          | 16.20  | 17.96  | 2.57    | 18.04   | 25.21     | 345.54    | -3.25   | 91.9    | 124.80    | 0.40     | Yes   | Yep
   9 | Wolverhampton 18:30            | Electric Dagger        | 23.75  | 27.30  | 3.36    | 17.40   | 28.27     | 524.34    | -5.67   | 85.8    | 155.00    | 0.27     | Yes   | Yep
  10 | Wolverhampton 18:30            | Iron Mirage            | 19.59  | 20.47  | 2.89    | 19.14   | 27.11     | 423.90    | -6.25   | 84.4    | 138.36    | 0.33     | Yes   | Yep
  11 | Wolverhampton 18:30            | Thunder Banner         | 24.46  | 26.94  | 3.26    | 18.16   | 30.01     | 538.89    | -8.17   | 79.6    | 157.84    | 0.27     | Yes   | Yep
  12 | Wolverhampton 18:30            | Silent Hunter          | 18.20  | 20.01  | 2.38    | 18.19   | 30.59     | 388.00    | -8.78   | 78.0    | 132.80    | 0.36     | Yes   | Yep
  13 | Wolverhampton 18:30            | Twilight Charge        | 27.84  | 30.55  | 3.40    | 18.23   | 32.75     | 617.30    | -10.98  | 72.5    | 171.36    | 0.24     | Yes   | Yep
  14 | Wolverhampton 18:30            | Noble Horizon          | 31.91  | 36.37  | 3.07    | 17.55   | 41.58     | 706.81    | -19.13  | 52.2    | 187.64    | 0.21     | Yes   | Yep
  15 | Wolverhampton 18:30            | Velvet Hammer          | 28.88  | 29.70  | 2.82    | 19.45   | 40.96     | 632.76    | -20.41  | 49.0    | 175.52    | 0.23     | Yes   | Yep
  16 | Wolverhampton 18:30            | Royal Venture          | 27.57  | 31.35  | 2.30    | 17.59   | 47.95     | 596.19    | -25.54  | 36.2    | 170.28    | 0.24     | Yes   | Yep
  17 | Wolverhampton 18:30            | Midnight Rush          | 39.18  | 44.91  | 3.17    | 17.45   | 49.44     | 873.51    | -26.89  | 32.8    | 216.72    | 0.17     | Yes   | Yep
  18 | Wolverhampton 18:30            | Dark Tempest           | 33.96  | 37.27  | 2.63    | 18.22   | 51.65     | 745.03    | -29.87  | 25.3    | 195.84    | 0.19     | Yes   | Yep
  19 | Wolverhampton 18:30            | Frozen Patriot         | 35.25  | 35.30  | 2.57    | 19.97   | 54.86     | 771.10    | -34.83  | 12.9    | 201.00    | 0.19     | Yes   | Yep
  20 | Wolverhampton 18:30            | Whirlwind Echo         | 34.12  | 34.69  | 2.17    | 19.67   | 62.89     | 736.26    | -42.56  | 0.0     | 196.48    | 0.19     | Yes   | Yep
