# JobHive API

India's Unified Job Aggregator Platform — Django REST API.

## Quick Start (Local)

```bash
cp .env.example .env       # fill in values
source venv/bin/activate
python3 manage.py migrate
python3 manage.py runserver
```

Base URL: `http://localhost:8000`

---

## Postman

Import `JobHive.postman_collection.json` into Postman.

The collection has a pre-configured Bearer auth using `{{access_token}}`. After you hit **Google Login**, the access and refresh tokens are saved to collection variables automatically — every subsequent request picks them up.

---

## Authentication

All endpoints require a valid JWT Bearer token **except**:
- `POST /api/auth/google/` — login
- `POST /api/auth/token/refresh/` — token refresh
- `GET /api/plans/` — pricing page
- `POST /api/payments/webhook/razorpay/` — Razorpay server callback

Add to every authenticated request:
```
Authorization: Bearer <access_token>
```

Access tokens expire in **15 minutes**. Use the refresh token to get a new pair.

---

## Endpoints

### Auth — `/api/auth/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/google/` | None | Google Sign-In. Body: `{ "id_token": "" }` |
| POST | `/token/refresh/` | None | Body: `{ "refresh": "" }` |
| POST | `/logout/` | Bearer | Blacklists refresh token. Body: `{ "refresh": "" }` |
| GET | `/me/` | Bearer | Get profile |
| PATCH | `/me/` | Bearer | Update name + profile fields |
| GET | `/preferences/` | Bearer | Get job preferences |
| PATCH | `/preferences/` | Bearer | Update preferences |

**Google Login — success response:**
```json
{
  "user": { "id": 1, "email": "user@example.com", "first_name": "Ankit", ... },
  "access": "<jwt_access_token>",
  "refresh": "<jwt_refresh_token>"
}
```

**Google Login — failure (user not found / no subscription):**
```json
{ "error": "Please contact administrator.", "code": "NOT_AUTHORISED" }
```

---

### Jobs — `/api/`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/jobs/` | List jobs (filtered) |
| GET | `/jobs/search/?q=` | Full-text search |
| GET | `/jobs/suggest/?q=` | Autocomplete titles (min 2 chars) |
| GET | `/jobs/trending/` | Most recently posted |
| GET | `/jobs/<uuid>/` | Job detail |
| POST | `/jobs/<uuid>/save/` | Bookmark a job |
| DELETE | `/jobs/<uuid>/save/` | Remove bookmark |
| GET | `/jobs/saved/` | My saved jobs |
| POST | `/jobs/<uuid>/apply/` | Track an application |
| PATCH | `/jobs/<uuid>/apply/` | Update application status |
| GET | `/jobs/applications/` | My applications |

**Job list query params:**

| Param | Values | Example |
|-------|--------|---------|
| `location` | any string | `Bangalore` |
| `location_type` | `remote` `onsite` `hybrid` | `remote` |
| `employment_type` | `full_time` `part_time` `contract` `internship` | `full_time` |
| `experience_level` | `entry` `mid` `senior` `lead` `executive` | `mid` |
| `category` | category slug | `engineering` |
| `salary_min` | integer | `50000` |
| `salary_max` | integer | `200000` |
| `skills` | comma-separated slugs | `python,django` |
| `remote` | `true` | `true` |
| `posted_within` | days | `7` |
| `sort` | `date` `salary` | `date` |
| `page` | integer | `1` |

**Application status values:** `interested` · `applied` · `interviewing` · `offered` · `rejected`

---

### Companies — `/api/`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/companies/` | List companies (`?q=` for name search) |
| GET | `/companies/<uuid>/` | Company detail |
| GET | `/companies/<uuid>/jobs/` | Jobs at a company |

---

### Meta — `/api/`

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/categories/` | All categories (no pagination) |
| GET | `/tags/` | All tags/skills (`?q=` to filter) |
| GET | `/locations/` | Distinct cities across active jobs |
| GET | `/stats/` | `total_jobs`, `total_companies`, source breakdown |

---

### Payments — `/api/`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/plans/` | None | Pricing plans |
| GET | `/subscription/` | Bearer | My subscription status |
| POST | `/payments/order/` | Bearer | Create Razorpay order |
| POST | `/payments/verify/` | Bearer | Verify payment after checkout |
| POST | `/payments/webhook/razorpay/` | None | Razorpay server webhook |

**Create Order — request:**
```json
{ "plan_slug": "pro_monthly" }
```
Plan slugs: `pro_monthly` · `pro_yearly`

**Create Order — response:**
```json
{
  "order_id": "order_xxxxxxxxxxxx",
  "amount": 49900,
  "currency": "INR",
  "public_key": "rzp_test_xxxx",
  "plan": { "id": 1, "name": "Pro Monthly", "price": "499.00", ... }
}
```

**Verify Payment — request:**
```json
{
  "razorpay_order_id": "order_xxxxxxxxxxxx",
  "razorpay_payment_id": "pay_xxxxxxxxxxxx",
  "razorpay_signature": "<hmac_sha256_signature>"
}
```

**Razorpay Webhook** — configure this URL in the Razorpay Dashboard:
```
POST /api/payments/webhook/razorpay/
Header: X-Razorpay-Signature: <signature>
```
Handles `payment.captured` (activates subscription) and `payment.failed`.

---

## Pagination

All list endpoints are paginated (except `/categories/`, `/tags/`):

```json
{
  "count": 120,
  "next": "http://localhost:8000/api/jobs/?page=2",
  "previous": null,
  "results": [...]
}
```

Default page size: **20**.

---

## Error Format

```json
{
  "error": { "field": ["error message"] },
  "status_code": 400
}
```
