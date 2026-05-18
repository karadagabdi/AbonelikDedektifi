# Storage Schema

## Core Principle

Dashboard statistics should NOT be persisted directly.

Only persist:
- subscription data
- payment history
- renewal information

Dashboard values should be computed dynamically.

---

# Suggested Subscription Model

```js
{
  id: "",
  name: "",
  platform: "",
  price: 0,

  renewalDate: "",
  nextRenewalDate: "",

  lastPaymentDate: "",
  paymentStatus: "",

  paidThisMonth: false,
  renewalProcessed: false,

  deletedAfterPayment: false,
  deletedAt: "",

  createdAt: "",
  updatedAt: ""
}
```

# Suggested Payment History Model

```js
{
  paymentId: "",

  subscriptionId: "",
  subscriptionName: "",

  amount: 0,

  paymentDate: "",
  monthKey: "",

  deletedAfterPayment: false
}
```

---

# localStorage Rules

Use isolated storage keys.

Suggested keys:

- subscriptions
- paymentHistory
- settings
- archivedPayments

Avoid:
- huge monolithic storage blobs
- duplicated dashboard state

---

# Monthly Cleanup Rules

At month change:

- clear temporary monthly payment state
- archive/remove old deleted subscription references
- recalculate dashboard dynamically
