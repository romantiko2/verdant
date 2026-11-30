# Google Sign-In Implementation Guide — Verdant Shop

## Dependencies to install first

### Backend — required

When using Docker, these are installed automatically from `backend/requirements.txt` during:

```powershell
docker compose up -d --build backend frontend
```

When running the backend outside Docker:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

Google-specific packages in `backend/requirements.txt`:

```txt
google-auth==2.38.0
requests==2.32.3
```

Why:

- `google-auth` verifies the Google ID token signature, issuer, audience, and expiry.
- `requests` is used by `google.auth.transport.requests.Request` to fetch Google's public keys.
- `pydantic-settings`, `PyJWT`, and SQLAlchemy are already required by the existing backend and are included in the same `requirements.txt`.

### Frontend — no extra Google package needed

No additional npm package is required for Google sign-in. The app loads the official Google SDK at runtime from:

```text
https://accounts.google.com/gsi/client
```

If running the frontend outside Docker, install the existing project dependencies:

```powershell
cd frontend
npm install
```

---

This document is a class-friendly roadmap for how Google sign-in was added to the project. It explains the full flow, the files that were changed, the code that performs each step, and the endpoints used by the frontend and backend.

The app uses **Google Identity Services (GIS) with an ID token**, not the older server-side OAuth authorization-code flow.

> Important: the Google **client secret** is not used by this implementation and must never be placed in `.env`, the frontend bundle, or any repository file. Only the public **client ID** is configured.

---

## 0. One-slide summary

| Item | Value |
| --- | --- |
| Google flow | Identity Services ID token |
| Frontend button | Official Google button from `https://accounts.google.com/gsi/client` |
| Public client ID env | `NUXT_PUBLIC_GOOGLE_CLIENT_ID` |
| Backend client ID env | `GOOGLE_CLIENT_ID` |
| Frontend endpoint called | `POST http://localhost:8000/api/auth/google` |
| Backend verification library | `google-auth==2.38.0` |
| App's own auth token | Verdant JWT returned by the backend |
| Client secret used? | No |
| Custom redirect/callback URI? | No |

Main idea:

> Google proves who the user is. The backend verifies that proof, then the app issues its own JWT so the rest of the system does not need to care which login provider was used.

---

## 1. Architecture roadmap

### 1.1 End-to-end flow diagram

```mermaid
sequenceDiagram
    participant U as User / Browser
    participant G as Google Identity Services
    participant F as Nuxt Frontend
    participant B as FastAPI Backend
    participant DB as Postgres Database

    U->>F: Open /login or /register
    F->>G: Load GIS script and initialize button with client ID
    U->>G: Click "Continue with Google" and choose account
    G-->>F: ID token (credential)
    F->>B: POST /api/auth/google with { id_token }
    B->>G: Verify token signature, issuer, expiry, audience
    G-->>B: Verified claims (email, name, email_verified)
    B->>DB: Find user by email, or create a new local user
    DB-->>B: User record
    B-->>F: Verdant JWT + user data
    F->>F: Save JWT in localStorage and redirect
    F->>B: Later requests send Authorization: Bearer <JWT>
```

### 1.2 Why this design is used

1. The browser should not decide whether a Google token is valid.
2. The backend verifies the token using Google's public keys through `google-auth`.
3. After verification, the backend creates a local user and returns the same JWT shape used by normal email/password login.
4. The rest of the app (cart, orders, profile) only understands the Verdant JWT.

### 1.3 File map

| Layer | File | Purpose |
| --- | --- | --- |
| Config | `.env` | Stores `GOOGLE_CLIENT_ID` and `NUXT_PUBLIC_GOOGLE_CLIENT_ID` |
| Config | `docker-compose.yml` | Passes env values into backend and frontend containers |
| Backend dependency | `backend/requirements.txt` | Adds `google-auth` and `requests` |
| Backend settings | `backend/app/core/config.py` | Reads `GOOGLE_CLIENT_ID` |
| Backend schema | `backend/app/schemas/auth.py` | Defines `GoogleTokenIn` request body |
| Backend service | `backend/app/services/google.py` | Verifies Google ID token and creates/links user |
| Backend route | `backend/app/api/routes/auth.py` | Exposes `POST /api/auth/google` |
| Backend router | `backend/app/main.py` | Mounts auth routes under `/api` |
| Frontend config | `frontend/nuxt.config.ts` | Exposes public client ID to the browser |
| Frontend typing | `frontend/types/shims.d.ts` | Gives TypeScript a type for `window.google` |
| Frontend store | `frontend/stores/auth.ts` | Calls backend Google endpoint and saves JWT |
| Frontend UI | `frontend/components/auth/GoogleSignInButton.vue` | Loads Google SDK and renders the official button |
| Frontend forms | `frontend/components/auth/LoginForm.vue`, `RegisterForm.vue` | Place the Google button on auth pages |
| Tests | `backend/tests/test_auth.py` | Tests the Google sign-in endpoint |
| Documentation | `README.md`, `GOOGLE_AUTH.md` | Setup and class explanation |

