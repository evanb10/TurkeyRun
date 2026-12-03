# TurkeyRun: Requirements (draft v0.3)

**Status:** Draft for review. Lines marked **(Assumption)** still need confirming.
Open questions are in section 9.

**Target:** Thanksgiving 2027 (Thursday, Nov 25, 2027).

| Days | What happens |
|---|---|
| Fri Nov 19, Sat Nov 20, Sun Nov 21 | Packing nights, with a count each night |
| Sun Nov 21 to Wed Nov 24 | Pickup days |

---

## 1. Background

A family poultry farm sells a few thousand turkeys every Thanksgiving. Orders
are tracked with pen and paper. There are two pickup counters, and each one
keeps its own copy of the order binder. The copies drift apart, so neither
counter knows what has already been picked up at the other.

**Goal:** replace both binders with one shared order system that every counter
sees and updates live. It also:
- keeps the running count of turkeys by size, which is done by hand today
- replaces calling order numbers out to runners with a live queue on a screen

## 2. Places

| Place | What it is | Role | iPad |
|---|---|---|---|
| **TBARN** (Turkey Barn) | Storage for packaged turkeys | Holds all the stock. Leftovers come back here every night | No |
| **Turkey tent** ("TURKEYS" on the whiteboard) | Holiday tent | Turkeys are brought down here every morning. Runners take turkeys from here to **both** counters | Yes (runner screen) |
| **STORE** | The farm store | Takes all orders. Pickup counter. Guests can also shop here | Yes |
| **TPT** (Turkey Pickup Tent) | Pop-up holiday tent | Pickup counter | Yes |

Guests can pick up at **either** counter. Every turkey comes from the Turkey
tent, whichever counter the guest uses.

## 3. How it works today

### Taking orders
- Orders come in by phone, in person, Facebook Messenger and email.
- Store staff write every order by hand in the store binder. A duplicate binder is kept at the TPT.
- Every order is given a pickup day.
- **Orders stop around the start of packing (Friday).** It's too soon to know
  which sizes will be available, so people are told to call back a few days
  later, once the counts are in.

### Packing and stock counts
- Turkeys are packed on **Friday, Saturday and Sunday nights**, and a count is
  done each night, so the numbers build up over the weekend.
- From then on, the stock is counted down each day using the orders that were picked up.

### Each pickup day
1. **Morning:** count the day's orders **by size**, and bring that many turkeys
   of each size from TBARN down to the Turkey tent.
2. **During the day:** at either counter, the guest gives their order number,
   a reader calls it out, and a runner takes the turkey from the Turkey tent and
   runs it to the counter that called.
3. **Night:** the turkeys left in the Turkey tent go **back to the barn**. The
   tent starts empty every morning.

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

## 5. How pickup will work with the app

```
 COUNTER (STORE or TPT)                    TURKEY TENT iPad
 ──────────────────────                    ────────────────
 1. Find the order (number, name, phone)
 2. Tap  [ Guest here ]  ──────────────▶   3. The whole screen flashes.
    (refused if the order was already          A new card joins the queue:
     called or picked up anywhere)               ┌──────────────────────┐
                                                 │   18–20 lb  × 1      │
                                                 │   → TPT     #1042    │
                                                 └──────────────────────┘
                                            4. A runner taps the card and
                                               takes that size to the counter
 5. Guest gets the turkey  ◀──────────────────
```

- **The queue** lists waiting calls **oldest first**. The size range is the
  biggest thing on each card, then which counter it goes to (STORE and TPT in
  different colours), then the order number.
- **Orders with several turkeys** show every size on one card, e.g. `1 × 18–20, 1 × 14–16`.
- **When a runner taps a card**, it leaves the queue, so nobody else runs the same order.
  Tapping is a single safe step, so an accidental double tap does nothing extra.
- **The flash** plays whenever a new call arrives. It must flash **no more than
  3 times a second**: faster flashing can trigger seizures in people with photosensitive epilepsy.
- **(Assumption)** The order counts as **picked up when the runner taps the card**.
  That's the moment the turkey leaves the tent, and it means the counter only
  taps once. If something goes wrong (the guest left, or wants another size),
  the counter can **undo** it, and the turkey goes back into the tent count.
- **A counter can cancel** a call it made by mistake, as long as no runner has taken it yet.

## 6. Scope for v1 (Thanksgiving 2027)

