# System Rules

## Project Type

This is NOT a simple CRUD subscription application.

This project is:

- subscription payment tracker
- recurring billing dashboard
- monthly financial tracking system

The entire system must work based on:

- real payment events
- renewal lifecycle
- current month calculations
- payment history
- computed dashboard state

---

# Tech Stack

- HTML
- CSS
- Vanilla JavaScript
- localStorage

Do NOT introduce:
- React
- Vue
- Angular
- TypeScript
unless explicitly requested.

---

# Architecture Rules

Prefer:

- modular functions
- reusable utilities
- computed state
- derived calculations
- normalized storage
- isolated rendering logic

Avoid:

- duplicated counters
- manually synced statistics
- tightly coupled UI logic
- unnecessary global state
- duplicated rendering logic

---

# Important State Rule

Dashboard values must NEVER be manually persisted.

Dashboard values should always be:
- dynamically computed
- derived from payment history/state

---

# UI Preservation Rules

Do NOT:
- redesign entire homepage
- rewrite working layouts
- change visual hierarchy unnecessarily

Preserve:
- dark theme
- current card system
- existing navigation structure

Only improve:
- logic
- synchronization
- UX polish
- rendering behavior

---

# Implementation Rules

Before coding:

1. Analyze existing architecture
2. Explain what will change
3. Identify possible side effects
4. Implement carefully
5. Avoid breaking existing features

After implementation:

Review for:
- duplicated logic
- date bugs
- localStorage inconsistencies
- broken synchronization
- rendering duplication
