# TurkeyRun: Requirements (draft v0.2)

**Status:** Draft for review. Lines marked **(Assumption)** still need confirming.
Open questions are in section 8.

**Target:** Thanksgiving 2027 (Thursday, Nov 25, 2027). Pickup days are
**Sunday, Nov 21 to Wednesday, Nov 24, 2027**.

---

## 1. Background

A family poultry farm sells a few thousand turkeys every Thanksgiving. Orders
are tracked with pen and paper. There are two pickup counters, and each one
keeps its own copy of the order binder. The copies drift apart, so neither
counter knows what has already been picked up at the other.

**Goal:** replace both binders with one shared order system that every counter
sees and updates live. It also keeps the running count of turkeys by size,
which is done by hand today.

## 2. Places

| Place | What it is | Role | iPad |
|---|---|---|---|
| **TBARN** (Turkey Barn) | Storage for packaged turkeys | Holds all the stock | No |
| **Turkey tent** ("TURKEYS" on the whiteboard) | Holiday tent | Turkeys are brought down here every morning. Runners take turkeys from here to **both** counters | Yes |
| **STORE** | The farm store | Takes all orders. Pickup counter. Guests can also shop here | Yes |
| **TPT** (Turkey Pickup Tent) | Pop-up holiday tent | Pickup counter | Yes |

Guests can pick up at **either** counter. Every turkey comes from the Turkey
tent, whichever counter the guest uses.

## 3. How it works today

### Taking orders
Orders come in by phone, in person, Facebook Messenger and email. Store staff
write every order by hand in the store binder. A duplicate binder is kept at
the TPT. Every order is given a pickup day.

### Stock counts
- **Sunday** (first pickup day): count the stock, by size.
- **Each day after:** count down from Sunday's number using the orders that were picked up.

### Each pickup morning
1. Count the day's orders **by size**.
2. Bring that many turkeys of each size from TBARN down to the Turkey tent.

### At the counter (STORE or TPT)
1. The guest gives their order number.
2. A reader looks up the order and calls the number out.
3. A runner takes the turkey from the Turkey tent and runs it to the counter that called.
4. The guest leaves with the turkey.

### Exceptions
- **Wrong-day pickups (common):** guests often forget their day and come on another one. They are still served.
- **Size changes:** a guest asks for a bigger or smaller turkey, and the farm
  moves them up or down a size. To do that, staff need to know which sizes are
  still free, and that depends on what has been picked up at **both** counters.
  **This is the main pain point.**
- **Walk-up sales:** now and then, when there are extra turkeys of a size, they
  are sold to someone without an order. This can happen at either counter.

### Scale and staff
- A few thousand orders per season, spread over the 4 pickup days. If there are
  3,000 orders, that is about 750 a day on average.
- 4 people work the counters, with 2 readers at each counter. They share one iPad per counter.

## 4. Products and sizes

An order can hold several items: several turkeys, and later ducks, pies and so
on. **v1 handles turkeys only**, but the data model is built so other products
can be added.

Turkeys are sold in weight ranges, 2 lb steps from 8 to 30 lb, which makes **11 sizes**:

`8–10, 10–12, 12–14, 14–16, 16–18, 18–20, 20–22, 22–24, 24–26, 26–28, 28–30`

**The app does not handle prices or payment.**

## 5. Scope for v1 (Thanksgiving 2027)

