# TurkeyRun: Data model (draft v0.4, proof of concept)

This starts from the whiteboard tables (CUSTOMER, ORDER_H, ORDER_D, ITEM) and
adds what the POC needs for calling, pickups, stock counts and history. Column
names on the whiteboard are noted as "board: …". Django model names are in brackets.

![Data model](images/diagram-11-data-model.png)

*Diagram source: [diagrams/11-data-model.mmd](diagrams/11-data-model.mmd).*

## "Should turkeys have their own table?"

**No.** Each size is one row in ITEM, for example `Turkey 18–20 lb`. Instead of
a text weight field, ITEM gets two **optional** number columns,
`min_weight_lb` and `max_weight_lb`. Ducks, pies and other products leave them
empty, or fill them in if they're sold by size too.

- One order can mix turkeys, ducks and pies, all as lines in ORDER_D pointing at ITEM.
- A size change just points the order line at a different item.
- Weights stored as numbers sort correctly, which makes "one size up / one size down" easy.
- Turkeys are **counted by size** (the nightly recount), not tracked one by one,
  so there's no need for a table of individual birds.

## Tables

### customer [Customer]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| first_name | text | board: FN |
| last_name | text | board: LN |
| phone | text | board: PN#. Main way to look someone up. Not unique: families share phones |
| email | text, optional | Some orders arrive by email |
| notes | text, optional | e.g. their Facebook name |
| created_at | timestamp | |

### item [Item]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| description | text | board: Desc, e.g. `Turkey 18–20 lb` |
| category | text | `turkey` in the POC |
| min_weight_lb | decimal, optional | Replaces board "Weight: Str?" |
| max_weight_lb | decimal, optional | |
| sort_order | integer | Order on screen |
| active | boolean | Hide an item without deleting it |
| notes | text, optional | board: Notes. Board "Photo?" is put off until later |

Starting data: 11 turkey sizes, 8–10 lb up to 28–30 lb. No price column: the app doesn't handle prices.

### season [Season]
| Column | Type | Notes |
|---|---|---|
| year | integer, PK | 2027 |
| first_pickup_day | date | Sun Nov 21, 2027 |
| last_pickup_day | date | Wed Nov 24, 2027 |

### order_h (one row per order) [Order]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| season_year | FK → season | |
| order_number | integer | The number the guest is given. Counts up from 1 and starts again each season. **Number + season is unique** (a database constraint) |
| customer_id | FK → customer, optional | board: cust_ID. Can be empty only for walk-ups |
| source | `phone` / `in_person` / `messenger` / `email` / `walk_up` | How the order came in |
| order_date | timestamp | board: ord_date |
| pickup_date | date | board: pickup-date. The **scheduled** day. Guests often come on another day: the app notes it but never blocks |
| status | `open` / `complete` / `cancelled` | |
| completed_at | timestamp, optional | Set when the runner clears the call |
| completed_counter | `store` / `tpt`, optional | Where the guest was served |
| notes | text, optional | |
| updated_at | timestamp | |

Orders are always picked up whole, so status is kept per order, not per line.
Wholesale is left out of the POC (see "After the POC" below).

### order_d (one row per item on an order) [OrderLine]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| order_id | FK → order_h | board: FKEY |
| item_id | FK → item | board: Item_PKEY |
| quantity | integer | board: Quantity |

### runner_call (the Turkey tent queue) [RunnerCall]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| order_id | FK → order_h | |
| counter | `store` / `tpt` | Where the runner takes it |
| status | `waiting` / `cleared` / `withdrawn` | |
| called_at | timestamp | Sets the queue order: oldest first |
| cleared_at | timestamp, optional | |

**At most one waiting call per order.** The server checks this inside the same
transaction that creates the call, and the database also enforces it with a
unique constraint on `order_id` where `status = 'waiting'` (Django `UniqueConstraint` with a condition).

### stock_count (nightly total recount) [StockCount]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| item_id | FK → item | Which size |
| quantity | integer | Total counted for that size |
| counted_at | timestamp | One recount saves all 11 sizes with the same time |
| counted_by | FK → device user | |

### history_event (the History page) [HistoryEvent]
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| at | timestamp | |
| user_id | FK → device user | Which device account (`store`, `tpt`, `tent`, `office`) |
| place | `store` / `tpt` / `turkey_tent` / `office` | From the device's setting |
| order_id | FK → order_h, optional | Empty for recounts |
| action | `order_created` / `order_edited` / `size_changed` / `order_cancelled` / `guest_here` / `guest_here_refused` / `call_withdrawn` / `cleared` / `reopened` / `recount` | |
| details | JSON | e.g. `{"from": "2 × 12–14", "to": "2 × 10–12"}` or the refusal reason |

### device user [Django's built-in User]
One account per device: `store`, `tpt`, `tent`, `office`. Managed in Django admin. History records **where** something happened (the place), which is enough. It doesn't record who.

## Stock maths

```
on_hand(S) = latest stock_count of S − quantity of S on orders completed after that count
owed(S)    = quantity of S on open orders
free(S)    = on_hand(S) − owed(S)
pull(S, D) = quantity of S on open orders with pickup_date ≤ D
```

Check that the bookkeeping balances:
- *Pickup (right day or not):* on hand and owed both drop by 1, so **free stays the same**.
- *Walk-up sale:* on hand drops by 1 and nothing was owed, so **free drops by 1**.
- *Size change from A to B:* owed(A) −1 and owed(B) +1, so **free(A) +1, free(B) −1**.
- *Reopen:* the order is no longer completed, so on hand goes back up by its
  quantity and owed goes up by the same amount. Free is unchanged.
- *Recount:* replaces the starting number. Completions from before the recount no longer count.

Before the first recount of the season, on hand and free show "—", and only owed is shown.

**Edge case:** if an order completed *before* a recount is reopened *after* it,
on hand is 1 too low until the next recount. This is rare, and History shows it.

## After the POC

- **Barn vs. tent counts** (the end-of-day check and the low-stock warning in
  the tent) need a record of every move: morning transfer, extra trips and
  returns to the barn. That would be a `stock_movement` table with `from_place`
  / `to_place`, drafted in v0.3 of this document.
- **Wholesale:** a business orders many turkeys, and each employee picks up one on their own. That breaks "picked up whole", so the likely design is a `wholesale_account` (the business) linked to one order per employee, each with its own number and pickup status. The counter → runner → clear flow then stays the same.
- **Call-back list** (optional): a small table with name, phone, size wanted, date asked, and whether they were called back.
