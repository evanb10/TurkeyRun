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

## Running it at the farm

TurkeyRun runs on one **server**: a Linux machine on the farm network, with
Docker. The iPads and the office computer reach it over the farm network with a
web browser. It doesn't need the internet.

1. **Set up the server.** Install Docker Engine with the Compose plugin
   ([instructions](https://docs.docker.com/engine/install/)). Then run
   `sudo usermod -aG docker $USER` and log out and back in, so `docker` works
   without `sudo`. Docker starts at boot on Debian and Ubuntu. On other systems,
   run `sudo systemctl enable docker.service containerd.service`. TurkeyRun then
   restarts by itself after a reboot.
2. **Give it a fixed address.** Plug the server into the router with a cable if
   you can, and give it a fixed IP address (a DHCP reservation in the router), so
   the iPads' bookmarks keep working. In the BIOS, set it to power on again after
   a power cut (often called "Restore on AC power loss").
3. **Get the code:** `git clone https://github.com/evanb10/TurkeyRun.git`, then
   `cd TurkeyRun`. Run every `docker compose` command from this folder. If the
   repository is private, give the server its own read-only access: add its SSH
   key as a deploy key (the repository's Settings → Deploy keys), and clone
   `git@github.com:evanb10/TurkeyRun.git` instead.
4. **Configure.** Copy `.env.example` to `.env`, and set `DJANGO_ALLOWED_HOSTS`
   to the server's IP address (and its name, if you'll use it).
   **If the address isn't listed, the iPads get "Bad Request (400)".**
   The time zone is already New York.
5. **Start it.** The first start builds the image and sets up the database:

   ```
   docker compose up -d --build
   ```

6. **Create the four device logins.** It asks for a password for each:

   ```
   docker compose exec web python manage.py create_device_accounts
   ```

   | Login | Used on | Notes |
   |---|---|---|
   | `store` | Store iPad | |
   | `tpt` | Turkey Pickup Tent iPad | |
   | `tent` | Turkey tent iPad (Runner Queue) | |
   | `office` | The office computer, in any browser | Can also open Admin: sizes, seasons, logins |

7. **Set up each iPad.** Open `http://<server IP>:8000` in Safari, log in with
   that iPad's login, and pick where the iPad is. Safari remembers the place,
   even after logging out. Bookmark the page in Safari. (Don't use "Add to Home
   Screen": that can open as a separate app that doesn't share Safari's login.)
8. On the Turkey tent iPad, set Auto-Lock to Never, keep it plugged in, and
   turn on Guided Access so the Runner Queue stays on screen.

If an iPad can't reach the page, check on the server that `curl http://localhost:8000/healthz`
prints `ok`, that the IP address is right, and that the iPad is on the farm
Wi-Fi rather than mobile data.

### If it has to run on the farm's Windows PC instead

It works there too: install Docker Desktop and Git for Windows, then follow
steps 2–8 in PowerShell. A Linux server is the better choice, because of these
catches:

- **Docker Desktop only runs while someone is signed in to Windows.** Turn on
  "Start Docker Desktop when you sign in to your computer". After any restart,
  the iPads can't connect until someone signs in.
- **Windows Update can restart the PC overnight.** Pause updates for pickup week.
- If the iPads can't connect, allow port 8000 through Windows Defender Firewall
  for private networks, and check that Windows treats the farm network as private.

Everyday commands:

| To | Run |
|---|---|
| See if it's running | `docker compose ps` (look for "healthy") |
| Read the logs | `docker compose logs -f web` |
| Stop it | `docker compose down` |
| Update to new code | `git pull`, then `docker compose up -d --build` |
| Change passwords | `docker compose exec web python manage.py create_device_accounts --reset-passwords` (asks for all four), or Admin → Users with the office login |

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
