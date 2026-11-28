# Business Requirements Document
## At-Risk Member Win-Back Campaign

| | |
|---|---|
| **Project** | LoyaltyIQ – Customer Loyalty & Retention Intelligence |
| **Prepared by** | Vaishnavi Varma |
| **Version** | 1.0 |
| **Date** | November 2026 |
| **Status** | Draft for review |

---

### 1. Background

The loyalty program has 3,000 members. Members earn 1 point for every Rs.100 they spend, and can redeem points for rewards once they have 500 points. Analysis of 22 months of data (Jan 2025 – Oct 2026) showed that the program depends heavily on a small group of members, and that a meaningful number of good members are quietly drifting away.

### 2. Problem Statement

**429 members (about 15% of members who have made a purchase) are showing signs of leaving.** They have been away from the store for more than twice their own normal gap between purchases (a median of 132 days, about 5.5 times their usual gap).

These members spent **Rs.1.31 crore in the last 12 months**. 208 of them are high-value members (Rs.40,000+ lifetime spend) who alone spent **Rs.90.9 lakh** in the last 12 months.

Today there is no process to spot these members early or to bring them back. By the time someone notices, they are already lost.

### 3. Key Findings from the Analysis

| # | Finding | Why it matters |
|---|---|---|
| 1 | Champions are 25.9% of buyers but bring 63.0% of revenue | Losing even a few top members has a big revenue impact |
| 2 | 429 members are at risk; they hold 128,454 unredeemed points | Unused points are a ready reason to contact them |
| 3 | Members who have redeemed at least once spend 6.8x more and 83.7% of them are still active (vs 55.6% for non-redeemers) | Getting members to redeem is linked with loyalty (this is a correlation, not proof that redeeming causes loyalty) |
| 4 | Discount Vouchers are the most used reward (45.5% of points redeemed) | The offer should use the reward members already prefer |

### 4. Business Objectives

1. Bring back at least **15%** of targeted at-risk members within **60 days** of the campaign starting.
2. Retain at least **Rs.13.6 lakh** in yearly revenue (15% of the Rs.90.9 lakh from high-value at-risk members).
3. Prove the campaign works by comparing it against a **control group** that does not receive the offer.
4. Replace the current manual monthly process with an **automatic daily** process.

### 5. Scope

**In scope**
- Daily identification of at-risk members
- Personalised win-back offer through the member's preferred channel (Mobile App, Email/Website, In-Store SMS)
- Automatic bonus points credit after a qualifying purchase
- Control group for measurement
- Campaign tracking dashboard

**Out of scope**
- Changes to the existing points earn rate or tier rules
- New reward types
- Members who have never made a purchase

### 6. Stakeholders

| Stakeholder | Role / Interest |
|---|---|
| Loyalty Program Manager | Owns the campaign and its results |
| Marketing Team | Creates and sends the offer messages |
| Data / Analytics Team | Maintains the at-risk scoring logic and dashboard |
| Development Team | Builds the daily job, offer engine and points credit |
| QA Team | Tests eligibility rules and points credit |
| Members | Receive the offer |

### 7. Offer Design

- **Offer:** "We miss you" – earn **250 bonus points** on the next purchase within 30 days, plus a reminder of the member's current points balance.
- **Value of a point:** 1 point = Rs.1 when redeemed.
- **Estimated cost:** about Rs.250 per member who returns. If 15% of the 429 members return (about 64 members), the bonus points cost about **Rs.16,000**, against a revenue opportunity of Rs.13.6 lakh.

### 8. Business Rules

| ID | Rule |
|---|---|
| BR-01 | A member is **at risk** when: they have made at least 4 purchases, AND days since last purchase > 2 × their average days between purchases, AND days since last purchase is between 46 and 240. |
| BR-02 | Members away for more than 240 days are treated as **lost** and are not part of this campaign. |
| BR-03 | Members who have opted out of marketing, or received any campaign in the last 30 days, are excluded. |
| BR-04 | 10% of eligible members are randomly placed in a **control group** and receive no offer. |
| BR-05 | The offer is valid for **30 days** from the day it is sent. |
| BR-06 | A **qualifying purchase** is any purchase of Rs.500 or more within the offer window. |
| BR-07 | Bonus points are credited within **24 hours** of the qualifying purchase. |
| BR-08 | A member can receive this offer **once every 90 days**. |
| BR-09 | High-value members (Rs.40,000+ lifetime spend) are contacted first. |

### 9. User Stories and Acceptance Criteria

