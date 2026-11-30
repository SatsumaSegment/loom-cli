# PulseSplit — Team Expense & Split Tracker
A local-first web application for tracking shared group expenses, calculating fair settlements, and exporting clean summaries. Designed as a self-contained single-page application that a coding agent can implement cleanly from this specification.

## Core Features
**Group & Member Management**

Create a named expense group (e.g., "Weekend Trip").

Add and remove members with unique display names. Prevent deleting a member who still participates in recorded expenses unless reassigned or confirmed.

Persist all state automatically in localStorage, with a "Reset Demo Data" action that loads realistic sample group data.

Expense Entry & Splitting

Add an expense with:

Title (non-empty string)

Amount (positive number, formatted to 2 decimal places)

Paid By (select from current group members)

Split Mode:

Equal split across a selected subset of members (defaults to all members).

Exact amounts per selected member (validates that individual shares sum to the total amount within 0.01).

Percentage split per selected member (validates that percentages sum to 100% within 0.01).

Date (defaults to today's ISO date YYYY-MM-DD) and optional Category (Food, Transport, Lodging, Activities, Other).

Edit or delete existing expenses and immediately recalculate balances.

**Balance & Settlement Engine**

Compute each member's net balance (totalPaid - totalOwed), where positive means owed money and negative means owing money.

Generate a minimal-transfer settlement plan (greedy creditor/debtor matching) showing From -> To: $Amount transfers that settle all balances to zero.

Display clear validation or rounding-remainder notices if penny adjustments are applied so transfers sum to the exact expense total.

**Filtering, Summary & Export**

Filter the expense list by member (involved or paid by), category, or search text.

Show summary cards: Total Group Spend, Expense Count, and Outstanding Settlements.

Export current group data as a downloadable JSON backup and import a previously exported JSON file (with schema validation and error feedback).

**Suggested Architecture & Tech Stack**
Frontend: Vanilla HTML5, CSS3, and modern ES modules (or React + Vite / TypeScript if preferred by the agent). No backend server required.

## Suggested File Layout:

```Plaintext
pulsesplit/
├── index.html
├── src/
│   ├── main.js          # App entry, event wiring, render loop
│   ├── state.js         # State store, localStorage persistence, demo seed
│   ├── ledger.js        # Split validation, net balances, settlement solver
│   ├── io.js            # JSON export/import validation
│   └── styles.css       # Layout, responsive grid, forms, tables
└── tests/
    └── ledger.test.js   # Unit tests for splits and settlement calculation
Data Model
```
```JSON
{
  "groupName": "Lake Cabin Weekend",
  "currency": "USD",
  "members": [
    { "id": "m_1", "name": "Alex" },
    { "id": "m_2", "name": "Sam" },
    { "id": "m_3", "name": "Jordan" }
  ],
  "expenses": [
    {
      "id": "e_1",
      "title": "Groceries & Coffee",
      "amount": 96.00,
      "paidBy": "m_1",
      "date": "2026-11-28",
      "category": "Food",
      "splitType": "equal",
      "shares": {
        "m_1": 32.00,
        "m_2": 32.00,
        "m_3": 32.00
      }
    }
  ]
}
```
## Edge Cases & Acceptance Criteria
Zero or negative amounts: Reject amounts less than or equal to 0 or NaN with a visible inline error message.

Unbalanced custom splits: Block saving exact or percentage splits that do not match the total amount or 100%, showing the exact difference (e.g., "Shares total $94.50, expected $96.00").

Empty participant list: Require at least one member to be selected in the split.

Penny drift in equal splits: When an amount does not divide evenly (e.g., $100.00 split 3 ways -> 33.33, 33.33, 33.33), distribute remaining cents deterministically so sum(shares) === amount.

Malformed JSON import: Catch parse errors or missing required fields (members, expenses) without crashing the UI or wiping existing valid data.

Accessibility & Responsiveness: Keyboard-accessible forms and buttons, clear labels, and usable layout on both 1280px desktop and 390px mobile viewports.