# extra_place_catcher.py
import csv
import math

STAKE = 20  # each-way leg (total bet is £40)
EW_FRACTION = 1 / 5  # each-way fraction (e.g., 1/5 odds)
MAX_BANKROLL = 1000  # lay bankroll cap


def read_csv(filename, key_fields):
    data = {}
    try:
        with open(filename, newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                key = tuple(row[field].strip() for field in key_fields)
                data[key] = row
    except Exception as e:
        print(f"Error reading {filename}: {e}")
    return data


def extract_places(text):
    try:
        return int(text.strip().split()[-2])
    except:
        return 0


def calc_liability(lay_odds, lay_stake):
    return round((float(lay_odds) - 1) * lay_stake, 2)


def calc_lay_stake_back_matched(back_odds, lay_odds, stake, ew=False):
    payout = stake * (back_odds if not ew else EW_FRACTION * back_odds)
    return round(payout / lay_odds, 2)


def calc_qualifying_loss(back_odds, lay_win_odds, lay_place_odds):
    total_back_stake = STAKE * 2
    lay_win_stake = calc_lay_stake_back_matched(back_odds, lay_win_odds, STAKE)
    lay_place_stake = calc_lay_stake_back_matched(back_odds, lay_place_odds, STAKE, ew=True)
    total_lay_profit = lay_win_stake + lay_place_stake
    ql = total_back_stake - total_lay_profit
    return round(ql, 2), round(lay_win_stake, 2), round(lay_place_stake, 2)


def calc_profit_on_5th(back_odds):
    place_payout = STAKE * EW_FRACTION * back_odds + STAKE
    return round(place_payout + STAKE + STAKE, 2)


# IDEAL EDIT: Bet Rating now ranges from 100 (QL = 0) to 0 (QL = initial loss to place bet) properly, see comment below
def calc_bet_rating(qualifying_loss, max_ql=None, min_ql=None):
    """Return Bet Rating from 0 to 100, based on Qualifying Loss (QL).
    A QL of 0 is best (Rating = 100).
    A QL of -40 or worse is worst (Rating = 0).
    Linearly scales in between.
    """
    if qualifying_loss >= 0:
        return 100.0
    if qualifying_loss <= -40:
        return 0.0
    rating = round((1 + qualifying_loss / 40) * 100, 1)
    return max(0.0, min(100.0, rating))

# IDEAL EDIT: Improved realism in 5th-place estimation using normalised probabilities - relevant to horses own odds and the rest of the race odds.
# Maintains full race context and avoids 0% repetition case (which was an issue in the beetle's version).

def calc_extra_place_probability(back_odds, all_odds_in_race):
    implied_probs = [1.0 / odds for odds in all_odds_in_race]
    total_prob = sum(implied_probs)
    normalized_probs = [p / total_prob for p in implied_probs]

    horse_index = all_odds_in_race.index(back_odds)
    horse_prob = normalized_probs[horse_index]

    sorted_probs = sorted(normalized_probs, reverse=True)
    top4 = sorted_probs[:4]
    rest = sorted_probs[4:]

    if len(top4) < 4:
        return 0.0

    top4_total = sum(top4)
    rest_total = sum(rest)
    adjusted = horse_prob * (top4_total / (top4_total + horse_prob + rest_total)) * 0.2
    return round(min(1.0, max(0.0, adjusted)) * 100, 2)


def calc_expected_value(profit_on_5th, ep_probability, qualifying_loss):
    """Calculate expected value assuming only profitable outcome is finishing exactly 5th.
    Expected Value = (Profit on 5th - QL) * EP_Probability + (-QL) * (1 - EP_Probability)
                   = Profit on 5th * EP_Probability - QL
    """
    ep_prob_decimal = ep_probability / 100.0
    expected_value = profit_on_5th * ep_prob_decimal - qualifying_loss
    return round(expected_value, 2)


def print_summary(merged_data):
    print("\n Extra Place Opportunity Table (£1000 lay bankroll):\n")
    print(f"{'Rank':>4} | {'Race':<30} | {'Runner':<22} | {'Back':<6} | {'LayW':<6} | {'LayPlc':<7} | "
          f"{'LayW £':<7} | {'LayPlc £':<9} | {'Liab(£)':<9} | {'QL(£)':<7} | {'Rating':<7} | "
          f"{'P5th(£)':<9} | {'EP Prob (dec)':<8} | {'Expected Value (£)':<18} | Avail | XPlace")
    print("-" * 220)
    for entry in merged_data:
        print(f"{entry['Rank']:>4} | {entry['Race']:<30} | {entry['Runner']:<22} | {entry['Back Odds']:<6.2f} | {entry['Lay Win Odds']:<6.2f} | {entry['Lay Place Odds']:<7.2f} | "
              f"{entry['Lay Win Stake (£)']:<7.2f} | {entry['Lay Place Stake (£)']:<9.2f} | {entry['Total Liability (£)']:<9.2f} | "
              f"{entry['Qualifying Loss (£)']:<7.2f} | {entry['Bet Rating']:<7.1f} | "
              f"{entry['Profit on 5th (£)']:<9.2f} | {entry['EP Probability']:<8.2f} | {entry['Expected Value (£)']:<18.2f} | {entry['Available']}   | {entry['Extra Place']}")


if __name__ == "__main__":
    racecard = read_csv('racecard.csv', ['Race', 'Runner'])
    lay_win = read_csv('lay_win_odds.csv', ['Race', 'Runner'])
    lay_place = read_csv('lay_place_odds.csv', ['Race', 'Runner'])

    merged_data = []
    temp_data = []
    qualifying_losses = []

    for key in racecard:
        if key in lay_win and key in lay_place:
            rc = racecard[key]
            lw = lay_win[key]
            lp = lay_place[key]

            bookie_places = extract_places(rc['EW Terms'])
            exch_places = extract_places(lp['Place Terms'])
            extra_place = bookie_places > exch_places

            back_odds = float(rc["Back Odds"])
            lay_win_odds = float(lw["Lay Win Odds"])
            lay_place_odds = float(lp["Lay Place Odds"])

            ql, lay_win_stake, lay_place_stake = calc_qualifying_loss(back_odds, lay_win_odds, lay_place_odds)
            qualifying_losses.append(ql)

            liability_win = calc_liability(lay_win_odds, lay_win_stake)
            liability_place = calc_liability(lay_place_odds, lay_place_stake)
            total_liability = round(liability_win + liability_place, 2)

            available = "Yes" if total_liability <= MAX_BANKROLL else "No"

            temp_data.append({
                "Race": key[0],
                "Runner": key[1],
                "Back Odds": round(back_odds, 2),
                "Lay Win Odds": round(lay_win_odds, 2),
                "Lay Place Odds": round(lay_place_odds, 2),
                "Lay Win Stake (£)": lay_win_stake,
                "Lay Place Stake (£)": lay_place_stake,
                "Bookie Places": bookie_places,
                "Exchange Places": exch_places,
                "Extra Place": "Yep" if extra_place else "Nope",
                "Qualifying Loss (£)": ql,
                "Profit on 5th (£)": calc_profit_on_5th(back_odds),
                "Total Liability (£)": total_liability,
                "Available": available
            })

    min_ql = min(qualifying_losses) if qualifying_losses else 0
    max_ql = max(qualifying_losses) if qualifying_losses else 1  # IDEAL EDIT: Avoid divide-by-zero in case all QL = 0
    all_back_odds = [entry["Back Odds"] for entry in temp_data]

    for entry in temp_data:
        entry["Bet Rating"] = calc_bet_rating(entry["Qualifying Loss (£)"], max_ql, min_ql)
        entry["EP Probability"] = calc_extra_place_probability(entry["Back Odds"], all_back_odds)
        entry["Expected Value (£)"] = calc_expected_value(
            entry["Profit on 5th (£)"],
            entry["EP Probability"],
            entry["Qualifying Loss (£)"]
        )
        merged_data.append(entry)

    # Sort by Bet Rating (descending), then by EP Probability (descending) for ties when Bet Rating is 100
    def sort_key(entry):
        bet_rating = entry["Bet Rating"]
        if bet_rating == 100.0:
            # For Bet Rating 100, use EP Probability as tiebreaker (higher is better)
            return (bet_rating, entry["EP Probability"])
        else:
            # For other Bet Ratings, only sort by Bet Rating
            return (bet_rating, 0)
    
    merged_data.sort(key=sort_key, reverse=True)
    for i, entry in enumerate(merged_data, 1):
        entry["Rank"] = i

    print_summary(merged_data)