### Must have
| # | Requirement |
|---|---|
| M1 | **Enter an order:** customer (name, phone), turkeys (size and quantity, several lines allowed), pickup day, how it came in (phone / in person / Messenger / email), notes. The system gives it an order number. |
| M2 | **Find an order in seconds** by order number, name or phone, on **any** day. Orders for another day are flagged (e.g. "scheduled for Tuesday") but never blocked. |
| M3 | **"Guest here" button** at each counter. It sends the order to the Turkey tent queue. It is **refused** if the order was already called or picked up at either counter, with a message saying where, when and by whom. |
| M4 | **Runner screen** (Turkey tent iPad): a live queue of called orders, oldest first, as described in section 5, including the full-screen flash for each new call and tap-to-take. |
| M5 | **Pickup recorded** with the counter, time and staff member, and the turkeys taken off stock. Every device sees it within a few seconds. An order can never be picked up twice. The counter can undo it. |
| M6 | **Change an order's size**, seeing how many of each size are free before confirming. The change is logged. |
| M7 | **Record a walk-up sale** at either counter, so the counts stay correct. Walk-ups go through the same runner queue. |
| M8 | **Packing counts:** enter each night's count by size (Fri, Sat, Sun). The stock adds up across the nights, and pickups and walk-ups count it down automatically. |
| M9 | **Live stock by size:** in stock, still owed to open orders, and **free**. Until packing is marked finished, the numbers are labelled "counts not final". |
| M10 | **Morning pull sheet:** how many of each size to bring from TBARN to the Turkey tent today, i.e. today's orders plus earlier days' orders still waiting. Staff record what they actually brought down. Printable. |
| M11 | **End-of-day return:** shows how many of each size **should** be left in the tent. Staff enter what they actually carry back to the barn, and any difference is flagged. |
| M12 | **Paper backup:** printable lists of today's pickups and of every order still to be picked up, in case the server or Wi-Fi goes down. |
| M13 | **History:** every create, edit, size change, call, pickup, undo and cancellation is kept with who, when and where. |
| M14 | **Each device knows where it is** (Store / TPT / Turkey tent), so what staff do on it is tagged with that place automatically. |
| M15 | **Login required.** The app holds customer names and phone numbers. |
| M16 | **Nightly database backup**, kept on a different device from the server. |

### Should have
| # | Requirement |
|---|---|
| S1 | **Returning customers:** when entering an order, find an existing customer instead of typing them in again. |
| S2 | **Low-stock warning on the runner screen**, e.g. "only 2 of size 18–20 left in the tent", so someone fetches more from the barn before it runs out. Recording that trip keeps the counts right. |
| S3 | *(Suggested, not asked for)* **Call-back list:** while orders are paused for packing, note the people who asked about a size (name, phone, size wanted). Once the counts are in, the farm can call them back, instead of waiting for them to remember. |

### Not in v1
- Other products (ducks, pies, …). The data model supports them, but v1 screens are turkey-only.
- Wholesale orders. ("POS" on the whiteboard means retail, i.e. not wholesale.)
- Analytics.
- Prices and payments.
- Connecting to Messenger or email. Not planned: orders will still be typed in by hand.

## 7. Non-functional requirements

- **Browser-based:** runs in Safari on iPad, and also on any phone or laptop. No App Store.
- **Self-hosted on the farm machine, on site.** All 3 iPads reach it over the farm Wi-Fi.
  **(Assumption: the store and both tents are on the same network as the farm machine.)**
- **Live:** a change on one device appears on the others within about 2–3
  seconds. The runner screen checks every second.
- **Fast lookup:** finding an order takes a few seconds at most.
- **No double pickups:** every "Guest here", runner tap and pickup is checked
  and saved as one step on the server, so two people can't both succeed.
- **Easy to move:** packaged with Docker, with the data in one SQLite file. It
  can move to another machine without code changes.
- **Devices:** 3 iPads (STORE, TPT, Turkey tent), plus the farm machine for entering orders and admin.
- **Turkey tent iPad setup:** Auto-Lock set to **Never**, kept plugged in, and
  locked to the runner screen with **Guided Access**. A sleeping screen or a
  page hidden behind another app can't flash.
- **Getting the farm machine ready for the season:** turn off sleep and automatic
  updates, keep it plugged in (a battery backup is worth considering), and
  check the backups.
- **Dry run:** test with practice orders on all 3 iPads a few weeks before pickup week.

## 8. Proposed technical approach

| Part | Choice | Why |
|---|---|---|
| Language | Python | Your choice |
| Web framework | **Django** | Comes with login, database migrations, and an admin screen for staff, customers and products, so less code to write and maintain |
| Pages | Built on the server, with **htmx** for live updates | No separate JavaScript front end to build. Each iPad checks for changes every 1–3 seconds, which is plenty for 3 devices |
| Database | **SQLite** (WAL mode) | One file, easy to back up, and more than fast enough for a few thousand orders and 3 devices |
| Running it | **Docker** on the farm machine | Same setup every year, and easy to move to another machine |

## 9. Open questions

1. **When does an order count as picked up?** When the runner taps the card
   (recommended: fewest taps, with undo at the counter), or when the counter
   confirms the handover (one more tap per guest)?
2. **Flash:** a few flashes when a call arrives, then the card stays highlighted
   until a runner takes it? Or keep flashing slowly until someone taps?
   Should there also be a **sound**, in case runners aren't looking at the screen?
3. **Sunday overlap:** Sunday is the last packing night **and** the first pickup
   day. So do Sunday's pickups come only from what was packed Friday and Saturday?
4. **Nightly counts:** is each night's count only what was packed **that night**,
   or a recount of **everything** packed so far?
5. **Call-back list (S3):** would it help, or is "call us back" working fine?
6. **Picking up in parts:** can an order with several turkeys be picked up at different times?
   **(Assumption: no.)**
7. **Order numbers:** is there a numbering system today that should carry on?
8. **Sizes:** any turkeys under 8 lb or over 30 lb?
9. **Framework:** is Django OK, or is there a Python framework you'd rather maintain?
