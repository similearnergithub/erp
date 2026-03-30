# ERP PO Management System

A full Purchase Order (PO) Management System built with FastAPI, PostgreSQL, HTML/CSS/Bootstrap, and JavaScript.

## Features

- OAuth login using GitHub (public Identity Provider) and JWT-based API auth.
- PostgreSQL schema with strong relational integrity:
  - Vendors
  - Products
  - Purchase Orders
  - Purchase Order Items
  - Users (for OAuth identities)
- Dashboard page listing all purchase orders.
- Create PO page with dynamic multi-row product entry.
- Backend business logic that auto-calculates:
  - Subtotal
  - 5% tax
  - Total amount
- Optional Gen-AI style helper endpoint:
  - Auto-description button for product marketing text.

## Tech Stack

- Backend: FastAPI, SQLAlchemy
- Database: PostgreSQL
- Frontend: HTML5, CSS3, Bootstrap, Vanilla JS
- Auth: OAuth2 (GitHub) + JWT

## Project Structure

```text
app/
  api/
  core/
  db/
  models/
  schemas/
  services/
main.py
templates/
static/
sql/init.sql
requirements.txt
```

## Setup Instructions

1. Create and activate virtual environment.

```bash
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies.

```bash
pip install -r requirements.txt
```

3. Create PostgreSQL database.

```sql
CREATE DATABASE erp_po_db;
```

4. Configure environment variables.

```bash
copy .env.example .env
```

Fill in:

- `DATABASE_URL`
- `SECRET_KEY`
- `GITHUB_CLIENT_ID`
- `GITHUB_CLIENT_SECRET`
- `OAUTH_REDIRECT_URI`

5. Run SQL schema + seed data.

```bash
psql -U postgres -d erp_po_db -f sql/init.sql
```

6. Start app.

```bash
uvicorn main:app --reload
```

7. Open in browser.

- `http://127.0.0.1:8000/login`

## API Endpoints

- `GET /api/vendors`
- `POST /api/vendors`
- `GET /api/products`
- `POST /api/products`
- `POST /api/products/auto-description`
- `GET /api/purchase-orders`
- `GET /api/purchase-orders/{po_id}`
- `POST /api/purchase-orders`

All `/api/*` routes require JWT Bearer token.

## Business Logic Notes

- PO total is calculated server-side only.
- Formula:
  - `subtotal = sum(quantity * unit_price)`
  - `tax = subtotal * 0.05`
  - `total = subtotal + tax`
- Stock is reduced when PO is successfully created.
- Transactions are rolled back on failure.

## Database Design Rationale

The schema is designed to maintain data correctness and support real purchase workflows:

- `vendors` is the supplier master table (`id` as PK).
- `products` is the inventory master table (`id` as PK, unique `sku`).
- `purchase_orders` stores order headers and references `vendors.id` through `vendor_id` (FK).
- `purchase_order_items` stores line items and references both `purchase_orders.id` and `products.id` (FKs).

Why this design:

- One vendor can have many purchase orders (1:N).
- One purchase order can have many line items (1:N).
- One product can appear in many line items across orders (1:N).
- Header + line split keeps the model normalized and avoids repeating vendor/order data per line.

Integrity controls in PostgreSQL:

- Primary keys on all tables.
- Foreign keys with `ON DELETE RESTRICT`/`CASCADE` where appropriate.
- Unique constraints (`products.sku`, `purchase_orders.reference_no`, `users.email`).
- Domain checks (positive quantity, non-negative stock, rating bounds).

## Evaluation Mapping

- Data Integrity:
  - Proper PK/FK usage in PostgreSQL schema and SQLAlchemy models.
  - Server-side total calculation and stock updates in a transaction-safe flow.
- Code Quality:
  - Modular architecture: `api/`, `services/`, `models/`, `schemas/`, `db/`.
  - Validation with Pydantic schemas and explicit HTTP errors.
  - Error handling with `try/except` around critical DB writes.
- Frontend:
  - Responsive layout built with Bootstrap + CSS, using Flexbox/Grid classes.
  - Clean UX for dashboard and create-PO pages.
- Problem Solving:
  - Dynamic "Add Row" logic in frontend form supports multi-item PO entry.
  - Real-time subtotal/tax/total updates and stock checks before commit.
- Communication:
  - This README documents setup, architecture, API surface, and business logic.

## Important Note

For assignment submission, record a 2-minute demo showing:

1. OAuth login
2. Dashboard view
3. Create PO with multiple rows
4. Total calculation with 5% tax