---

## 2. Phase 1 — Google Cloud Console setup

These steps create the credentials that the app uses.

1. Open Google Cloud Console.
2. Select or create a project.
3. Go to **APIs & Services → OAuth consent screen**.
4. Choose **External** and create the consent screen.
5. Fill in:
   - App name: `Verdant Shop`
   - User support email: your email
   - Developer email: your email
6. Keep the default scopes: `openid`, `email`, `profile`.
7. If the app is still in **Testing**, add your Google account under **Test users**.
8. Go to **APIs & Services → Credentials → Create credentials → OAuth client ID**.
9. Choose **Web application**.
10. Add this authorized JavaScript origin:

```text
http://localhost:3000
```

11. Copy the **Client ID**.

### Why no callback URL?

This app does not use the authorization-code flow. There is no server-side redirect back from Google. The Google JavaScript library returns an ID token directly to the browser, and the browser posts that token to the backend.

If Google asks for a redirect URI, `http://localhost:3000` is enough for local development, but the app does not depend on a redirect callback.

### About the client secret

A client secret is used when a backend exchanges an authorization code for tokens. This implementation never performs that exchange. The backend only verifies an ID token that was already issued to the browser.

Therefore:

- Do not put the client secret in `.env`.
- Do not put it in Nuxt runtime config.
- Do not paste it into frontend code.
- If it was shared or exposed, rotate it in Google Cloud Console.

---

## 3. Phase 2 — Environment configuration

### 3.1 `.env`

In the project root:

```text
C:\Users\USER\OneDrive\Desktop\Practice Project\practice payment\.env
```

Set these two values to the **same Google Web Client ID**:

```dotenv
# Backend needs the client ID to verify the audience of the ID token.
GOOGLE_CLIENT_ID=951438266294-5tpjijnkqk5psai43laeqkc024q81648.apps.googleusercontent.com

# Browser needs the client ID to initialize the official Google button.
NUXT_PUBLIC_GOOGLE_CLIENT_ID=951438266294-5tpjijnkqk5psai43laeqkc024q81648.apps.googleusercontent.com
```

Notes:

- `NUXT_PUBLIC_` means the value is safe to expose to the browser.
- `GOOGLE_CLIENT_ID` is also the public client ID, not a secret.
- Both must match. If they differ, Google will issue a token for one audience and the backend will reject it.

### 3.2 `docker-compose.yml`

Backend receives the value through `env_file: .env`, and `pydantic-settings` reads `GOOGLE_CLIENT_ID`.

Frontend receives the value through Nuxt public runtime config:

```yaml
frontend:
  environment:
    NUXT_PUBLIC_GOOGLE_CLIENT_ID: ${NUXT_PUBLIC_GOOGLE_CLIENT_ID}
```

### 3.3 Apply the configuration

```powershell
docker compose up -d --build backend frontend
```

After this command:

- `/api/auth/google` is configured on the backend.
- `/login` and `/register` render the real Google button.

---

## 4. Phase 3 — Backend implementation

### 4.1 Dependency

File: `backend/requirements.txt`

```txt
google-auth==2.38.0
requests==2.32.3
```

Explanation:

- `google-auth` verifies Google ID tokens.
- `requests` is required by `google.auth.transport.requests.Request`, which fetches Google's public signing keys.

Install locally when running tests outside Docker:

```powershell
pip install google-auth==2.38.0 requests==2.32.3
```

### 4.2 Settings

File: `backend/app/core/config.py`

