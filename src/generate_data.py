"""
Generates a simulated retail loyalty program dataset for LoyaltyIQ.

The data is synthetic but modelled on how a real points-based loyalty program
behaves: members join over time, shop at different frequencies, earn points
(1 point per Rs.100 spent), redeem points for rewards, and some members slowly
stop shopping (churn).

Output (data/raw/):
    customers.csv     - one row per loyalty member
    transactions.csv  - one row per purchase
    redemptions.csv   - one row per reward redemption
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 42
N_CUSTOMERS = 3000
START = pd.Timestamp("2025-01-01")
END = pd.Timestamp("2026-10-31")          # last day of data
POINTS_PER_RUPEE = 1 / 100                # 1 point per Rs.100
MIN_REDEEM = 500                          # points needed before a member can redeem

OUT = Path(__file__).resolve().parent.parent / "data" / "raw"
rng = np.random.default_rng(SEED)

CITIES = ["Hyderabad", "Bengaluru", "Mumbai", "Delhi", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
CITY_W = [0.22, 0.18, 0.16, 0.14, 0.10, 0.08, 0.07, 0.05]
CATEGORIES = ["Grocery", "Fashion", "Electronics", "Beauty", "Home"]
CAT_W = [0.40, 0.22, 0.10, 0.15, 0.13]
CAT_PRICE = {"Grocery": 1.0, "Fashion": 1.6, "Electronics": 3.5, "Beauty": 0.9, "Home": 1.8}
CHANNELS = ["Mobile App", "In-Store", "Website"]
REWARDS = ["Discount Voucher", "Cashback", "Free Delivery", "Partner Reward"]
REWARD_W = [0.45, 0.25, 0.20, 0.10]

# Behaviour profiles that drive the simulation (never exported - the analysis has to find them).
#           share, avg days between purchases, avg basket (Rs), redeem propensity, churns?
PROFILES = {
    "frequent":   (0.10, 9,   2200, 0.75, False),
    "steady":     (0.19, 20,  1800, 0.55, False),
    "regular":    (0.20, 38,  1500, 0.40, False),
    "occasional": (0.15, 85,  1300, 0.20, False),
    "fading":     (0.12, 18,  2000, 0.50, True),   # good customers who stop shopping in 2026
    "dropped":    (0.09, 45,  1100, 0.10, True),   # weak customers who stopped long ago
    "one_time":   (0.15, 0,   1200, 0.00, True),   # joined, bought once, never came back
}


def join_date():
    # More members joined early in the program, with a steady flow of new members after.
    days = (END - START).days
    frac = rng.beta(1.2, 2.2) if rng.random() < 0.55 else rng.random()
    return START + pd.Timedelta(days=int(days * frac))


def churn_date(profile, joined):
    if profile == "fading":
        lo, hi = pd.Timestamp("2026-03-01"), pd.Timestamp("2026-08-15")
    else:
        lo, hi = joined + pd.Timedelta(days=30), pd.Timestamp("2025-12-31")
    lo = max(lo, joined + pd.Timedelta(days=30))
    if lo >= hi:
        return hi
    return lo + pd.Timedelta(days=int(rng.integers(0, (hi - lo).days)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    names = list(PROFILES)
    shares = [PROFILES[p][0] for p in names]
    profiles = rng.choice(names, size=N_CUSTOMERS, p=shares)

    customers, txns, reds = [], [], []
    tid = rid = 1

    for i, prof in enumerate(profiles, start=1):
        _, gap, basket, redeem_p, churns = PROFILES[prof]
        cid = f"C{i:05d}"
        joined = join_date()
        if prof == "one_time":
            stop = joined + pd.Timedelta(days=7)
        else:
            stop = churn_date(prof, joined) if churns else END
        channel_pref = rng.choice(CHANNELS, p=[0.5, 0.35, 0.15])

        customers.append({
            "customer_id": cid,
            "join_date": joined.date(),
            "city": rng.choice(CITIES, p=CITY_W),
            "age_group": rng.choice(["18-24", "25-34", "35-44", "45-54", "55+"], p=[0.18, 0.36, 0.25, 0.13, 0.08]),
            "gender": rng.choice(["Female", "Male"], p=[0.52, 0.48]),
            "preferred_channel": channel_pref,
        })

        balance = 0
        d = joined + pd.Timedelta(days=int(rng.integers(0, 7)))
        cust_gap = gap * rng.uniform(0.7, 1.3)          # each member has their own rhythm
        while d <= min(stop, END):
            cat = rng.choice(CATEGORIES, p=CAT_W)
            amount = round(float(basket * CAT_PRICE[cat] * rng.lognormal(0, 0.45)), 2)
            pts = int(amount * POINTS_PER_RUPEE)
            balance += pts
            channel = channel_pref if rng.random() < 0.7 else rng.choice(CHANNELS)
            txns.append({
                "transaction_id": f"T{tid:07d}", "customer_id": cid, "transaction_date": d.date(),
                "category": cat, "channel": channel, "amount_inr": amount, "points_earned": pts,
            })
            tid += 1

            if balance >= MIN_REDEEM and rng.random() < redeem_p * 0.35:
                redeem = int(balance // MIN_REDEEM) * MIN_REDEEM
                redeem = min(redeem, 2000)
                balance -= redeem
                rdate = d + pd.Timedelta(days=int(rng.integers(0, 5)))
                if rdate <= END:
                    reds.append({
                        "redemption_id": f"R{rid:06d}", "customer_id": cid, "redemption_date": rdate.date(),
                        "reward_type": rng.choice(REWARDS, p=REWARD_W), "points_redeemed": redeem,
                    })
                    rid += 1
                else:
                    balance += redeem

            # slow down a little before churning, like real customers do
            slow = 1.6 if churns and (stop - d).days < 60 else 1.0
            if prof == "one_time":
                break
            d += pd.Timedelta(days=max(1, int(rng.exponential(cust_gap * slow))))

    pd.DataFrame(customers).to_csv(OUT / "customers.csv", index=False)
    pd.DataFrame(txns).to_csv(OUT / "transactions.csv", index=False)
    pd.DataFrame(reds).to_csv(OUT / "redemptions.csv", index=False)
    print(f"customers: {len(customers):,} | transactions: {len(txns):,} | redemptions: {len(reds):,}")


if __name__ == "__main__":
    main()
