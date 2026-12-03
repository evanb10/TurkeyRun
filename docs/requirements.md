# TurkeyRun: Requirements (draft v0.1)

**Status:** Draft for review. Lines marked **(Assumption)** still need confirming.
Open questions are in section 7.

**Target:** Thanksgiving 2027 (Thursday, Nov 25, 2027). Pickup days are
**Sunday, Nov 21 to Wednesday, Nov 24, 2027**.

---

## 1. Background

A family poultry farm sells a few thousand turkeys every Thanksgiving. Orders
are tracked with pen and paper. There are two pickup counters, and each one
keeps its own copy of the order binder. The copies drift apart, so neither
counter knows what has already been picked up at the other.

**Goal:** replace both binders with one shared order system that every counter
sees and updates live.

## 2. Places

| Place | What it is | Role |
|---|---|---|
| **TBARN** (Turkey Barn) | Storage for packaged turkeys | Holds all the stock |
| **TURKEYS tent** (the "back room") | Holiday tent | Holds the day's turkeys. Runners carry turkeys from here to **both** counters |
| **STORE** | The farm store | Takes all orders. Pickup counter where guests can also shop for other products |
| **TPT** (Turkey Pickup Tent) | Pop-up tent for the holidays | Main pickup counter for turkey-only orders |

Guests can pick up at **either** counter, whatever counter their order is marked for.

## 3. How it works today

### Taking orders
Orders come in by phone, in person, Facebook Messenger and email. Store staff
write every order by hand in the store binder. A duplicate binder is kept at
the TPT.

### Each pickup morning
1. Count the day's orders **by size**.
2. Bring that many turkeys of each size from TBARN down to the TURKEYS tent.

### At the counter
1. The guest gives their order number.
2. A reader looks up the order and calls it out.
3. A runner fetches the turkey from the TURKEYS tent and brings it to the counter.
4. The guest leaves with the turkey.

### Exceptions
- **Size changes:** a guest asks for a bigger or smaller turkey, and the farm
  moves them up or down a size. To do that, staff need to know which sizes are
  still free, and that depends on what has been picked up at **both** counters.
  **This is the main pain point.**
- **Walk-up sales:** now and then, when there are extra turkeys of a size, they
  are sold to someone without an order. **(Assumption: this can happen at either counter.)**

### Scale
- A few thousand orders per season, spread over the 4 pickup days. If there are
  3,000 orders, that is about 750 a day on average.
- Staff: 4 people, with 2 readers at each counter. (To confirm, see question 5.)

## 4. Turkey sizes

Weight ranges in 2 lb steps from 8 to 30 lb, which makes **11 sizes**:

`8–10, 10–12, 12–14, 14–16, 16–18, 18–20, 20–22, 22–24, 24–26, 26–28, 28–30`

## 5. Scope for v1 (Thanksgiving 2027)

### Must have
| # | Requirement |
|---|---|
| M1 | **Enter an order:** customer (name, phone), turkey size(s) and quantity, pickup day, usual counter, how it came in (phone / in person / Messenger / email), notes. The system gives it an order number. |
| M2 | **Find an order in seconds** by order number, name or phone. |
| M3 | **Mark an order picked up.** Record which counter, the time and the staff member. Every device sees the change within a few seconds. If someone else already marked it, the second attempt is **refused** with a message saying who, where and when. |
| M4 | **Change an order's size**, seeing how many of each size are free before confirming. The change is logged. |
| M5 | **Record a walk-up sale** quickly, so the free counts stay correct. |
| M6 | **Live stock by size:** in stock, still owed to open orders, picked up, and **free**. |
| M7 | **Morning pull sheet:** how many of each size to bring from TBARN to the TURKEYS tent today. Printable. |
| M8 | **Paper backup:** a printable list of today's pickups in case the server or Wi-Fi goes down. |
| M9 | **History:** every create, edit, size change, pickup and cancellation is kept with who, when and where. |
| M10 | **Each device knows where it is** (Store / TPT / Back room), so what staff do on it is tagged with that place automatically. |
| M11 | **Login required.** The app holds customer names and phone numbers. |
| M12 | **Nightly database backup**, kept on a different device from the server. |

### Should have
| # | Requirement |
|---|---|
| S1 | **Back-room screen** (a third iPad in the TURKEYS tent). A counter sends an order to the back room. The runner sees a list (order number, size(s), which counter) and marks each one as brought out. This replaces calling orders out. |
| S2 | **Returning customers:** when entering an order, find an existing customer instead of typing them in again. |

### Later (not v1)
- Other farm products. The data model already supports them, but v1 screens are turkey-only.
- Wholesale orders. ("POS" on the whiteboard means retail, i.e. not wholesale.)
- Analytics.
- Prices and payments, unless they turn out to be needed (question 1).
- Connecting to Messenger or email. Not planned: orders will still be typed in by hand.

## 6. Non-functional requirements

- **Browser-based:** runs in Safari on iPad (and on any phone or laptop). No App Store.
- **Self-hosted on the farm machine, on site.** iPads reach it over the farm Wi-Fi.
  **(Assumption: the store and both tents are on the same network as the farm machine.)**
- **Live:** a change on one device appears on the others within about 2–3 seconds.
- **Fast lookup:** finding an order takes a few seconds at most.
- **No double pickups:** the server checks whether an order is still open and
  marks it picked up as one step, so two counters can't both succeed.
- **Easy to move:** packaged with Docker, with the data in one SQLite file. It
  can move to another machine, or to the cloud, without code changes.
- **Devices:** at least one iPad per counter, plus one in the back room.
- **Getting the farm machine ready for the season:** turn off sleep and automatic
  updates, keep it plugged in (a battery backup is worth considering), and
  check the backups.
- **Dry run:** test with practice orders on all devices a few weeks before pickup week.

## 7. Open questions

1. **Prices and payment:** does the app need to track price or payment? If so,
   is the price per pound (actual weight) or a flat price per size? Do guests
   pay when they order or at pickup?
2. **Pickup day:** is every order given a pickup day? Can a guest come on a
   different day? What happens to orders nobody picks up?
3. **Stock counts:** does the farm know how many turkeys of each size are
   packaged, and when? Do orders for a size ever outnumber the packaged turkeys of that size?
4. **End of day:** do leftover turkeys stay in the TURKEYS tent overnight, or go back to TBARN?
5. **Staff and devices:** is it 4 people in total, or 4 at each counter? Does
   each reader need their own iPad (2 per counter), or do they share one?
6. **Orders with several turkeys:** can one order hold several turkeys, or mixed
   sizes? Is it ever picked up in parts?
7. **Order numbers:** is there a numbering system today that should carry on?
8. **Sizes:** any turkeys under 8 lb or over 30 lb? Does a bird of exactly
   10.0 lb count as 8–10 or 10–12? (This is only for labelling. The app tracks sizes, not exact weights.)
9. **Wholesale:** confirmed as "later"? How are wholesale orders different?
10. **Tech:** which programming languages or frameworks are you comfortable
    maintaining? The stack should be one you can look after.
