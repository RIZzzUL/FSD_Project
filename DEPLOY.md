# Deploying the calculation engine

`07_LANDING/web` is a Next.js site. `backend/` is a FastAPI service. They are two
separate deployments, and only one of them has ever run anywhere. That gap is the
entire cause of the **"Engine problem — we could not reach the calculation engine"**
card: something is asking an address where nothing is listening.

Nothing has to be running for that card to appear. The engine not being started at
all, being bound to a host the caller cannot reach, and being deployed somewhere
else entirely all produce the same message by design (the client deliberately does
not guess which). So fix the address, not the card.

## How the two halves find each other

```
browser ──POST /api/engine/recommend──▶ Next route handler ──▶ ENGINE_URL ──▶ FastAPI
```

`07_LANDING/web/app/api/engine/[...path]/route.ts` reads `ENGINE_URL` on **every
request** and forwards the reply verbatim. Two rules follow from that, and both
are easy to get wrong:

1. **Deploying the engine is a server-side setting, not a rebuild.** The engine's
   address lives in one environment variable on the Next app. Changing it later is
   an env edit and a redeploy — no `NEXT_PUBLIC_*` value is involved, so nothing is
   ever baked into the browser bundle.
2. **Leave `NEXT_PUBLIC_API_BASE_URL` unset.** Setting it switches the client back
   to talking to the engine cross-origin from the browser, which is precisely the
   mode that cannot work on a deployment.

Locally `ENGINE_URL` defaults to `http://127.0.0.1:8000`, so development needs no
configuration at all. That default is the only reason a laptop works and a
deployment does not.

## Where to host it, for two months

| Host | Goes to sleep? | Cost for 2 months | Card needed | Notes |
| --- | --- | --- | --- | --- |
| **Render — free web service** | after 15 min idle; 30–50 s to wake | **₹0** | No | Repo-connected, HTTPS included, 750 instance-hours per workspace per month. **Recommended.** |
| Google Cloud Run | yes, but wakes in ~1–3 s | ₹0 inside the monthly free allowance | Yes (billing account; no charge within limits) | Fastest wake-up by far. Needs a container pushed to a registry. |
| Oracle Cloud "Always Free" | never | ₹0, forever | Yes (for verification) | A genuinely always-on ARM VM you administer yourself. Signup is often rejected. |
| Koyeb free instance | after ~1 h idle | ₹0 | No | One free service. Sleeps, like Render, but with a longer idle window. |
| Hugging Face Spaces (Docker) | after 48 h idle | ₹0 | No | The free CPU tier has been squeezed during 2026; less predictable than it was. |
| Railway | no | trial credit, then ~₹400/mo | Yes | Smoothest experience of all of them. Not free. |
| Fly.io | no | ~₹200–400/mo | Yes | No general free tier for new accounts any more. |

**Recommendation: Render's free web service, kept warm.** It needs no credit card,
deploys straight from the GitHub repo, terminates HTTPS for you, and one always-on
service fits inside the 750 free instance-hours a month (a 31-day month is 744
hours). The one thing to fix is the 15-minute sleep, and that is a five-minute
job — see *Keep it awake*.

If the team has a card and wants zero cold start with no pinging, Cloud Run is the
better product. If it wants to stop thinking about this entirely, Railway at a few
hundred rupees a month is cheaper than the afternoon the alternatives will cost.

## How fast is it, really

Measured on this laptop, 300 requests per case on a reused connection, with the
app started exactly as the image starts it:

| Call | p50 | p95 | worst |
| --- | --- | --- | --- |
| `POST /recommend` — dry product (biscuit) | **3.25 ms** | 4.78 ms | 7.25 ms |
| `POST /recommend` — respiring + MAP (guava) | **3.08 ms** | 3.95 ms | 4.56 ms |
| `POST /recommend` — refusal (R-02) | **1.21 ms** | 1.77 ms | 2.21 ms |
| App boot, including `init_db` and `seed_materials` | **0.82 s** | | |

So the arithmetic is not a latency problem, and no amount of database engineering
will improve it. The client waits 20 seconds for an answer that takes 3
milliseconds — six thousand times more headroom than it needs. Harder inputs
matter less than the noise: the guava case does far more physics than the biscuit
case and is *faster* in the median.

Which means every millisecond a user actually feels comes from somewhere else:

