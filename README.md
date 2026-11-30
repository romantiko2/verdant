# Verdant Shop

Local full-stack store: Nuxt 3 frontend, FastAPI backend, local Supabase Postgres/PostgREST/Studio via Docker Compose, and Xendit sandbox checkout.

## Requirements

- Docker Desktop with the Docker daemon running
- Node.js 24+ and Python 3.13+ if you want to run local checks outside Docker
- A Xendit sandbox account

## 1. Configure environment

A local `.env` is already present. Do not commit it.

To recreate it from scratch:

```powershell
Copy-Item .env.example .env
```

Then fill in these values in `.env`:

- `POSTGRES_PASSWORD`: any strong local password
- `JWT_SECRET`: at least 32 random characters
- `ANON_KEY`: HS256 JWT signed with `JWT_SECRET`, payload `{"role":"anon"}`
- `SERVICE_ROLE_KEY`: HS256 JWT signed with `JWT_SECRET`, payload `{"role":"service_role"}`
- `XENDIT_SECRET_KEY`: sandbox key starting with `xnd_development_`
- `XENDIT_CALLBACK_TOKEN`: the webhook verification token set in Xendit
- `GOOGLE_CLIENT_ID`: Google OAuth web client ID
- `NUXT_PUBLIC_GOOGLE_CLIENT_ID`: the same Google web client ID, used by the browser

Quick JWT generator with Node:

```powershell
$env:JWT_SECRET = "replace-with-your-jwt-secret"

node -e "const c=require('crypto'),b=o=>Buffer.from(JSON.stringify(o)).toString('base64url'),h=b({alg:'HS256',typ:'JWT'}),p=b({role:'anon'}),s=c.createHmac('sha256',process.env.JWT_SECRET).update(h+'.'+p).digest('base64url'); console.log(h+'.'+p+'.'+s)"

node -e "const c=require('crypto'),b=o=>Buffer.from(JSON.stringify(o)).toString('base64url'),h=b({alg:'HS256',typ:'JWT'}),p=b({role:'service_role'}),s=c.createHmac('sha256',process.env.JWT_SECRET).update(h+'.'+p).digest('base64url'); console.log(h+'.'+p+'.'+s)"
```

Copy the printed values into `ANON_KEY` and `SERVICE_ROLE_KEY`.

## 2. Configure Xendit sandbox

See `XENDIT_PAYMENT.md` for the full implementation roadmap, code walkthrough, endpoint list, and class discussion guide.

In the Xendit dashboard:

1. Use the sandbox secret key as `XENDIT_SECRET_KEY`.
2. Create a webhook verification token. You can generate one locally:
   ```powershell
   python -c "import secrets; print('whsec_local_verdant_' + secrets.token_hex(16))"
   ```
   Use the same value as `XENDIT_CALLBACK_TOKEN` in `.env` and in the Xendit dashboard webhook verification token field.
3. Set the webhook URL to a publicly reachable HTTPS URL:

```text
https://your-public-host/api/webhooks/xendit
```

For local development, use a tunnel that forwards to:

```text
http://localhost:8000/api/webhooks/xendit
```

Important:

- `localhost` webhook URLs are not reachable from Xendit's servers.
- The order becomes `PAID` only after a verified webhook and server-side Xendit status check.
- Redirecting back to the browser never marks an order as paid.
- Return URLs are sent to Xendit only when `FRONTEND_URL` is HTTPS. With local HTTP, the processing page polls payment status instead.

## 2a. Configure Google sign-in

See `GOOGLE_AUTH.md` for full setup. Short version:

1. Create a Google OAuth **web** client ID.
2. Add `http://localhost:3000` as an authorized JavaScript origin.
3. Put the same client ID in `GOOGLE_CLIENT_ID` and `NUXT_PUBLIC_GOOGLE_CLIENT_ID` in `.env`.
4. Recreate frontend/backend with `docker compose up -d --build backend frontend`.
5. Use **Continue with Google** on `/login` or `/register`.

## 3. Start the whole system

From the project root:

```powershell
docker compose up -d --build
```

Follow logs:

```powershell
docker compose logs -f backend frontend
```

Stop:

```powershell
docker compose down
```

Reset the database and reseed products:

```powershell
docker compose down -v
docker compose up -d --build
```

The schema and seed data are applied only when the database volume is first created.

## 4. Local URLs

| Service | URL |
| --- | --- |
| Storefront | http://localhost:3000 |
| Backend API | http://localhost:8000/api |
| Health check | http://localhost:8000/api/health |
| Supabase REST | http://localhost:8100/products?select=* |
| Supabase Studio | http://localhost:3001 |
| Postgres | `localhost:5432` |

Seeded products: Studio Headphones, Pocket Speaker, Desk Lamp, Notebook Set, Canvas Tote, and Steel Bottle.

If Supabase Studio shows `invalid_type` errors when loading tables or schemas, the Studio-to-postgres-meta connection config is mismatched. `PG_META_CRYPTO_KEY` must be set in `.env` and is passed to postgres-meta as `CRYPTO_KEY`; Studio also needs `POSTGRES_USER_READ_WRITE` matching the local Postgres user. After changing these, run `docker compose up -d --force-recreate meta studio`.

## 5. Test the main flow

1. Open http://localhost:3000.
2. Register or sign in.
3. Add a product to the cart.
4. Go to checkout and click the Xendit pay button.
5. The browser opens the Xendit-hosted sandbox checkout.
6. Pay with a sandbox payment method.
7. After the verified webhook arrives, the order changes to `PAID` and the success page updates automatically.
8. If using HTTP locally, leave the processing page open so it can poll status.

## 6. Local checks

Frontend:

```powershell
cd frontend
npm install
npm run typecheck
npm run build
```

Backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
.\.venv\Scripts\python -m pytest -q
```

Compose config:

```powershell
docker compose config --quiet
```

## 7. Troubleshooting

- If the backend cannot connect to Postgres, wait for the DB healthcheck and check `docker compose logs db backend`.
- If Xendit calls fail with `XENDIT_SECRET_KEY is not configured`, fill `.env` and recreate containers with `docker compose up -d --build`.
- If webhooks never arrive, check the public URL, tunnel, and `XENDIT_CALLBACK_TOKEN`.
- If Studio asks for credentials, use `DASHBOARD_USERNAME` and `DASHBOARD_PASSWORD` from `.env`.
