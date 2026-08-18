# Re:Jam Backend — Django

REST API for the Re:Jam app built with Django + Django REST Framework + PostgreSQL.

## Stack

| Layer      | Tech                          |
|------------|-------------------------------|
| Language   | Python 3.12                   |
| Framework  | Django 5.0 + DRF 3.15        |
| Database   | PostgreSQL 16                 |
| Auth       | DRF Token Authentication      |
| Server     | Gunicorn                      |
| Container  | Docker + docker-compose       |

---

## Project Structure

```
rejam-django/
├── rejam/
│   ├── settings/
│   │   ├── base.py          # Shared settings
│   │   ├── development.py   # Local dev (DEBUG=True)
│   │   └── production.py    # Production (DEBUG=False)
│   ├── urls.py
│   └── wsgi.py
├── apps/
│   ├── users/               # Custom User model + auth
│   ├── jam_sessions/        # JamSession, Conversation, MessageTemplate, Genre, Instrument
│   ├── messaging/           # Message model
│   └── wilayah/             # Provinsi, Kota, Kecamatan (region data)
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```

---

## Quick Start (Docker)

```bash
cp .env.example .env
docker compose up --build
# API running at http://localhost:8000
# Admin panel at http://localhost:8000/admin/
```

---

## Local Dev (without Docker)

```bash
# Requires Python 3.12+ and a running PostgreSQL instance

python -m venv venv
source venv/bin/activate       # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env           # Fill in your DB credentials

python manage.py migrate
python manage.py seed          # Seeds David + 3 jam sessions + messages
python manage.py runserver
```

---

## Django Admin Panel

Visit `http://localhost:8000/admin/` and create a superuser first:

```bash
python manage.py createsuperuser
```

From the admin panel you can:
- **Manage jam sessions** — create, edit, delete jam sessions and their songlists
- **Manage users** — view all users, reset passwords
- **Manage memberships** — change roles (Invited / Member / Admin / Declined)
- **View messages** — read all chat history per jam session

---

## Wilayah (Region Data: Provinsi / Kota / Kecamatan)

The `wilayah` app holds Indonesia's administrative region data (province, kota/kabupaten, kecamatan), based on Kemendagri's official codes. This backs the kota/kecamatan dropdowns on signup and profile.

**Docker:**
```bash
docker compose run --rm api python manage.py makemigrations wilayah
docker compose run --rm api python manage.py migrate

# Load order matters — provinsi before kota before kecamatan (FK dependency)
docker compose run --rm api python manage.py loaddata provinsi.json
docker compose run --rm api python manage.py loaddata kota.json
docker compose run --rm api python manage.py loaddata kecamatan.json
```

**Without Docker:**
```bash
python manage.py makemigrations wilayah
python manage.py migrate

python manage.py loaddata provinsi.json
python manage.py loaddata kota.json
python manage.py loaddata kecamatan.json
```

Fixture files (`provinsi.json`, `kota.json`, `kecamatan.json`) should live in `apps/wilayah/fixtures/` so Django's `loaddata` can find them automatically.

---

## API Reference

All endpoints (except signup/login) require:
```
Authorization: Token <your-token>
```

### Auth

| Method | Path               | Body                          | Description     |
|--------|--------------------|-------------------------------|-----------------|
| POST   | /api/auth/signup/  | username, email, password     | Create account  |
| POST   | /api/auth/login/   | username, password            | Get token       |
| POST   | /api/auth/logout/  | —                             | Delete token    |
| GET    | /api/auth/me/      | —                             | Get my profile  |
| PATCH  | /api/auth/me/      | username, avatar_color        | Update profile  |

### Jam Sessions

| Method | Path                              | Description                     |
|--------|-----------------------------------|---------------------------------|
| GET    | /api/jam-sessions/                | List all jam sessions (+ unread count) |
| POST   | /api/jam-sessions/                | Create a jam session            |
| GET    | /api/jam-sessions/:id/            | Get jam session details         |
| PATCH  | /api/jam-sessions/:id/            | Update jam session              |
| DELETE | /api/jam-sessions/:id/            | Delete jam session              |
| POST   | /api/jam-sessions/:id/invite/     | Invite a user                   |
| PATCH  | /api/jam-sessions/:id/membership/  | Update my membership            |
| POST   | /api/jam-sessions/:id/songs/      | Add a song                       |
| DELETE | /api/jam-sessions/:id/songs/:song_id/ | Remove a song                |

### Messages

| Method | Path                              | Description                |
|--------|-----------------------------------|----------------------------|
| GET    | /api/messages/:jam_session_id/     | Get messages for a jam session |
| POST   | /api/messages/:jam_session_id/     | Send a message              |
| DELETE | /api/messages/:jam_session_id/:msg_id/ | Delete a message         |

---

## Deploying to Render (free tier)

1. Push this folder to a GitHub repository
2. Go to [render.com](https://render.com) → New → **Web Service**
3. Connect your repo, set:
   - **Build command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - **Start command**: `python manage.py migrate && gunicorn rejam.wsgi:application`
   - **Environment**: Python 3
4. Add environment variables:
   ```
   DJANGO_ENV=production
   DJANGO_SECRET_KEY=<generate a long random string>
   DB_HOST=<your Render PostgreSQL host>
   DB_NAME=rejam
   DB_USER=rejam
   DB_PASSWORD=<your password>
   CORS_ALLOWED_ORIGINS=https://your-vercel-app.vercel.app
   ALLOWED_HOSTS=your-render-app.onrender.com
   ```
5. Create a separate **PostgreSQL** service on Render and link the credentials above

---

## Connecting the Frontend

Update `api.js` in your React app:

```js
const BASE = import.meta.env.VITE_API_URL ?? "http://localhost:8000";

// After login, store the token:
localStorage.setItem("token", data.token);

// Add to every request:
headers: {
  "Content-Type": "application/json",
  "Authorization": `Token ${localStorage.getItem("token")}`
}
```


## Add new static html 

'docker exec -it rejam-backend-api-1 python manage.py collectstatic'