```python
class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Existing app settings...
    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/postgres"
    jwt_secret: str = "dev-only-secret-change-me"
    jwt_expire_minutes: int = 1440

    # Google sign-in: loaded from GOOGLE_CLIENT_ID in .env.
    # Empty default means Google sign-in is disabled.
    google_client_id: str = ""
```

The global `settings` object is later imported by the Google service.

### 4.3 Request schema

File: `backend/app/schemas/auth.py`

```python
class GoogleTokenIn(BaseModel):
    # The frontend sends the short-lived Google ID token here.
    # We reject an empty string at the schema level.
    id_token: str = Field(min_length=1)
```

Request body shape:

```json
{
  "id_token": "google-id-token-from-browser"
}
```

### 4.4 Google verification service

File: `backend/app/services/google.py`

```python
import secrets

from fastapi import HTTPException, status
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from sqlalchemy.orm import Session

from ..core.config import settings
from ..core.security import hash_password
from ..models import User


def verify_token(token: str) -> dict:
    # If no client ID is configured, fail clearly instead of trying verification.
    if not settings.google_client_id:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google sign-in is not configured",
        )

    try:
        # google-auth checks:
        # - signature using Google public keys
        # - iss (issuer)
        # - aud (audience) equals our configured client ID
        # - exp (expiry)
        # This is the security boundary of the whole feature.
        claims = id_token.verify_oauth2_token(
            token,
            Request(),
            settings.google_client_id,
        )
    except (ValueError, GoogleAuthError):
        # Anything that fails verification is treated as an invalid token.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google token",
        )

    # Do not create a local account from an unverified Google email.
    if not claims.get("email_verified"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google email is not verified",
        )

    email = str(claims.get("email") or "").strip().lower()
    if not email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account has no email",
        )

    return claims


def get_or_create_user(db: Session, claims: dict) -> User:
    # Normalize email first so Google login matches normal login reliably.
    email = str(claims["email"]).strip().lower()

    # If the user already exists, link Google sign-in to that account.
    user = db.query(User).filter(User.email == email).first()
    if user:
        return user

    # Use Google display name, or the email prefix as a fallback.
    name = str(claims.get("name") or email.split("@")[0]).strip()[:120] or email.split("@")[0]

    # This user has no usable local password.
    # A random password hash keeps the database column non-null and prevents
    # someone from guessing or choosing a password for this Google-only user.
    user = User(
        email=email,
        full_name=name,
        password_hash=hash_password(secrets.token_urlsafe(32)),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
```

### 4.5 Backend endpoint

File: `backend/app/api/routes/auth.py`

```python
@router.post("/google", response_model=TokenOut)
def google_sign_in(payload: GoogleTokenIn, db: Session = Depends(get_db)):
    # 1. Verify the Google ID token and get trusted claims.
    claims = verify_token(payload.id_token)

    # 2. Find or create the local Verdant user.
    user = get_or_create_user(db, claims)

    # 3. Return the same JWT response used by normal email/password login.
    return TokenOut(
        access_token=create_access_token(user),
        user=UserOut.model_validate(user),
    )
```

File: `backend/app/main.py`

```python
# All route modules are mounted under /api.
# auth.py has prefix="/auth", so /google becomes /api/auth/google.
for router in (auth, products, cart, checkout, orders, payments, users, webhooks):
    app.include_router(router.router, prefix="/api")
```

### 4.6 Backend endpoint contract

| Endpoint | Method | Request body | Success | Main errors |
| --- | --- | --- | --- | --- |
| `/api/auth/google` | POST | `{ "id_token": "..." }` | `200` + Verdant JWT and user | `503` not configured, `401` invalid token, `401` email not verified, `401` no email |

Success response example:

```json
{
  "access_token": "verdant-jwt-here",
  "token_type": "bearer",
  "user": {
    "id": "user-uuid",
    "email": "student@example.com",
    "full_name": "Student Name",
    "created_at": "2026-11-30T00:00:00"
  }
}
```

### 4.7 Backend testing

File: `backend/tests/test_auth.py`

The test mocks Google token verification so it does not need a real Google account:

