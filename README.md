# TurkeyRun

One shared order system for the farm's Thanksgiving turkey pickups. It replaces
the two paper binders at the store and the Turkey Pickup Tent, so every counter
sees the same orders, pickups and stock by size, live. Calls to the runners
appear on a queue screen in the Turkey tent.

**Status:** build step 1 of 6 (the skeleton) is done: login, the ☰ menu, the
device-place picker, the 11 sizes and the 2027 season. The menu's pages are
placeholders that say which build step brings them.

- [Proof-of-concept plan](docs/poc-plan.md): architecture, flow charts, mockups, build steps
- [Requirements](docs/requirements.md)
- [Data model](docs/data-model.md)

## Running it on the farm machine

You need Docker (Docker Desktop on Windows or a Mac). Everything runs on the farm
machine and is reached over the farm Wi-Fi. It doesn't need the internet.

1. Give the farm machine a fixed IP address on the farm network (a DHCP
   reservation in the router), so the iPads' bookmark keeps working.
2. Copy `.env.example` to `.env`. Set `DJANGO_ALLOWED_HOSTS` to that IP address
   (and the machine's name, if you'll use it), and `TURKEYRUN_TIME_ZONE` to the
   farm's time zone. **If the address isn't listed, the iPads get "Bad Request (400)".**
3. Start it. The first start builds the image and sets up the database:

   ```
   docker compose up -d --build
   ```

4. Create the four device logins. It asks for a password for each:

   ```
   docker compose exec web python manage.py create_device_accounts
   ```

   | Login | Used on | Notes |
   |---|---|---|
   | `store` | Store iPad | |
   | `tpt` | Turkey Pickup Tent iPad | |
   | `tent` | Turkey tent iPad (Runner Queue) | |
   | `office` | Farm machine | Can also open Admin: sizes, seasons, logins |

5. On each iPad, open `http://<farm machine IP>:8000` in Safari, log in with
   that iPad's login, and pick where the iPad is. Safari remembers the place,
   even after logging out. Bookmark the page in Safari. (Don't use "Add to Home
   Screen": that can open as a separate app that doesn't share Safari's login.)
6. On the Turkey tent iPad, set Auto-Lock to Never, keep it plugged in, and
   turn on Guided Access so the Runner Queue stays on screen.

If an iPad can't reach the page but the farm machine can (`http://localhost:8000`),
check that the machine's firewall allows incoming connections on port 8000.

Everyday commands:

| To | Run |
|---|---|
| See if it's running | `docker compose ps` (look for "healthy") |
| Read the logs | `docker compose logs -f web` |
| Stop it | `docker compose down` |
| Update to new code | `git pull`, then `docker compose up -d --build` |
| Change passwords | `docker compose exec web python manage.py create_device_accounts --reset-passwords` (asks for all four), or Admin → Users on the farm machine |

The database lives in the Docker volume `turkeyrun-data`. It survives restarts,
rebuilds and `docker compose down`. **Never run `docker compose down -v`**: the
`-v` deletes the volume, and every order with it. The nightly backup script
comes in build step 6.

## Developing

Needs Python 3.13.

```
python -m venv .venv
. .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py create_device_accounts
DJANGO_DEBUG=true python manage.py runserver
python manage.py test
```

`DJANGO_DEBUG=true` makes the dev server serve the CSS and show error pages
(in Windows PowerShell, run `$env:DJANGO_DEBUG="true"` first instead).
To try it from an iPad, run `runserver 0.0.0.0:8000` and add the computer's IP
address to `DJANGO_ALLOWED_HOSTS`. The database and the generated secret key go
in `data/`, which git ignores.

## Layout

| Folder | What's in it |
|---|---|
| `turkeyrun/` | Settings, URLs, the login and device-place pages (`devices.py`), placeholder pages |
| `orders/` | Sizes and seasons now. Orders, pickups and history come in build steps 2–5 |
| `templates/`, `static/` | The base page with the ☰ menu, the CSS, and htmx (kept in the project, so no internet is needed) |
| `docs/diagrams/` | Mermaid sources (`.mmd`) for every diagram. Edit them at mermaid.live or with mermaid-cli |
| `docs/mockups/` | Wireframe mockups as plain HTML files. Open one in a browser to view or edit it |
| `docs/images/` | PNGs made from the two folders above. These are what the docs show |