### Must have
| # | Requirement |
|---|---|
| M1 | **Enter an order:** customer (name, phone), turkeys (size and quantity, several lines allowed), pickup day, how it came in (phone / in person / Messenger / email), notes. The system gives it an order number. |
| M2 | **Find an order in seconds** by order number, name or phone, on **any** day. Orders for another day are flagged (e.g. "scheduled for Tuesday") but never blocked. |
| M3 | **Call an order** to the Turkey tent. If it was already picked up, the call is **refused**, with a message saying where, when and by whom. |
| M4 | **Runner screen** (Turkey tent iPad): a live list of called orders, oldest first. Each shows the order number, size(s) and quantity, and which counter to take it to. |
| M5 | **Mark an order picked up** when it is handed over. This records the counter, time and staff member, and takes the turkeys off stock. Every device sees it within a few seconds. Two counters can never both succeed. |
| M6 | **Change an order's size**, seeing how many of each size are free before confirming. The change is logged. |
| M7 | **Record a walk-up sale** at either counter, so the counts stay correct. |
| M8 | **Live stock by size.** The Sunday count is entered once, and pickups and walk-ups count it down automatically. The screen shows: in stock, still owed to open orders, and **free**. |
| M9 | **Morning pull sheet:** how many of each size to bring from TBARN to the Turkey tent today. It counts today's orders plus earlier days' orders still waiting. Printable. |
| M10 | **Paper backup:** printable lists of today's pickups and of every order still to be picked up, in case the server or Wi-Fi goes down. |
| M11 | **History:** every create, edit, size change, call, pickup and cancellation is kept with who, when and where. |
| M12 | **Each device knows where it is** (Store / TPT / Turkey tent), so what staff do on it is tagged with that place automatically. |
| M13 | **Login required.** The app holds customer names and phone numbers. |
| M14 | **Nightly database backup**, kept on a different device from the server. |

### Should have
| # | Requirement |
|---|---|
| S1 | **Returning customers:** when entering an order, find an existing customer instead of typing them in again. |
| S2 | **Low-stock warning on the runner screen**, e.g. "only 2 of size 18–20 left in the tent", so someone fetches more from the barn before it runs out. Recording that trip keeps the counts right. |

### Not in v1
- Other products (ducks, pies, …). The data model supports them, but v1 screens are turkey-only.
- Wholesale orders. ("POS" on the whiteboard means retail, i.e. not wholesale.)
- Analytics.
- Prices and payments.
- Connecting to Messenger or email. Not planned: orders will still be typed in by hand.

## 6. Non-functional requirements

- **Browser-based:** runs in Safari on iPad, and also on any phone or laptop. No App Store.
- **Self-hosted on the farm machine, on site.** All 3 iPads reach it over the farm Wi-Fi.
  **(Assumption: the store and both tents are on the same network as the farm machine.)**
- **Live:** a change on one device appears on the others within about 2–3 seconds.
- **Fast lookup:** finding an order takes a few seconds at most.
- **No double pickups:** the server checks whether an order is still open and
  marks it picked up as one step, so two counters can't both succeed.
- **Easy to move:** packaged with Docker, with the data in one SQLite file. It
  can move to another machine without code changes.
- **Devices:** 3 iPads (STORE, TPT, Turkey tent), plus the farm machine for entering orders and admin.
- **Getting the farm machine ready for the season:** turn off sleep and automatic
  updates, keep it plugged in (a battery backup is worth considering), and
  check the backups.
- **Dry run:** test with practice orders on all 3 iPads a few weeks before pickup week.

## 7. Proposed technical approach

| Part | Choice | Why |
|---|---|---|
| Language | Python | Your choice |
| Web framework | **Django** | Comes with login, database migrations, and an admin screen for staff, customers and products, so less code to write and maintain |
| Pages | Built on the server, with **htmx** for live updates | No separate JavaScript front end to build. Each iPad checks for changes every 2–3 seconds, which is plenty for 3 devices |
| Database | **SQLite** (WAL mode) | One file, easy to back up, and more than fast enough for a few thousand orders and 3 devices |
| Running it | **Docker** on the farm machine | Same setup every year, and easy to move to another machine |

## 8. Open questions

1. **Turkeys left over at the end of the day:** do they stay in the Turkey tent
   overnight, or go back to the barn? This decides whether the morning pull sheet
   subtracts what's still in the tent.
2. **Size changes before Sunday:** until the Sunday count is entered, the app
   can show how many orders there are per size but not how many turkeys are free.
   Is that OK, or is a count available earlier (for example right after packaging)?
3. **Picking up in parts:** can an order with several turkeys be picked up at different times?
   **(Assumption: no, the whole order is picked up at once.)**
4. **Order numbers:** is there a numbering system today that should carry on?
5. **Sizes:** any turkeys under 8 lb or over 30 lb?
6. **Wholesale:** how are wholesale orders different, for when they're added later?
7. **Framework:** is Django OK, or is there a Python framework you'd rather maintain?
