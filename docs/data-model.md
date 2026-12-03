# TurkeyRun: Data model (draft v0.3)

This starts from the whiteboard tables (CUSTOMER, ORDER_H, ORDER_D, ITEM). It
adds what calling, pickups, size changes and stock counts need. Column names on
the whiteboard are noted as "board: …".

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER_H : places
    ORDER_H ||--|{ ORDER_D : contains
    ITEM ||--o{ ORDER_D : "ordered as"
    ORDER_H ||--o{ RUNNER_CALL : "called as"
    ITEM ||--o{ STOCK_MOVEMENT : "moved as"
    ORDER_H ||--o{ STOCK_MOVEMENT : "pickup or walk-up"
    ORDER_H ||--o{ ORDER_EVENT : history
    STAFF ||--o{ ORDER_EVENT : "done by"

    CUSTOMER {
        int id PK
        string first_name
        string last_name
        string phone
    }
    ORDER_H {
        int id PK
        int order_number UK
        int customer_id FK
        date pickup_date
        string status
    }
    ORDER_D {
        int id PK
        int order_id FK
        int item_id FK
        int quantity
    }
    ITEM {
        int id PK
        string description
        decimal min_weight_lb
        decimal max_weight_lb
    }
    RUNNER_CALL {
        int id PK
        int order_id FK
        string counter
        datetime called_at
        string status
    }
    STOCK_MOVEMENT {
        int id PK
        int item_id FK
        string from_place
        string to_place
        int quantity
    }
    ORDER_EVENT {
        int id PK
        int order_id FK
        int staff_id FK
        string action
    }
    STAFF {
        int id PK
        string name
    }
    SEASON {
        int year PK
        date first_pickup_day
        date last_pickup_day
        bool packing_finished
    }
```

## "Should turkeys have their own table?"

**No.** Each size is one row in ITEM, for example `Turkey 18–20 lb`. Instead of
a text weight field, ITEM gets two **optional** number columns,
`min_weight_lb` and `max_weight_lb`. Ducks, pies and other products leave them
empty, or fill them in if they're sold by size too.

Why this keeps ITEM general enough:
- One order can mix turkeys, ducks and pies, all as lines in ORDER_D pointing at ITEM.
- A size change just points the order line at a different item.
- Weights stored as numbers sort correctly, which makes "one size up / one size down" easy.
- Turkeys are **counted by size** (the nightly packing counts), not tracked one by one, so
  there's no need for a table of individual birds.

## Tables

### customer
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| first_name | text | board: FN |
| last_name | text | board: LN |
| phone | text | board: PN#. Main way to look someone up |
| email | text, optional | Some orders arrive by email |
| notes | text, optional | e.g. their Facebook name |
| created_at | timestamp | |

### item
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| description | text | board: Desc, e.g. `Turkey 18–20 lb` |
| category | text | `turkey` in v1. Later `duck`, `pie`, … |
| min_weight_lb | decimal, optional | Replaces board "Weight: Str?" |
| max_weight_lb | decimal, optional | |
| sort_order | integer | Order on screen |
| active | boolean | Hide an item without deleting it |
| notes | text, optional | board: Notes. Board "Photo?" is put off until later |

Starting data: 11 turkey sizes, 8–10 lb up to 28–30 lb. No price column: the app doesn't handle prices.

### order_h (one row per order)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| order_number | integer, unique | The number the guest is given and says at the counter |
| customer_id | FK → customer | board: cust_ID |
| order_type | `retail` / `wholesale` | Board menu "POS" = retail. v1 is retail only |
| source | `phone` / `in_person` / `messenger` / `email` / `walk_up` | How the order came in |
| order_date | timestamp | board: ord_date |
| pickup_date | date | board: pickup-date. The **scheduled** day. Guests often come on another day: the app flags it but never blocks |
| status | `open` / `picked_up` / `cancelled` | |
| picked_up_at | timestamp, optional | |
| picked_up_counter | `store` / `tpt`, optional | Where it was actually picked up |
| picked_up_by | FK → staff, optional | |
| notes | text, optional | |
| updated_at | timestamp | |

There's no "usual counter" column. Guests can use either counter and every
turkey comes from the Turkey tent, so only the counter actually used is recorded.

The season is the year of `pickup_date`, so the same tables work year after year.

**(Assumption)** An order is picked up all at once, not in parts (requirements, question 6).

### order_d (one row per item on an order)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| order_id | FK → order_h | board: FKEY |
| item_id | FK → item | board: Item_PKEY |
| quantity | integer | board: Quantity |

### runner_call (new: the Turkey tent queue)
The counter's **Guest here** button adds a row. The runner screen shows every
`waiting` row, oldest first, and flashes when a new one appears.

| Column | Type | Notes |
|---|---|---|
| id | integer, PK | Always goes up, so the runner screen can tell a new call by its id |
| order_id | FK → order_h | |
| counter | `store` / `tpt` | Where the runner takes it |
| called_at | timestamp | Sets the queue order |
| called_by | FK → staff | |
| status | `waiting` / `taken` / `cancelled` | |
| taken_at | timestamp, optional | When a runner tapped the card |

Rules, each checked and saved as one step:
- **Guest here** is only allowed while the order is `open` and has no other
  `waiting` or `taken` call. That catches "already picked up" or "already called"
  **before** a runner is sent.
- **Runner tap:** `UPDATE runner_call SET status = 'taken' … WHERE id = ? AND status = 'waiting'`.
  An accidental double tap changes nothing.
- **(Assumption)** The runner tap also marks the order picked up and takes the
  turkeys off the tent count (requirements, question 1).
- **Undo** at the counter puts the order back to `open` and the turkeys back in the tent count.
- **Cancel** is only possible while the call is still `waiting`.

### stock_movement (new: the running count)
Every time turkeys are counted, moved or leave, a row is added. Rows are never
edited. To fix a mistake, add a correcting row.

| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| item_id | FK → item | Which size |
| from_place | `barn` / `tent` / empty | Empty = newly packed stock coming into the system |
| to_place | `barn` / `tent` / empty | Empty = left with a guest, or written off |
| quantity | integer | |
| reason | `packed` / `morning_transfer` / `restock` / `return_to_barn` / `pickup` / `walk_up` / `undo` / `adjustment` | `packed` = a night's count (Fri / Sat / Sun) |
| order_id | FK → order_h, optional | Filled in for pickups and walk-ups |
| created_at, created_by | | |

**Stock at a place** = everything moved in − everything moved out.
**Total stock** = barn + tent. This is the automated version of today's
"count each packing night, then count down from pickups".

### order_event (new: history)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| order_id | FK → order_h | |
| at | timestamp | |
| staff_id | FK → staff | |
| device_place | `store` / `tpt` / `turkey_tent` | Comes from the device's setting |
| action | `created` / `edited` / `size_changed` / `called` / `call_cancelled` / `picked_up` / `pickup_undone` / `cancelled` | |
| details | JSON | e.g. `{"from": "14–16", "to": "16–18"}` |

### staff (new)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| name | text | |
| active | boolean | |

In Django this can be the built-in user table.

### season (new: settings for each year)
| Column | Type | Notes |
|---|---|---|
| year | integer, PK | e.g. 2027 |
| first_pickup_day | date | Sun Nov 21, 2027 |
| last_pickup_day | date | Wed Nov 24, 2027 |
| packing_finished | boolean | Until it's set, stock numbers show "counts not final" |

## Key calculations

**Free turkeys of size S** (decides whether a size change or walk-up sale can happen):

```
free(S) = total stock of S − quantity of S on open orders
```

Check that the bookkeeping balances:
- *Pickup (on the right day or not):* the turkey leaves the tent and the order
  closes. Both numbers drop by the same amount, so **free stays the same**.
- *Walk-up sale:* the turkey leaves and there was no open order for it. **Free drops by 1.**
- *Size change from A to B:* open orders for A go down by 1 and for B up by 1.
  **free(A) +1, free(B) −1.**

Until packing is finished, `total stock` is still growing, so free numbers are labelled "counts not final".

**Morning pull sheet for size S on day D.** Leftovers go back to the barn every night, so the tent starts empty:

```
bring_down(S, D) = open quantity of S scheduled for day D or earlier
```

- Orders from earlier days that are still open are included, because guests
  who missed their day often come later.
- Guests who come **early** are served from whatever is in the tent. The
  low-stock warning (requirements, S2) and a recorded `restock` trip cover the gap.
- Staff record what they **actually** brought down, which may differ from the suggestion.

**End-of-day return for size S:**

```
expected_left(S) = brought down + restocks − picked up − walk-ups   (for today, in the tent)
```

Staff enter what they actually carry back to the barn. A difference means a
pickup that wasn't recorded or a miscount, and it is flagged so it can be fixed with an `adjustment`.

**No double pickups, at the database level.** Marking picked up is one step:
`UPDATE order_h SET status = 'picked_up', … WHERE id = ? AND status = 'open'`.
If no row changes, someone else already picked it up, and the app shows who, where and when.
