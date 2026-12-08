# TrailNet

TrailNet is a Django web app for mountain bikers in Cebu. It is a trail directory with
transport guides, rider reviews, community hazard reporting, and ride event coordination,
backed by PostgreSQL (Supabase).

## Deployment

- **Live URL:** https://trailnet-alfeche-marionrey-g8.onrender.com/
- **Repository:** https://github.com/gwjsah/TrailNet-Alfeche-MarionRey-G8
- **Final SDD:** [`docs/TrailNet-Alfeche-MarionRey-G8-SDD-Final.pdf`](docs/TrailNet-Alfeche-MarionRey-G8-SDD-Final.pdf)

### Test accounts per role

| Role | Username | Password |
|---|---|---|
| Rider | `demo_rider` | `TrailRider1!` |
| Steward | `demo_steward` | `TrailSteward1!` |
| Administrator | `demo_admin` | `TrailAdmin1!` |

### Deployment steps (Render + Supabase)

1. Provision a PostgreSQL database on **Supabase** and copy the **Session pooler** connection details (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).
2. Create a new **Web Service** on **Render** connected to this GitHub repository (`main` branch).
3. Set the **Build Command** to `./build.sh` (runs `pip install -r requirements.txt`, `python manage.py collectstatic --noinput`, and `python manage.py migrate`).
4. Set the **Start Command** to `gunicorn config.wsgi:application`.
5. Configure environment variables on Render:
   - `SECRET_KEY` (generated secret key)
   - `DEBUG=False`
   - `ALLOWED_HOSTS=<your-service>.onrender.com`
   - `CSRF_TRUSTED_ORIGINS=https://<your-service>.onrender.com`
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` (Supabase credentials)
6. Deploy from `main` and run `python manage.py seed_demo` (or via Render shell) to populate pilot trails, test accounts, and sample data.

## Core feature: Trail Directory, Reviews and Hazard Reporting

- **Trail Directory** (`/trails/`): search by name or location and filter by difficulty and
  status. Each trail page shows length, elevation gain, difficulty, status and a habal-habal /
  shuttle transport guide.
- **Reviews:** riders rate a trail 1-5 and can add text. Each user may review a trail only once
  and can edit or delete their own review. The trail page shows the average rating.
- **Hazard reports:** riders report problems (Fallen Tree, Mudslide/Erosion, Trail Obstruction,
  Fee Change). A report starts as `Pending`, and stewards move it to `Verified`, `Resolved` or
  `Dismissed`. Riders can edit or delete their own report only while it is `Pending`.
- **Dashboards:** riders see their recent reviews and hazard reports. Stewards and
  administrators see the live queue of pending hazard reports with Verify / Resolve / Dismiss
  actions, plus trail management links.

## Roles and permissions

| Action | Rider | Steward | Administrator |
|---|---|---|---|
| Browse trails, view reviews and hazards | yes | yes | yes |
| Add / edit / delete trails | no (403) | yes | yes |
| Write, edit, delete own review | yes | yes | yes |
| Delete any review (moderation) | no | yes | yes |
| Report a hazard | yes | yes | yes |
| Edit / delete own hazard report | only while `Pending` | only while `Pending` | only while `Pending` |
| Change hazard status | no (403) | yes | yes |
| Delete any hazard report | no | yes | yes |

New accounts are always `Rider`. Promote users to `Steward` or `Administrator` in the Django
admin (`/admin/`). Superusers are created as `Administrator`.

## Local setup

Requires Python 3.13+ and a PostgreSQL database (Supabase works).

```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

1. Create a `.env` file in the project root (it is git-ignored):

   ```env
   SECRET_KEY=your-django-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   DB_NAME=postgres
   DB_USER=postgres.your-project-ref
   DB_PASSWORD=your-database-password
   DB_HOST=aws-0-<region>.pooler.supabase.com
   DB_PORT=5432
   ```

   The Supabase values are under **Connect > Session pooler** in your project dashboard.

2. Apply migrations and seed the three Cebu pilot trails (Magdooc, Ichipan, Tayad-Tayad).
   Seeding is safe to repeat.

   ```powershell
   python manage.py migrate
   python manage.py seed_trails
   python manage.py createsuperuser
   python manage.py runserver
   ```

3. Open http://127.0.0.1:8000/ and register, or log in as the superuser.

## Tests

```powershell
python manage.py test --keepdb
```

`--keepdb` reuses the test database instead of creating and dropping it each run. This
matters on Supabase, where dropping it can fail while the pooler still holds a session.

## Documentation

- [Final Software Design Document (SDD)](docs/TrailNet-Alfeche-MarionRey-G8-SDD-Final.pdf)
- [PD2 Deliverable](docs/TrailNet-Alfeche-MarionRey-G8-PD2.pdf)
- [PD3 Deliverable](docs/TrailNet-Alfeche-MarionRey-G8-PD3.pdf)
