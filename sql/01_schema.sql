-- LoyaltyIQ: database schema (SQLite)
-- Three source tables from the loyalty program.

DROP TABLE IF EXISTS redemptions;
DROP TABLE IF EXISTS transactions;
DROP TABLE IF EXISTS customers;

CREATE TABLE customers (
    customer_id        TEXT PRIMARY KEY,
    join_date          DATE NOT NULL,
    city               TEXT,
    age_group          TEXT,
    gender             TEXT,
    preferred_channel  TEXT
);

CREATE TABLE transactions (
    transaction_id     TEXT PRIMARY KEY,
    customer_id        TEXT NOT NULL REFERENCES customers(customer_id),
    transaction_date   DATE NOT NULL,
    category           TEXT,
    channel            TEXT,
    amount_inr         REAL NOT NULL,
    points_earned      INTEGER NOT NULL
);

CREATE TABLE redemptions (
    redemption_id      TEXT PRIMARY KEY,
    customer_id        TEXT NOT NULL REFERENCES customers(customer_id),
    redemption_date    DATE NOT NULL,
    reward_type        TEXT,
    points_redeemed    INTEGER NOT NULL
);

CREATE INDEX idx_txn_customer ON transactions(customer_id);
CREATE INDEX idx_txn_date     ON transactions(transaction_date);
CREATE INDEX idx_red_customer ON redemptions(customer_id);