| Setup | Engine wake | Compute | India → region | Engine-side total |
| --- | --- | --- | --- | --- |
| Render, Singapore, kept warm | 0 | 3 ms | 50–80 ms | **~55–85 ms** |
| Render, Singapore, asleep | 30–50 s | 3 ms | 50–80 ms | **~30–50 s** |
| Cloud Run, Mumbai, `min-instances=1` | 0 | 3 ms | 10–25 ms | **~15–30 ms** |
| Cloud Run, Mumbai, `min-instances=0` | 1–3 s | 3 ms | 10–25 ms | **~1–3 s** |

The middle row is your screenshot. The bottom row is what a strict "free tier only"
rule buys you. Rows one and three are both fast enough that a user cannot tell them
apart — a click-to-answer budget is around 100 ms, and both fit inside it.

## Deploy the engine

The engine's repository files are already committed, so nothing needs pushing
first. `render.yaml` is a Render Blueprint that describes the service:

1. Sign in at render.com with GitHub.
2. **New → Blueprint**, pick the SIH26236 repository, and apply. Render reads
   `render.yaml`, builds `backend/Dockerfile`, and serves it on
   `https://sih26236-engine.onrender.com`.

Doing it by hand instead: **New → Web Service**, then
Language **Docker**, Branch **main**, **Root Directory `backend`**, Dockerfile Path
`Dockerfile`, Docker Build Context `.`, Health Check Path `/health`. Render resolves
Docker paths relative to the root directory, which is why they look one level
shallower than the repo does. Leave the start command empty — the image's `CMD`
is already correct.

Check it from a terminal before touching the frontend:

```bash
curl https://sih26236-engine.onrender.com/health
curl -s -X POST https://sih26236-engine.onrender.com/recommend \
  -H 'content-type: application/json' \
  -d '{"commodity_name":"Biscuit","moisture_pct":2,"critical_moisture_pct":4,
       "fat_oil_pct":12,"ph":6.5,"respiration_rate":0,"desired_shelf_life_days":180,
       "storage_temp_c":25,"relative_humidity_pct":65,"storage_type":"ambient",
       "transport_duration_hrs":48,"package_mass_g":200,"package_area_m2":0.0437,
       "package_volume_cm3":400}'
```

The first request after a sleep takes 30–50 s, which is normal and is the reason
for the next section. Expect `"status": "R-01_OK"`, a WVTR ceiling near
`0.51 g/(m²·day)`, and a "Shiny Pouch" at the top.

## Keep it awake

Free Render services stop after 15 minutes without inbound traffic. For a demo
that nobody schedules, that means the first click of the day — possibly a
reviewer's first click — hits a cold container and, with the client's 20-second
timeout, looks exactly like the bug we are fixing.

Point any free uptime pinger at `https://sih26236-engine.onrender.com/health`
every 5 minutes:

- **UptimeRobot** (free, 50 monitors) — recommended: no repo file, and it doubles
  as uptime monitoring during judging.
- **cron-job.org** (free) — no account needed for a simple job.
- A **GitHub Actions scheduled workflow** also works, but GitHub disables scheduled
  workflows after 60 days of repository inactivity — right about when the two
  months are up — so it is the least reliable of the three for this length of time.

## If you want zero cold start: Cloud Run

Same image, no sleeps, and the closest region to your users. `asia-south1` is
Mumbai, which is roughly 10–25 ms from most of India:

```bash
gcloud builds submit backend --tag asia-south1-docker.pkg.dev/PROJECT/sih26236/engine:1

gcloud run deploy sih26236-engine \
  --image asia-south1-docker.pkg.dev/PROJECT/sih26236/engine:1 \
  --region asia-south1 \
  --allow-unauthenticated \
  --memory 512Mi --cpu 1 \
  --cpu-throttling \
  --min-instances 1 --max-instances 2 \
  --port 8000
```

Three things in that command are load-bearing:

- **`--min-instances 1`** is what removes the cold start. Google keeps one
  instance alive permanently, so the engine is already awake when the first
  request arrives.
- **`--cpu-throttling` keeps request-based billing**, which is the default and the
  cheap one: CPU is billed only while a request is being processed, so an idle
  warm instance costs memory-time and little else — on the order of ₹100–250 a
  month for 512 MiB, against the 360,000 free GiB-seconds a month the plan
  includes. Flip this to `--no-cpu-throttling` (instance-based billing) and the
  same service bills CPU around the clock instead, which is on the order of
  **₹5,000 a month**. That flag is the single most expensive typo available here.
- **`--max-instances 2`** caps the blast radius of a runaway loop.

