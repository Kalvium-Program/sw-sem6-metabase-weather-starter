# Weekday Staffing Review

Mentor demo for **Build a Metabase Dashboard People Can Trust**. All trip and weather rows are synthetic. The published snapshot is fixed; no external data is fetched.

## Before class

Install Git, Python **3.12**, and Docker with Compose v2. On Windows, run the commands in WSL2 Ubuntu with Docker Desktop's WSL integration enabled. Use a terminal in this repository. The mentor and student labs both use port 3030: run only one at a time.

```bash
docker compose pull
docker compose up -d --wait
docker compose ps
```

Open http://127.0.0.1:3030. Wait until **Welcome to Metabase** or the sign-in page appears. Don't fill out the setup wizard; the script below sets up this local instance and seeds two starter cards. From an interactive terminal:

```bash
python3.12 prepare.py
```

Choose a lab-only password with at least eight characters and a digit. Type it at the hidden prompt, then follow the printed URL and sign in with `learner@example.test` and that password. This is the app admin for your own local Metabase, not a PostgreSQL admin. Run setup once per fresh lab. On repeat, enter the same password; the script prints the existing dashboard URL. If you already completed the wizard, pass `--email` with the local admin email you chose. Do not use a real account password.

The script connects Metabase to the PostgreSQL `db` service using `dashboard_reader`, on port `5432`, database `metabase_lab`, with only `reporting` in the schema sync filter. PostgreSQL grants enforce read-only access to that schema's views, not the sync filter. The app stores questions separately in its local H2 state. Both stores are lab-only. No paid account, email delivery, or public sharing is needed.

## Start the work

Open **Weekday Staffing Review**. The chart **Daily recorded rides** and the **Coverage and last publication** table are supplied. Add your own comparison from **Eligible Days**. Select the named lab database, not **Sample Database**. If the views are not visible, wait for metadata sync. In **Settings → Admin settings → Databases**, select the lab database and use **Sync database schema** if needed.

Use PostgreSQL directly to check the card:

```bash
docker compose exec -T -e PGPASSWORD=dashboard_lab_read db psql -X -v ON_ERROR_STOP=1 -P expanded=auto -h 127.0.0.1 -U dashboard_reader -d metabase_lab < reconcile.sql
```

The first result computes group totals, counts and averages. The second reads the same coverage and publication status as the dashboard. Keep the input SQL and reporting views unchanged.

## Stop or reset

`docker compose down` stops this copy while keeping your dashboard and data. `docker compose down -v` **deletes this copy's saved dashboards and lab data**. Only use it to reset your own disposable lab, after saving your evidence.