```python
def test_google_sign_in_creates_user(client, monkeypatch):
    # Pretend google-auth verified this token and returned trusted claims.
    monkeypatch.setattr(
        "google.id_token.verify_oauth2_token",
        lambda *args, **kwargs: {
            "email": "google.user@example.com",
            "email_verified": True,
            "name": "Google User",
        },
    )

    # Call our own endpoint with the fake ID token.
    response = client.post("/api/auth/google", json={"id_token": "fake-google-token"})
    assert response.status_code == 200

    # Our endpoint must return the app's own JWT, not the Google token.
    assert response.json()["access_token"]

    # The endpoint must also persist a local user.
    with SessionLocal() as db:
        user = db.query(User).filter(User.email == "google.user@example.com").first()
        assert user is not None
```

Run:

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

Expected result:

```text
4 passed
```

---

## 5. Phase 4 — Frontend implementation

### 5.1 Public runtime config

File: `frontend/nuxt.config.ts`

```ts
runtimeConfig: {
  // Private/server-side API base used during SSR.
  apiBase: "http://localhost:8000/api",

  public: {
    // Browser-facing backend URL.
    apiBase: "http://localhost:8000/api",

    // Public Google client ID, filled by NUXT_PUBLIC_GOOGLE_CLIENT_ID.
    googleClientId: "",
  },
},
```

The browser reads this with:

```ts
const config = useRuntimeConfig();
const clientId = config.public.googleClientId;
```

### 5.2 TypeScript typing for the Google SDK

File: `frontend/types/shims.d.ts`

```ts
interface Window {
  google?: {
    accounts: {
      id: {
        // Called with the client ID and callback from GoogleSignInButton.vue.
        initialize(options: {
          client_id: string;
          callback: (response: { credential: string }) => void;
        }): void;

        // Draws the official Google button inside a DOM element.
        renderButton(parent: HTMLElement, options: Record<string, unknown>): void;
      };
    };
  };
}
```

### 5.3 Auth store method

File: `frontend/stores/auth.ts`

```ts
async function google(idToken: string) {
  // Send Google's ID token to OUR backend.
  // The backend verifies it and returns a Verdant JWT.
  const data = await $fetch<TokenResponse>(`${config.public.apiBase}/auth/google`, {
    method: "POST",
    body: { id_token: idToken },
  });

  // Save the Verdant JWT and user in the same way as normal login.
  persist(data);
}
```

This is the exact frontend call to the backend endpoint:

```text
POST http://localhost:8000/api/auth/google
```

The existing `persist()` function stores:

```ts
localStorage.setItem("verdant_token", data.access_token);
localStorage.setItem("verdant_user", JSON.stringify(data.user));
```

Later API calls use that token:

File: `frontend/composables/useApi.ts`

```ts
if (options.auth !== false && auth.token) {
  headers.Authorization = `Bearer ${auth.token}`;
}
```

### 5.4 Google button component

File: `frontend/components/auth/GoogleSignInButton.vue`

```vue
<script setup lang="ts">
import { apiMessage } from "~/composables/useApi";

// Parent pages can pass ?redirect=... so users return to where they started.
const props = withDefaults(defineProps<{ redirect?: string }>(), { redirect: "/" });

const config = useRuntimeConfig();
const auth = useAuthStore();
const buttonEl = ref<HTMLElement | null>(null);
const error = ref("");
const loading = ref(false);

// The public client ID comes from NUXT_PUBLIC_GOOGLE_CLIENT_ID.
const clientId = computed(() => String(config.public.googleClientId || ""));

// If no client ID exists, do not load Google's SDK.
const enabled = computed(() => clientId.value.length > 0);

// Google calls this function with an ID token after the user signs in.
async function handleCredential(response: { credential: string }) {
  error.value = "";
  loading.value = true;
  try {
    // Send the Google token to our backend and store our own JWT.
    await auth.google(response.credential);
    await navigateTo(props.redirect || "/");
  } catch (err) {
    error.value = apiMessage(err);
  } finally {
    loading.value = false;
  }
}

function renderButton() {
  if (!enabled.value || !window.google || !buttonEl.value) return;

  // Initialize Google Identity Services with our public client ID.
  window.google.accounts.id.initialize({
    client_id: clientId.value,
    callback: handleCredential,
  });

  // Google renders its official button into this element.
  window.google.accounts.id.renderButton(buttonEl.value, {
    theme: "outline",
    size: "large",
    width: 280,
    text: "continue_with",
    shape: "rectangular",
  });
}

onMounted(() => {
  if (!enabled.value) return;

  // SDK already loaded by another component/page.
  if (window.google) {
    renderButton();
    return;
  }

  // Load Google Identity Services only in the browser.
  const script = document.createElement("script");
  script.src = "https://accounts.google.com/gsi/client";
  script.async = true;
  script.defer = true;
  script.onload = renderButton;
  document.head.appendChild(script);
});
</script>

<template>
  <div class="space-y-3">
    <Alert v-if="error" tone="error">{{ error }}</Alert>

    <!-- Google injects the button here when enabled. -->
    <div v-if="enabled" ref="buttonEl" class="flex min-h-11 w-full justify-center" />

    <!-- Helpful fallback while the client ID is not configured. -->
    <div
      v-else
      class="rounded-lg border border-dashed border-border px-3 py-3 text-center text-xs text-muted-foreground"
    >
      Google sign-in is not configured. Add the client ID to `.env` to enable it.
    </div>

    <p v-if="loading" class="text-center text-xs text-muted-foreground">
      Signing in with Google...
    </p>
  </div>
</template>
```