Set a Cloud Billing **budget spend cap** as well: once it is reached, Cloud Run
pauses the service rather than continuing to bill. A paused demo is recoverable;
so is a surprise bill, but only one of them is quick.

The trade-off against Render is the honest one: a card on file, plus a container
build, in exchange for 15–30 ms instead of 55–85 ms. Both are imperceptible in a
browser, so pick Cloud Run if a card is acceptable and *free-and-cardless* matters
less than raw latency.

## Point the frontend at it

Wherever the Next app runs (Vercel, or another Render service), set one variable:

```
ENGINE_URL=https://sih26236-engine.onrender.com
```

Then redeploy the Next app so its server picks the value up. Confirm that
`NEXT_PUBLIC_API_BASE_URL` is **not** set in that environment, and that no
`vercel.json` rewrite is shadowing `/api/engine/*`.

Then click through the wizard once. A real recommendation — with the WVTR figure
and a material named — means the loop is closed. A **502** in the browser's network
tab means `ENGINE_URL` is wrong or unset; the proxy's error body names the address
it tried, which is the fastest way to catch a typo.

## Demo-day escape hatch

If the network, the account, or the pinger lets you down on the day, a local engine
plus a tunnel gives the same HTTPS URL in seconds, from a laptop with the backend
running:

```bash
cloudflared tunnel --url http://127.0.0.1:8000
```

Set `ENGINE_URL` to the printed `https://…trycloudflare.com` address and redeploy
the web app. It is a fallback, not a plan — the URL is different every run and the
laptop has to stay awake.

## What this deployment does not need

Worth stating, because most of the usual checklist does not apply:

- **No persistent disk.** `sih26236.db` is dropped, recreated and re-seeded from
  `backend/seed/` on every boot, so an ephemeral filesystem loses nothing.
- **No database service, no migrations, no secrets, no outbound calls.**
- **No CORS configuration.** The browser only ever talks to its own origin, and the
  proxy's server-to-server call is not subject to CORS. (`allow_origins=["*"]` is
  still set in `backend/main.py` for the direct mode, which is now unused.)

One optional trim: `requirements.txt` pins `sqlmodel` and `alembic`, and nothing in
`backend/` imports either — `main.py` uses the `sqlite3` standard library directly.
Dropping both lines makes the image smaller and the cold start slightly quicker.
They are harmless if left, and they are the team's file to decide about.

## Can the engine live in Firebase?

No, and it is worth being precise about why, because "Firebase" is a set of
products with very different capabilities:

- **Firebase Hosting** serves static files.
- **Firebase App Hosting** runs server-rendered frameworks — Next.js and Angular,
  both Node.js. It cannot run a Python process; the guidance for Python on
  Firebase is to use Cloud Run.
- **Firestore** is a document database. It stores data. It does not compute.
- **Cloud Functions** can run Python, but that is Cloud Run underneath with less
  control over warm instances and the same card-required Blaze plan.

The engine is a *computer*, not a data-retrieval service. It has nothing to store:
the entire dataset is ten materials, seeded into a 208 KiB SQLite file that lives
for exactly one boot. There is no user data, no session, no cache worth keeping.

So the useful question is not "can we store it on Firebase" but "would Firestore
make it faster", and the answer is the opposite. Every material lookup is right now
a local `sqlite3` read inside the 3.25 ms above. Moving the catalogue to Firestore
would replace that with a network round trip (~5–50 ms, with a much fatter tail),
add a service account and credentials to manage, add a new way for requests to
fail, and remove nothing at all. Firestore would make the median slower and the
p95 noticeably worse. Firestore is a good product being asked to do a job it was
never meant to do.

Where Firebase genuinely belongs in this project:

- **App Hosting for the web app.** It runs Next.js SSR without sleeping, so it is a
  legitimate home for the dashboard *and* for the `/api/engine/*` proxy. Deploy it
  in the same region as the engine (`asia-south1`) so the proxy-to-engine hop stays
  inside Google's network and costs single-digit milliseconds.
- **Authentication.** Already in use — `firebase.json` configures anonymous, email
  and Google sign-in, and nothing else. Note that it has no `hosting` or `firestore`
  key, which is the accurate description of Firebase's role here.
- **Firestore later, and only as a feature.** Saved recommendations, a farmer's past
  results, a shared editable material catalogue. Those are genuinely worth a
  database, and when they arrive the write belongs *after* the engine answers —
  never on the read path that produces the answer.
