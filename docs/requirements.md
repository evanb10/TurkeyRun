# TurkeyRun: Requirements (draft v0.4)

**Status:** Draft for review. The first build is a proof of concept (POC):
see [poc-plan.md](poc-plan.md) for the architecture, flows, mockups and build steps.
Open questions are in section 11.

**Target:** Thanksgiving 2027 (Thursday, Nov 25, 2027).

| Days | What happens |
|---|---|
| Fri Nov 19, Sat Nov 20, Sun Nov 21 | Packing nights, each ending with a total recount |
| Sun Nov 21 to Wed Nov 24 | Pickup days (Sunday is quiet) |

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
| **TBARN** (Turkey Barn) | Storage for packaged turkeys | Holds all the stock. Leftovers come back here every night. Sunday pickups come from here | No |
| **Turkey tent** ("TURKEYS" on the whiteboard) | Holiday tent | Turkeys are brought down here every morning. Runners take turkeys from here to **both** counters | Yes (Runner Queue) |
| **STORE** | The farm store | Takes all orders. Pickup counter. Guests can also shop here | Yes |
| **TPT** (Turkey Pickup Tent) | Pop-up holiday tent | Pickup counter | Yes |

Guests can pick up at **either** counter.

## 3. How it works today

### Taking orders
- Orders come in by phone, in person, Facebook Messenger and email.
- Store staff write every order by hand in the store binder. A duplicate binder is kept at the TPT.
- Every order is given a pickup day and an order number. Numbers count up from 1 and start again each season.
- **Orders stop around the start of packing.** It's too soon to know which
  sizes will be available, so people are told to call back a few days later.

### Packing and stock counts
- Turkeys are packed on **Friday, Saturday and Sunday nights**. Each night ends
  with a **total recount** of everything in the barn.
- From then on, the stock is counted down each day using the orders that were picked up.

### Each pickup day
1. **Morning:** count the day's orders **by size**, and bring that many of each
   size from TBARN down to the Turkey tent. (On Sunday, the few pickups come
   from what was already packed in the barn.)
2. **During the day:** at either counter, the guest gives their order number,
   a reader calls it out, and a runner takes the turkey from the Turkey tent and
   runs it to the counter that called.
3. **Night:** leftovers go **back to the barn**. The tent starts empty every morning.

### Exceptions
- **Wrong-day pickups (common):** guests often forget their day and come on another one. They are still served.
- **Size changes:** a guest asks for a bigger or smaller turkey, and the farm
  moves them up or down a size. To do that, staff need to know which sizes are
  still free, and that depends on what has been picked up at **both** counters.
  **This is the main pain point.**
- **Walk-up sales:** now and then, when there are extra turkeys of a size, they
  are sold to someone without an order, at either counter.

### Scale and staff
- A few thousand orders per season, spread over the 4 pickup days. If there are
  3,000 orders, that is about 750 a day on average.
- 4 people work the counters, with 2 readers at each counter sharing one iPad.
- Orders are always picked up **whole**.

## 4. Products and sizes

An order can hold several items: several turkeys, and later ducks, pies and so
on. **The POC and v1 handle turkeys only**, but the data model is built so other
products can be added.

Turkey sizes are 2 lb ranges from 8 to 30 lb, which makes **11 sizes**:

`8–10, 10–12, 12–14, 14–16, 16–18, 18–20, 20–22, 22–24, 24–26, 26–28, 28–30`

There may be sizes outside this range one day, but the plan only covers 8 to 30 lb.

**The app does not handle prices or payment.**

## 5. How pickup works with the app

1. The counter finds the order and taps **Guest here**.
2. The Turkey tent iPad adds a card to its queue showing the size range(s), which counter, and the order number.
3. A runner taps the card to **clear** it and takes that size to the counter.
4. **Clearing the card marks the order complete.**

- The queue is oldest first, and a cleared card disappears from every device.
- **Guest here** is refused if the order was already completed, or is already
  waiting in the queue. The message says where and when.
- A counter can withdraw a call it made by mistake, as long as it hasn't been cleared.
- After the POC: a **slow radiating glow** on the Turkey tent screen when a new call arrives.

## 6. Pages (the ☰ hamburger menu)

| Page | Used mainly by | POC |
|---|---|---|
| New Order | Store, office | Yes |
| Orders (search, detail, Guest here, change size) | Counters | Yes |
| Runner Queue | Turkey tent | Yes |
| Inventory (stock by size, recount, pull sheet) | Office | Yes |
| History (log of everything that happened) | Counters, office | Yes |
| Wholesale orders | Office | Later |
| Analytics | Office | Later |

## 7. Requirements for v1 (Thanksgiving 2027)