### 5.5 How the button is used in pages

File: `frontend/components/auth/LoginForm.vue`

```vue
<!-- Existing email/password login form above... -->

<div class="relative my-5">
  <div class="absolute inset-0 flex items-center">
    <span class="w-full border-t border-border" />
  </div>
  <div class="relative flex justify-center text-xs uppercase">
    <span class="bg-card px-2 text-muted-foreground">or</span>
  </div>
</div>

<!-- Reuse the same Google component and pass the redirect target. -->
<GoogleSignInButton :redirect="redirect" />
```

File: `frontend/components/auth/RegisterForm.vue`

```vue
<!-- Same pattern on the registration page. -->
<GoogleSignInButton :redirect="redirect" />
```

Because Nuxt auto-imports components from `~/components`, there is no manual import needed in these forms.

### 5.6 Frontend call flow in plain words

1. The page loads `LoginForm.vue` or `RegisterForm.vue`.
2. Those forms render `<GoogleSignInButton />`.
3. The component reads `config.public.googleClientId`.
4. The component loads Google's JavaScript SDK.
5. `window.google.accounts.id.initialize()` receives the client ID and callback.
6. `window.google.accounts.id.renderButton()` draws the official Google button.
7. User clicks the button and approves.
8. Google calls `handleCredential({ credential })`.
9. `credential` is the Google ID token.
10. `auth.google(credential)` posts it to `/api/auth/google`.
11. The backend returns a Verdant JWT.
12. `persist(data)` stores the JWT and user.
13. The user is redirected to `/` or the supplied redirect path.

---

## 6. Phase 5 — Backend and frontend connection summary

### 6.1 What the browser sends

```http
POST /api/auth/google HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "id_token": "eyJhbGciOiJSUzI1NiIsImtpZCI6..."
}
```

### 6.2 What the backend does

1. Reads `id_token` into `GoogleTokenIn`.
2. Calls `verify_token()`.
3. `google-auth` fetches Google public keys and verifies the token.
4. Checks `email_verified`.
5. Normalizes the email.
6. Finds or creates a local `User`.
7. Creates a Verdant JWT with `create_access_token(user)`.
8. Returns `TokenOut`.

### 6.3 What the frontend does with the response

```ts
persist({
  access_token: "...",
  token_type: "bearer",
  user: { ... },
});
```

After that, protected API calls include:

```http
Authorization: Bearer <verdant-jwt>
```

---

## 7. Phase 6 — Run and verify

### 7.1 Rebuild after changing `.env`

```powershell
docker compose up -d --build backend frontend
```

### 7.2 Check container status

```powershell
docker compose ps backend frontend
```

Expected: both containers are `Up`.

### 7.3 Check Google config on the backend

With the client ID configured, a dummy token should be rejected as invalid, not reported as unconfigured:

```powershell
try {
  Invoke-WebRequest -UseBasicParsing `
    -Method Post `
    -Uri "http://localhost:8000/api/auth/google" `
    -ContentType "application/json" `
    -Body '{"id_token":"dummy"}'
} catch {
  [int]$_.Exception.Response.StatusCode
  $_.ErrorDetails.Message
}
```

