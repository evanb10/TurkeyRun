# TurkeyRun: Data model (draft v0.1)

This starts from the whiteboard tables (CUSTOMER, ORDER_H, ORDER_D, ITEM). It
adds what pickups, size changes and stock tracking need. Column names on the
whiteboard are noted as "board: …".

```mermaid
erDiagram
    CUSTOMER ||--o{ ORDER_H : places
    ORDER_H ||--|{ ORDER_D : contains
    ITEM ||--o{ ORDER_D : "ordered as"
    ITEM ||--o{ STOCK_MOVEMENT : "moved as"
    ORDER_H ||--o{ STOCK_MOVEMENT : "pickup or walk-up"
    ORDER_H ||--o{ ORDER_EVENT : "history"
    STAFF ||--o{ ORDER_EVENT : "done by"
    STAFF |o--o{ ORDER_H : "picked up by"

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
        int picked_up_by FK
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
```

## "Should turkeys have their own table?"

**No.** Each size is one row in ITEM, for example `Turkey 18–20 lb`. Instead of
a text weight field, ITEM gets two **optional** number columns,
`min_weight_lb` and `max_weight_lb`. Products sold without a weight leave them empty.

Why this keeps ITEM general enough:
- Turkeys and any future product are ordered the same way (ORDER_D → ITEM).
- A size change just points the order line at a different item.
- Weights stored as numbers sort correctly, which makes "one size up / one size down" easy.
- Packaged turkeys are **counted by size**, not tracked one by one, so there's no
  need for a table of individual birds. If prices per pound are ever needed, add
  an optional `actual_weight_lb` to ORDER_D and fill it in at pickup.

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
| category | text | `turkey` for now |
| min_weight_lb | decimal, optional | Replaces board "Weight: Str?" |
| max_weight_lb | decimal, optional | |
| sort_order | integer | Order on screen |
| active | boolean | Hide an item without deleting it |
| notes | text, optional | board: Notes. Board "Photo?" is put off until later |

Starting data: 11 turkey sizes, 8–10 lb up to 28–30 lb.

### order_h (one row per order)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| order_number | integer, unique | The number the guest is given |
| customer_id | FK → customer | board: cust_ID |
| order_type | `retail` / `wholesale` | Board menu "POS" = retail. v1 is retail only |
| source | `phone` / `in_person` / `messenger` / `email` / `walk_up` | How the order came in |
| order_date | timestamp | board: ord_date |
| pickup_date | date | board: pickup-date. One of the 4 pickup days |
| usual_counter | `store` / `tpt` | The counter the order is marked for. The guest can still go to either |
| status | `open` / `picked_up` / `cancelled` | |
| picked_up_at | timestamp, optional | |
| picked_up_counter | `store` / `tpt`, optional | |
| picked_up_by | FK → staff, optional | |
| notes | text, optional | |
| updated_at | timestamp | |

The season is the year of `pickup_date`, so the same tables work year after year.

**(Assumption)** An order is picked up all at once, not in parts (see requirements, question 6).

### order_d (one row per item on an order)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | board: PKEY |
| order_id | FK → order_h | board: FKEY |
| item_id | FK → item | board: Item_PKEY |
| quantity | integer | board: Quantity |

### stock_movement (new: stock record)
Every time turkeys enter, move between places or leave, a row is added. Rows
are never edited. To fix a mistake, add a correcting row.

| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| item_id | FK → item | Which size |
| from_place | `barn` / `tent` / empty | Empty = newly packaged stock |
| to_place | `barn` / `tent` / empty | Empty = left with a guest, or written off |
| quantity | integer | |
| reason | `packaged` / `morning_transfer` / `return_to_barn` / `pickup` / `walk_up` / `adjustment` | |
| order_id | FK → order_h, optional | Filled in for pickups and walk-ups |
| created_at, created_by | | |

**Stock at a place** = everything moved in − everything moved out.

### order_event (new: history)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| order_id | FK → order_h | |
| at | timestamp | |
| staff_id | FK → staff | |
| device_place | `store` / `tpt` / `back_room` | Comes from the device's setting |
| action | `created` / `edited` / `size_changed` / `sent_to_runner` / `picked_up` / `cancelled` | |
| details | JSON | e.g. `{"from": "14–16", "to": "16–18"}` |

### staff (new)
| Column | Type | Notes |
|---|---|---|
| id | integer, PK | |
| name | text | |
| active | boolean | |

## Key calculations

**Free turkeys of size S** (decides whether a size change or walk-up sale can happen):

```
free(S) = stock of S in barn + tent − quantity of S on open orders
```

Check that the bookkeeping balances:
- *Pickup:* the turkey leaves the tent and the order closes. Both numbers drop
  by the same amount, so **free stays the same**.
- *Walk-up sale:* the turkey leaves and there was no open order for it. **Free drops by 1.**
- *Size change from A to B:* open orders for A go down by 1 and for B up by 1.
  **free(A) +1, free(B) −1.**

**Morning pull sheet for size S on day D:**

```
bring_down(S, D) = max(0, open quantity of S due on day D or earlier − stock of S in tent)
```

Whether orders from earlier days count depends on what happens to orders nobody
picks up (requirements, question 2). The sum works whether leftovers stay in the
tent overnight or go back to the barn, as long as moves back to the barn are recorded.

**Marking picked up never double-counts.** It is one database step:
`UPDATE order_h SET status = 'picked_up', … WHERE id = ? AND status = 'open'`.
If no row changes, someone else already picked it up, and the app shows who, where and when.