### Must have
| # | Requirement | POC |
|---|---|---|
| M1 | **Enter an order:** customer (name, phone), turkeys (size and quantity, several lines allowed), pickup day, how it came in (phone / in person / Messenger / email / walk-up), notes. The system gives the next order number. | Yes |
| M2 | **Find an order in seconds** by order number, name or phone, on **any** day. Orders for another day get a note but are never blocked. | Yes |
| M3 | **Guest here** button at each counter, refused when the order is already complete or already waiting, with where and when. | Yes |
| M4 | **Runner Queue** on the Turkey tent iPad: live, oldest first, size range shown big, tap to clear. | Yes (no glow yet) |
| M5 | **The order is complete when the runner clears it.** Counter and time are recorded, and stock goes down. Every device sees it within a few seconds. A complete order can be reopened if it was a mistake. | Yes |
| M6 | **Change an order's size**, seeing how many of each size are free. Logged. | Yes |
| M7 | **Walk-up sale** at either counter, using the same queue. | Yes |
| M8 | **Nightly total recount** by size (Fri, Sat, Sun, or any time as a correction). | Yes |
| M9 | **Live stock by size:** on hand, owed to open orders, **free**. | Yes |
| M10 | **Morning pull sheet:** open orders for today or earlier, by size. Printable. | Yes |
| M11 | **End-of-day check:** how many of each size should be left in the tent, compared with what staff carry back. | After POC |
| M12 | **Paper backup:** printable list of today's and all open orders. | Basic: print from the Orders page |
| M13 | **History page:** every action (create, edit, size change, Guest here, refusal, withdraw, clear, reopen, cancel, recount) with time and **place**, which counter staff can look back through. Where is enough; who is not needed. | Yes |
| M14 | **Each device knows where it is** (Store / TPT / Turkey tent / Office). | Yes |
| M15 | **Login required.** | Yes (one login per device) |
| M16 | **Nightly database backup** to a second device. | Yes (simple script) |

### Should have
| # | Requirement | POC |
|---|---|---|
| S1 | **Returning customers:** typing the phone number finds them. | Yes |
| S2 | **Low-stock warning** in the Turkey tent. | After POC (needs barn vs. tent counts) |
| S3 | **Call-back list** (optional, for later): note who asked about which size while orders are paused, so the farm can call them back once the counts are in. | No |
| S4 | **Slow radiating glow** (and maybe a sound) for new calls on the Runner Queue. | After POC |

### Later: wholesale orders (not in the POC)
A business, usually, orders many turkeys for its employees, and **each employee
picks up a turkey on their own**. So a wholesale order isn't picked up whole:
it's collected one turkey at a time, by different people, possibly on
different days and at either counter.

A likely design for later is to give each employee's turkey its own small pickup
entry, linked to the business's order, so the counter → runner → clear flow
stays exactly the same. Questions for when it's built:
- Does the business send a list of employee names, and the size for each?
- What do employees give at the counter: their own name, the business name, or a number?
- Do they have a pickup day, or can they come any day?

### Not planned
- Prices and payments.
- Connecting to Messenger or email. Orders are still typed in by hand.

## 8. Non-functional requirements

- **Browser-based:** runs in Safari on iPad, and also on any phone or laptop. No App Store.
- **Self-hosted on the farm machine, on site**, reached over the farm Wi-Fi. Works without internet.
- **Live:** changes show on other devices within about 2–3 seconds.
- **Fast lookup:** under 2 seconds with 3,000 orders.
- **No double actions:** every Guest here, Clear and change is checked and saved as one step on the server.
- **Easy to move:** Docker, with the data in one SQLite file.
- **Devices:** 3 iPads (STORE, TPT, Turkey tent) + the farm machine.
- **Turkey tent iPad:** Auto-Lock set to Never, kept plugged in, Guided Access on.
- **Farm machine during the season:** no sleep or auto-updates, a battery backup, nightly backups.
- **Network:** the iPads and the farm machine go on the staff Wi-Fi, kept apart from any customer Wi-Fi.
- **Dry run** with practice orders a few weeks before pickup week.

## 9. Technical approach

Python + **Django**, server-built pages with **htmx**, **SQLite**, **Docker**.
Details are in [poc-plan.md](poc-plan.md), section 3.

## 10. Decisions log

| Topic | Decision |
|---|---|
| Turkey tent vs. TPT | Separate places: the Turkey tent supplies, the TPT is a counter |
| Completing an order | The runner clearing the call completes it |
| Leftovers | Back to the barn every night |
| Packing counts | Fri, Sat and Sun nights, each a total recount |
| Sunday pickups | Few. Served from what was packed Fri and Sat |
| Size changes before the counts | Not needed: people are asked to call back |
| Picking up in parts | No, orders are picked up whole |
| Order numbers | Count up from 1 and start again each season. Number + season is unique |
| Sizes | 8–30 lb for now |
| iPads | One each at STORE, TPT and the Turkey tent |
| Prices | Not in the app |
| Framework | Django |
| Screen alert | Slow radiating glow, after the POC |
| History | A page under the ☰ menu that counter staff can look back through. Records where, not who (one login per device) |
| Call-back list | An optional feature for later, not in the POC |
| Wholesale | Later. A business orders for its employees, and each employee picks up their own turkey |

## 11. Open questions

None right now. Wholesale has a few questions for later (section 7).
