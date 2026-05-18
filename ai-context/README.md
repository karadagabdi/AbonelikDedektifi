# AI Context System

This folder contains all persistent AI context and business rules for the project.

Purpose:
- keep Claude consistent
- prevent architecture drift
- preserve business logic
- avoid duplicated explanations
- improve maintainability

Main workflow:

1. Ask Claude to read required context files
2. Give isolated feature task
3. Implement carefully
4. Review/refactor after implementation

Example:

Read:
- /ai-context/system-rules.md
- /ai-context/dashboard-logic.md

Now implement Monthly Expense detail modal only.
