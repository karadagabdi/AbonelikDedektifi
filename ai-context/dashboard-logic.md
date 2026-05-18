# Dashboard Logic

## Core Rule

The dashboard must work based on:
"payment happened this month"

NOT:
"subscription exists"

This is the most important rule in the system.

---

# Monthly Expense Logic

Monthly Expense =
sum of subscriptions whose payments happened during current month.

Do NOT include:
- unpaid renewals
- future renewals
- theoretical totals

Example:

Paid:
- Netflix = 200
- Spotify = 300

Upcoming unpaid:
- YouTube = 150

Monthly Expense must show:
500

NOT:
650

---

# Active Subscriptions

Active subscriptions =
subscriptions paid during current month.

NOT:
all existing subscriptions.

---

# Upcoming Subscriptions

Upcoming subscriptions =
subscriptions:
- renewing this month
- but not paid yet

---

# Dynamic Payment Transition

After successful payment:

1. Remove subscription from Upcoming
2. Add subscription to Active
3. Add amount to Monthly Expense
4. Add subscription to Recent Subscriptions

All dashboard sections must synchronize automatically.

---

# Recent Subscriptions

Recent subscriptions:
- current month only
- latest paid subscriptions
- sorted descending by payment date
- maximum 3 items

If:
- 1 payment exists → show 1
- 2 payments exist → show 2
- 3+ payments exist → show latest 3

---

# Recent Subscriptions Empty State

If no payments happened this month:

Show empty state.

Message:
"Henüz bu ay satın alınmış aboneliğiniz bulunmamaktadır."

Subtitle:
"İlk yenileme gerçekleştiğinde burada görünecektir."

Use modern minimal icon.

---

# Monthly Expense Detail Screen

Clicking Monthly Expense card must show:
- all subscriptions paid during current month
- including deleted subscriptions

---

# Deleted Subscription Rule

If subscription:
- was paid
- then deleted later

it must:
- remain visible inside current month expense history
- still count toward Monthly Expense

Deleted subscription should display:
- Deleted badge
or similar indicator.

At new month:
- deleted temporary payment history can reset.

---

# Monthly Reset Rules

Every new month:

Reset:
- Monthly Expense
- Active Subscriptions
- Recent Subscriptions

Recalculate:
- Upcoming subscriptions

Clear:
- previous temporary payment state

---

# Filtering Rules

Paid Filter:
- subscriptions paid during current month

Unpaid Filter:
- subscriptions renewing this month but unpaid

---

# Date Logic Rules

All calculations must use:
- current month
- current year
- actual payment dates
- renewal dates

Avoid:
- static counters
- hardcoded month logic