Expected:

```text
401
{"detail":"Invalid Google token"}
```

If the client ID were missing, the response would be:

```text
503
{"detail":"Google sign-in is not configured"}
```

### 7.4 Check the frontend page

Open:

```text
http://localhost:3000/login
http://localhost:3000/register
```

Expected:

- Official **Continue with Google** button appears.
- If the client ID is missing, the page shows the fallback message instead.

### 7.5 Run checks

```powershell
cd backend
.\.venv\Scripts\python -m pytest -q
```

```powershell
cd frontend
npm run typecheck
npm run build
```

Previously verified results:

```text
backend: 4 passed
frontend typecheck: passed
frontend build: passed
```

---

## 8. Security decisions to explain in class

### 8.1 Why not use the client secret in the frontend?

The frontend is public. Anything shipped to the browser can be read by anyone. A client secret only belongs on a trusted server, and this flow does not need one.

### 8.2 Why does the backend verify the ID token again?

The browser could be tampered with. The backend must not trust a token just because the frontend says it came from Google. `google-auth` verifies the signature, audience, issuer, and expiry.

### 8.3 Why check `email_verified`?

It prevents an account with an unverified email address from being linked to a local user identity.

### 8.4 Why assign a random password to Google-only users?

The database requires a password hash for local users. A random 32-byte value cannot be guessed and makes password login unusable for Google-only accounts.

### 8.5 Why link by email?

If a normal account already exists with the same verified email, Google sign-in should sign into that account rather than creating a duplicate. In a production system with stricter requirements, this linking policy should be reviewed carefully.

### 8.6 Why return a Verdant JWT?

The rest of the application only needs one authentication model. Cart, orders, profile, and checkout all use the app's JWT, not Google tokens.

### 8.7 What must change for production?

- Replace `http://localhost:3000` with the real HTTPS domain.
- Add that domain to Google authorized JavaScript origins.
- Update `FRONTEND_URL`, `NUXT_PUBLIC_SITE_URL`, and `NUXT_PUBLIC_API_BASE`.
- Use HTTPS everywhere.
- Rotate any secret that was ever exposed.

---

## 9. Troubleshooting table

| Symptom | Cause | Fix |
| --- | --- | --- |
| Button shows "Google sign-in is not configured" | `NUXT_PUBLIC_GOOGLE_CLIENT_ID` empty | Set it in `.env`, rebuild frontend |
| Backend returns `503 Google sign-in is not configured` | `GOOGLE_CLIENT_ID` empty | Set it in `.env`, rebuild backend |
| `401 Invalid Google token` | Client IDs differ, token expired, or origin mismatch | Make both env values identical; ensure `http://localhost:3000` is an authorized JS origin |
| `Origin not allowed` from Google | Exact origin not registered | Add the exact origin including protocol and port |
| `Google email is not verified` | Google account email not verified | Use a verified Google account |
| Test user cannot sign in | App is in Testing and user not added | Add the account under OAuth consent screen test users |
| Client secret appears in repo | Security mistake | Remove it, rotate it in Google Cloud Console |

---

## 10. Suggested class presentation roadmap

Use this order when explaining the feature:

1. **Problem statement** — users want fast login without managing another password.
2. **Architecture choice** — Google Identity Services ID token plus local JWT.
3. **Google Console setup** — client ID, test users, authorized JavaScript origin, no callback URI.
4. **Environment wiring** — `.env`, `GOOGLE_CLIENT_ID`, `NUXT_PUBLIC_GOOGLE_CLIENT_ID`.
5. **Frontend implementation** — SDK load, button render, credential callback, store method.
6. **Backend implementation** — schema, `verify_token()`, `get_or_create_user()`, `/api/auth/google`.
7. **Security discussion** — why the backend verifies, why no client secret, why email verification matters.
8. **Demo** — open `/login`, click Google button, sign in, show stored JWT and redirect.
9. **Failure cases** — missing client ID, invalid token, unverified email, wrong origin.
10. **Production readiness** — HTTPS domain, consent screen, secret rotation, linking policy.

Closing statement:

> The Google button is only the entry point. The important engineering work is the backend verification and the conversion of a trusted Google identity into the application's own authenticated session.
