# TurkeyRun: Proof-of-concept plan (v0.1)

- **Status:** plan for review. No code yet.
- **Goes with:** [Requirements](requirements.md) · [Data model](data-model.md)
- **Mockups are wireframes:** they show what goes where, not the final look.

---

## 1. What the POC has to prove

That one shared system, running on the farm machine, can replace both paper
binders and the shouting, on 3 iPads at the same time.

| # | Success test | How it's checked |
|---|---|---|
| P1 | An order entered anywhere can be found on every device by number, name or phone | Dry run |
| P2 | **Guest here** at a counter shows up on the Turkey tent iPad within **3 seconds** | Dry run, with a stopwatch |
| P3 | Once a runner clears a call, the order is **complete everywhere**, and a second **Guest here** for it is refused with where and when | Automated test + dry run |
| P4 | Two taps at the same moment (two counters, or a double tap) never both succeed | Automated test that runs both at once |
| P5 | After a recount, the on hand / owed / free numbers match a hand calculation | Automated test + dry run |
| P6 | Every action can be looked up on the **History** page | Dry run |
| P7 | Searching 3,000 practice orders takes under 2 seconds on an iPad | Dry run with fake data |

## 2. Scope

| In the POC | Not in the POC (later) |
|---|---|
| Hamburger menu: New Order, Orders, Runner Queue, Inventory, History | Wholesale orders, Analytics |
| Turkeys only, 11 sizes (8–10 lb up to 28–30 lb) | Ducks, pies and other products (the data model already allows them) |
| Order numbers counting up from 1 | Prices and payment (not wanted at all) |
| Guest here → Runner Queue → runner **Clear** = order complete | Slow radiating glow (and maybe a sound) for new calls on the runner screen |
| Size change and walk-up sale, using live free counts | Barn vs. tent counts: end-of-day check, low-stock warning in the tent |
| Nightly total recount and live stock by size | Call-back list (an optional feature for later) |
| Morning pull sheet, printable | Polished design and iPad-specific layout |
| History log, reviewable by counter staff: records **where** each action happened | Per-person names in History (not needed: where is enough) |
| One login per device, nightly backup, Docker | HTTPS (the POC runs plain HTTP on the farm's own Wi-Fi) |

## 3. Architecture

### 3.1 The system

![System architecture](images/diagram-01-system-architecture.png)

- **All local.** Everything runs on the farm machine and is reached over the
  farm Wi-Fi. Nothing depends on the internet, and no customer data leaves the farm.
- **One Docker container** holds the web server (Gunicorn) and the Django app.
  The database is a single SQLite file on a mounted folder, so it survives the
  container being rebuilt.
- **A nightly backup** copies the database file to a USB drive or a second
  computer, using SQLite's own backup command so the copy is never half-written.
- **The farm machine** also has a browser, for typing in orders and for admin.

### 3.2 Inside the app

![App architecture](images/diagram-02-app-architecture.png)

Key decisions:

| Decision | Choice | Why |
|---|---|---|
| Pages | Built on the server (Django templates). **htmx** reloads parts of a page | No separate JavaScript app to build or maintain |
| Live updates | **Polling.** The Runner Queue asks every 2 s; other pages refresh when used | With 3 devices this is light work, and it's much simpler than WebSockets. It also recovers by itself after a Wi-Fi blip |
| Business rules | All in `services.py`. Each rule runs as **one database transaction** with a conditional update | Two taps at once can't both succeed (P3, P4). The rules are easy to test without a browser |
| Database | SQLite in WAL mode, with Django's `transaction_mode: "IMMEDIATE"` and a busy timeout | WAL lets several devices read while one writes. IMMEDIATE avoids "database is locked" errors when two writes collide |
| Logins | Django's built-in login, **one account per device**: `store`, `tpt`, `tent`, `office` | 2 readers share each iPad, so personal logins would get in the way. History records which place did what, and that is enough |
| Device place | Each device picks Store / TPT / Turkey tent / Office once, and it's remembered | Lets "Guest here" record the counter and History record the place, with no extra taps |
| htmx file | Kept inside the project, not loaded from the internet | Works even if the farm's internet is down |
| Times | Stored in UTC and shown in the farm's time zone, New York (US Eastern) | Django's standard, and avoids clock-change surprises |

### 3.3 Code layout

Files marked *(step N)* come in that build step. Everything else exists now.

```
TurkeyRun/
├── compose.yaml            # one service: web. The database is in the turkeyrun-data volume
├── Dockerfile
├── docker-entrypoint.sh    # applies database migrations, then starts Gunicorn
├── .env.example            # farm settings: the machine's address, time zone, port
├── requirements.txt        # Django, gunicorn, whitenoise (serves the CSS and htmx)
├── manage.py
├── turkeyrun/              # project settings and URLs
│   ├── devices.py          # device place: Store / TPT / Turkey tent / Office, kept in a signed cookie
│   ├── views.py            # home, device-place picker, health check, placeholder pages
│   └── tests.py
├── orders/                 # the New Order, Orders, Runner Queue and History pages
│   ├── models.py           # Item, Season. (steps 2–5) Customer, Order, OrderLine,
│   │                       # RunnerCall, HistoryEvent
│   ├── migrations/0002_seed_sizes_and_2027_season.py  # the 11 turkey sizes and the 2027 season
│   ├── admin.py            # sizes and seasons in Django admin (office login)
│   ├── services.py         # (steps 2–5) create_order, change_size, guest_here, clear_call,
│   │                       # withdraw_call, cancel_order, reopen_order
│   ├── views.py, urls.py   # (step 2)
│   ├── templates/orders/   # (step 2)
│   ├── management/commands/
│   │   ├── create_device_accounts.py  # the store, tpt, tent and office logins
│   │   └── make_fake_orders.py        # (step 6)
│   └── tests/
├── inventory/              # (step 4) the Inventory page
│   ├── models.py           # StockCount
│   ├── services.py         # record_recount, stock_by_size, pull_sheet
│   ├── views.py, urls.py
│   ├── templates/inventory/
│   └── tests/
├── templates/              # base.html (top bar, ☰ menu, device badge), login, device picker
├── static/                 # css/app.css, vendor/htmx-2.0.11.min.js
├── scripts/backup.sh       # (step 6)
└── docs/                   # this plan, requirements, data model, diagrams, mockups
```

## 4. How the season and each day run

### 4.1 The season

![Season timeline](images/diagram-03-season-timeline.png)

For 2027: packing nights are **Fri Nov 19, Sat Nov 20 and Sun Nov 21**. Pickups
run **Sun Nov 21 to Wed Nov 24**, and Thanksgiving is Thu Nov 25.

- The app **doesn't block** new orders during packing. Staff already know to
  ask people to call back. Once a count is in, the free numbers show which sizes
  can still be promised.
- **Sunday pickups** are few, and they come from what was already packed on
  Friday and Saturday. The runner queue works the same whether the runner
  fetches from the barn or from the Turkey tent.

### 4.2 Each pickup day

![Daily stock cycle](images/diagram-04-daily-stock-cycle.png)

- **Recount** after the day's pickups have finished and the leftovers are back
  in the barn. If a runner clears a call while someone is counting, that turkey
  could be counted and also subtracted, so it would be counted twice.
- The **pull sheet** is the open orders for today or earlier, by size. The tent
  starts empty every morning, so nothing needs subtracting.

## 5. Flows

### 5.1 Taking an order

![Order entry flow](images/diagram-05-order-entry.png)

### 5.2 Pickup

![Pickup flow](images/diagram-06-pickup-flow.png)

The same pickup step by step, showing which device talks to the server and when:

![Pickup sequence](images/diagram-07-pickup-sequence.png)

### 5.3 Size change and walk-up sale

| Size change | Walk-up sale |
|---|---|
| ![Size change flow](images/diagram-09-size-change.png) | ![Walk-up flow](images/diagram-10-walk-up.png) |

### 5.4 The states an order and a call go through, and the rules

![Order and call states](images/diagram-08-state-machines.png)

Every rule runs on the server as one transaction, so whatever the iPad shows,
the server has the final say.

| Action | Who | Only allowed when | What it does |
|---|---|---|---|
| Save new order | Anyone | — | Gives the next order number for the season, logs it |
| **Guest here** | Counter | The order is **open** and has no **waiting** call | Creates a waiting call for this counter, logs it |
| Guest here, refused | Counter | Otherwise | Shows why: completed when and where, or already waiting at which counter. The refusal is logged too |
| **Clear** | Runner | The call is still **waiting** | Call becomes cleared, the order becomes **complete** (with time and counter), stock goes down, logs it |
| Withdraw call | Counter | The call is still **waiting** | Call becomes withdrawn, logs it |
| Change size | Counter or office | The order is open, has no waiting call, and the new size has enough free | Changes the order lines, logs the old and new sizes |
| Cancel order | Counter or office | The order is open and has no waiting call | Order becomes cancelled, logs it |
| Reopen | Counter or office | The order is complete | Order goes back to open, its turkeys count as in stock again, logs it |
| Recount | Office | Any time | Saves a new total for every size, logs it |

## 6. Data

![Data model](images/diagram-11-data-model.png)

Full table-by-table details are in [data-model.md](data-model.md). The stock maths:

```
on_hand(S) = last recount of S − turkeys of S on orders completed since that recount
owed(S)    = turkeys of S on open orders
free(S)    = on_hand(S) − owed(S)
pull(S, D) = turkeys of S on open orders scheduled for day D or earlier
```

Worked example (size 18–20, matching the Inventory mockup): Sunday-night
recount **470**, completed since **85**, so on hand is **385**. Open orders owe
**379**, so **6** are free. A pickup on any day leaves free unchanged, because on hand
and owed both drop by 1. A walk-up sale lowers free by 1. Changing a guest from
18–20 to 20–22 raises free for 18–20 by 1 and lowers free for 20–22 by 1.

## 7. Screens (pages under the ☰ menu)

The mockups show one consistent practice day: Monday, Nov 22, 2027. The names
are invented, and the phone numbers use the fictional 555-01xx range.

### Menu
![Menu](images/mockup-01-menu.png)
- Five pages in the POC. Wholesale and Analytics are shown greyed out as "later".
- The bottom of the menu shows which place this device is set to, with a way to change it.

### New Order (mostly the office or the store)
![New Order](images/mockup-02-new-order.png)
- Typing a phone number finds an existing customer, so returning families aren't typed in twice.
- "Free now" appears once a packing count exists. The order number is given when the order is saved.

### Orders (counters)
![Orders](images/mockup-03-orders.png)
- One search box for number, name or phone, across **all** days. Orders for a
  different day get a note but are never blocked.
- **Guest here** is the main button. Change size, Edit and Cancel are next to it.

When the order was already picked up, the button is refused, with where and when:
![Guest here refused](images/mockup-04-guest-here-refused.png)

### Change size (from an order)
![Change size](images/mockup-07-size-change.png)
- Every size is listed with its free count. Sizes without enough free can't be picked.

### Runner Queue (Turkey tent iPad)
![Runner Queue](images/mockup-05-runner-queue.png)
- Oldest call first. The size range is the biggest thing on the card, then
  which counter to take it to, then the order number.
- Tapping **Clear** completes the order and removes the card from every device.
- The POC only refreshes the list. The **slow radiating glow** for new calls comes after the POC.

### Inventory (office)
![Inventory](images/mockup-06-inventory.png)
- **Stock by size**: last recount, completed since, on hand, owed, free.
  "Enter recount" opens one box for each of the 11 sizes.
- **Pull sheet** for any pickup day, printable.

### History (anyone, mainly counter staff)
![History](images/mockup-08-history.png)
- Newest first. Filter by order number, day, place and action. Tapping an order
  number shows that order's full history.

## 8. Build steps

Each step ends with something that can be tried on a real iPad.

| Step | What gets built | Done when |
|---|---|---|
| 1. Skeleton | Django project, Docker setup, SQLite settings, login, base page with ☰ menu, device-place picker, the 11 sizes and the 2027 season loaded | All 3 iPads log in over the farm Wi-Fi and see the menu, each showing its place |
| 2. Orders | Customer, Order and OrderLine tables. New Order (with existing-customer lookup), Orders search and detail, edit, cancel, order numbering, history records | An order typed on the farm machine can be found on an iPad by number, name or phone |
| 3. Pickup loop | RunnerCall table, Guest here (and refusals), Runner Queue with 2-second refresh, Clear, Withdraw, walk-up | P2, P3 and P4 pass |
| 4. Inventory | StockCount table, recount entry, stock by size, free counts in New Order and Change size, pull sheet with print view | P5 passes |
| 5. History | History page with filters, per-order history, Reopen | P6 passes. Every action from steps 2–4 shows up |
| 6. Ready for a trial | Automated tests, a `make_fake_orders` command, backup script, dry-run checklist | Section 9's dry run passes, P1 and P7 included |

## 9. Testing

**Automated tests** (Django's test runner) on the rules in `services.py`:
- Guest here: refused when the order is complete, cancelled, or already waiting.
- Clear: works only once. Clearing completes the order and lowers on hand.
- **Two at once:** two threads press Guest here, or Clear, on the same order at
  the same moment, and exactly one succeeds.
- Change size: blocked while a call is waiting, and blocked when there aren't
  enough free. Free moves by the right amount.
- Stock maths: recount, then pickups, walk-ups, reopen, then another recount,
  checked against numbers worked out by hand.
- Pull sheet: includes earlier days' open orders, leaves out complete and cancelled ones.
- Order numbers: 1, 2, 3, … with no repeats, starting again for a new season.

**Dry run on the farm** (before the season):
1. **Wi-Fi walk test:** load the Runner Queue on an iPad in the store, the TPT
   and the Turkey tent, and in the spots where people actually stand.
2. Load 3,000 fake orders and enter a fake recount.
3. Four people work two counters and the tent for 100 scripted pickups,
   including wrong-day guests, size changes, walk-ups and a deliberate
   double "Guest here".
4. Check the stock page against a hand count of the practice turkeys or tickets.
5. Unplug the farm machine mid-run, start it again, and check that nothing was lost.
6. Restore last night's backup onto a second computer and check that it opens.

## 10. Risks and how the plan handles them

| Risk | What's done about it |
|---|---|
| Patchy Wi-Fi in a tent | Walk test in the dry run. Add an access point or mesh unit if needed. Print the pull sheet and order list each morning as a paper backup |
| Farm machine sleeps, updates or loses power | Turn off sleep and auto-updates for the season, use a battery backup, set Docker to restart the app automatically, keep nightly backups |
| Turkey tent iPad screen locks | Auto-Lock set to Never, kept plugged in, Guided Access to keep the queue page on screen |
| "Database is locked" errors | WAL + IMMEDIATE transactions + busy timeout. About 750 pickups a day is a few thousand small writes, on average far fewer than one a second |
| Plain HTTP on the Wi-Fi | iPads and the farm machine go on the staff network, kept apart from any customer Wi-Fi. HTTPS is planned for v1 |
| Recount done while pickups are still happening | Plan says to recount after pickups end. The stock page shows the time of the last count |

## 11. Decisions so far

| Topic | Decision |
|---|---|
| When an order is complete | When the runner clears it from the queue |
| Leftovers | Go back to the barn every night, so the tent starts empty |
| Packing counts | Fri, Sat and Sun nights, each a **total recount** |
| Sunday pickups | Few. Served from what was packed Fri and Sat |
| Pickup in parts | No. Orders are picked up whole |
| Order numbers | Count up from 1 and start again each season. Number + season is unique |
| Sizes | 8–10 lb up to 28–30 lb for now |
| Devices | 3 iPads (STORE, TPT, Turkey tent) + the farm machine |
| Prices | Not in the app |
| Framework | Django |
| Runner screen alert | A slow radiating glow, but after the POC |
| History | Records **where** (Store / TPT / Turkey tent / Office), not who. One login per device |
| Call-back list | An optional feature for later, not in the POC |

## 12. Open questions

None for the POC. Wholesale (a business orders for its employees, and each employee picks up their own turkey) is described for later in the requirements, section 7.