**US-01 – Identify at-risk members automatically**
*As a Loyalty Program Manager, I want at-risk members to be identified every day, so that I can act before they are lost.*

- **Given** the daily job runs at 6:00 AM, **when** a member meets rule BR-01, **then** they are added to the at-risk list with their value band (High / Medium / Low).
- **Given** a member has been away for more than 240 days, **when** the job runs, **then** they are not added to the list.
- **Given** a member makes a purchase, **when** the job runs the next day, **then** they are removed from the at-risk list.

**US-02 – Receive a personalised win-back offer**
*As an at-risk member, I want a personal offer that shows my points balance, so that I have a clear reason to come back.*

- **Given** a member is on the at-risk list and not in the control group, **when** the campaign runs, **then** they receive the offer on their preferred channel.
- **Given** the offer is sent, **then** the message shows the member's name, current points balance, the 250 bonus points and the expiry date.
- **Given** the member has opted out of marketing, **then** no message is sent.

**US-03 – Get bonus points after returning**
*As a returning member, I want my bonus points added automatically, so that I don't have to claim them.*

- **Given** a member received the offer, **when** they make a purchase of Rs.500 or more within 30 days, **then** 250 bonus points are credited within 24 hours.
- **Given** the purchase is below Rs.500 or after 30 days, **then** no bonus points are credited.
- **Given** bonus points are credited, **then** the member gets a confirmation message and the points appear in their balance.

**US-04 – Measure the real impact**
*As a Marketing Analyst, I want a control group that does not get the offer, so that I can measure how many members came back because of the campaign.*

- **Given** the eligible list is ready, **when** the campaign runs, **then** 10% of members are randomly assigned to the control group.
- **Given** 60 days have passed, **then** the reactivation rate of the offer group and the control group can be compared side by side.

**US-05 – Track campaign performance**
*As a Loyalty Program Manager, I want a dashboard showing campaign results, so that I can decide whether to continue it.*

- **Given** the campaign is live, **then** the dashboard shows: members targeted, members reactivated, reactivation rate (offer vs control), revenue from returning members and bonus points cost.
- **Given** I select a value band or city, **then** all numbers filter accordingly.
- **Given** the data refreshes daily, **then** the dashboard shows the last refresh date.

### 10. Process Flow

**As-Is (current process, assumed for a typical retailer)**

```mermaid
flowchart TD
    A[Month end] --> B[Marketing exports all customers to Excel]
    B --> C[Manually filters customers with no purchase in 90 days]
    C --> D[Sends the same generic email to everyone on the list]
    D --> E[No tracking of who returned]
    E --> F[Many good members already lost by the time they are contacted]
```

**To-Be (proposed process)**

```mermaid
flowchart TD
    A[Daily job at 6:00 AM] --> B[Calculate each member's recency and normal purchase gap]
    B --> C{Meets at-risk rule BR-01?}
    C -- No --> Z[No action]
    C -- Yes --> D{Opted out or contacted in last 30 days?}
    D -- Yes --> Z
    D -- No --> E{Random 10% control group?}
    E -- Yes --> F[Control group: no offer, tracked for comparison]
    E -- No --> G[Send personalised offer on preferred channel]
    G --> H{Purchase of Rs.500+ within 30 days?}
    H -- Yes --> I[Credit 250 bonus points within 24 hours]
    I --> J[Mark member as reactivated]
    H -- No, day 15 --> K[Send one reminder]
    K --> H
    H -- No, day 30 --> L[Offer expires, mark not reactivated]
    J --> M[Results shown on campaign dashboard]
    L --> M
    F --> M
```

### 11. Success Metrics (KPIs)

| KPI | Target |
|---|---|
| Reactivation rate (offer group) | ≥ 15% within 60 days |
| Uplift vs control group | ≥ 5 percentage points |
| Revenue from reactivated members | ≥ Rs.13.6 lakh yearly run-rate |
| Bonus points cost per reactivated member | ≤ Rs.300 |
| Share of reactivated members who buy again within 90 days | ≥ 50% |

### 12. Assumptions

- Member contact details and channel preferences are accurate.
- 1 point = Rs.1 redemption value.
- Purchase data is available in the system by the next morning.
- The analysis uses a simulated dataset modelled on a retail loyalty program.

### 13. Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Members ignore the message | Use the member's preferred channel and send one reminder on day 15 |
| Members return only for the bonus and leave again | Track repeat purchase within 90 days (KPI) |
| Too many messages annoy members | 30-day contact gap and 90-day offer limit (BR-03, BR-08) |
| Hard to prove the campaign worked | 10% control group (BR-04) |
