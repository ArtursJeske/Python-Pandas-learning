"""Generate practice data for learning pandas.

Creates (all from the same fictional Baltic coffee-shop chain):
    cafe.xlsx  - Excel workbook with 5 sheets (orders, products, stores, employees, targets)
    cafe.json  - nested customer records (good for pd.json_normalize)
    cafe.sql   - SQL script: CREATE TABLE + INSERT statements (SQLite syntax)
    cafe.db    - ready-to-use SQLite database built from cafe.sql

All people, emails and numbers are made up. Re-run to regenerate (fixed seed = same data).
"""

import json
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
random.seed(42)
OUT = Path(__file__).parent

# ---------------------------------------------------------------- stores
stores = pd.DataFrame({
    "store_id": [1, 2, 3, 4, 5],
    "city": ["Riga", "Tallinn", "Vilnius", "Riga", "Kaunas"],
    "country": ["Latvia", "Estonia", "Lithuania", "Latvia", "Lithuania"],
    "opened": pd.to_datetime(["2019-03-01", "2020-06-15", "2021-01-10", "2022-09-01", "2024-04-20"]),
    "size_m2": [120, 95, 110, 60, 75],
    "has_terrace": [True, False, True, False, True],
})

# ---------------------------------------------------------------- products
products = pd.DataFrame({
    "product_id": range(101, 113),
    "name": ["Espresso", "Cappuccino", "Latte", "Flat White", "Green Tea", "Black Tea",
             "Croissant", "Cheesecake", "Carrot Cake", "Bagel", "Orange Juice", "Hot Chocolate"],
    "category": ["Coffee", "Coffee", "Coffee", "Coffee", "Tea", "Tea",
                 "Bakery", "Dessert", "Dessert", "Bakery", "Drinks", "Drinks"],
    "price": [2.50, 3.80, 4.20, 4.00, 3.00, 2.80, 2.90, 5.50, 5.20, 4.50, 3.90, 3.60],
    "cost":  [0.60, 1.10, 1.30, 1.20, 0.50, 0.40, 1.10, 2.20, 2.00, 1.80, 1.60, 1.00],
})

# ---------------------------------------------------------------- employees
first = ["Anna", "Janis", "Liis", "Tomas", "Marta", "Karlis", "Egle", "Mart", "Ieva",
         "Andrius", "Kristiina", "Edgars", "Ruta", "Priit", "Laura", "Mantas", "Elina", "Rasmus"]
last = ["Ozola", "Berzins", "Tamm", "Kazlauskas", "Kalnina", "Liepins", "Jankauskaite",
        "Saar", "Petraityte", "Vaitkus", "Kask", "Zarins", "Paulauskiene", "Mets",
        "Krumina", "Butkus", "Sile", "Ilves"]
roles = ["Manager"] * 5 + ["Barista"] * 9 + ["Cashier"] * 4
emp_store = [1, 2, 3, 4, 5] + list(rng.choice([1, 2, 3, 4, 5], size=13))
base_salary = {"Manager": 2200, "Barista": 1350, "Cashier": 1150}
employees = pd.DataFrame({
    "employee_id": range(1, 19),
    "first_name": first,
    "last_name": last,
    "store_id": emp_store,
    "role": roles,
    "hire_date": [pd.Timestamp("2019-03-01") + pd.Timedelta(days=int(d))
                  for d in rng.integers(0, 2000, size=18)],
    "monthly_salary": [base_salary[r] + int(rng.integers(-10, 30)) * 10 for r in roles],
})
employees.loc[[6, 13], "monthly_salary"] = np.nan  # missing values to practise fillna
stores["manager_id"] = [1, 2, 3, 4, 5]

# ---------------------------------------------------------------- customers (nested JSON)
cust_first = ["Olga", "Peteris", "Kati", "Lukas", "Inese", "Rokas", "Mari", "Arturs", "Greta",
              "Viktor", "Signe", "Jonas", "Helena", "Raivis", "Agne", "Kaspar", "Dace", "Matas",
              "Sandra", "Erik", "Zane", "Domas", "Kristel", "Uldis", "Austeja", "Siim",
              "Linda", "Paulius", "Evelin", "Martins"]
customers = []
for i, name in enumerate(cust_first, start=1):
    store = int(rng.choice(stores["store_id"]))
    points = int(rng.integers(0, 2500))
    tier = "Gold" if points > 1800 else "Silver" if points > 800 else "Bronze"
    joined = date(2022, 1, 1) + timedelta(days=int(rng.integers(0, 1000)))
    visits = sorted(
        [{"date": str(date(2026, 1, 1) + timedelta(days=int(d))),
          "store_id": int(rng.choice(stores["store_id"])),
          "amount": round(float(rng.uniform(2.5, 25)), 2)}
         for d in rng.integers(0, 90, size=int(rng.integers(0, 6)))],
        key=lambda v: v["date"],
    )
    customers.append({
        "customer_id": 1000 + i,
        "name": name,
        "email": f"{name.lower()}{i}@example.com" if i % 7 else None,  # some missing emails
        "joined": str(joined),
        "home_store_id": store,
        "loyalty": {"tier": tier, "points": points},
        "address": {
            "city": stores.loc[stores.store_id == store, "city"].item(),
            "country": stores.loc[stores.store_id == store, "country"].item(),
        },
        "favorite_products": sorted(random.sample(products["name"].tolist(), k=int(rng.integers(1, 4)))),
        "newsletter": bool(rng.random() < 0.6),
        "visits": visits,
    })

# ---------------------------------------------------------------- orders (main fact table)
n = 600
popularity = np.array([10, 14, 12, 8, 5, 4, 9, 4, 3, 5, 3, 4], dtype=float)
order_dates = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, size=n), unit="D")
hours = rng.choice(range(7, 21), size=n, p=np.array([5, 9, 10, 8, 6, 7, 8, 6, 5, 5, 4, 3, 2, 2]) / 80)
orders = pd.DataFrame({
    "order_id": range(1, n + 1),
    "order_datetime": order_dates + pd.to_timedelta(hours, unit="h")
                      + pd.to_timedelta(rng.integers(0, 60, size=n), unit="m"),
    "store_id": rng.choice(stores["store_id"], size=n, p=[0.28, 0.22, 0.2, 0.15, 0.15]),
    "product_id": rng.choice(products["product_id"], size=n, p=popularity / popularity.sum()),
    "quantity": rng.choice([1, 1, 1, 1, 2, 2, 3, 4], size=n),
    "discount_pct": rng.choice([0, 0, 0, 0, 0, 5, 10, 20], size=n),
    "payment_method": rng.choice(["Card", "Card", "Card", "Cash", "Mobile"], size=n),
    "customer_id": [int(rng.integers(1001, 1031)) if rng.random() < 0.55 else None for _ in range(n)],
})
orders["customer_id"] = orders["customer_id"].astype("Int64")  # nullable int: walk-in = <NA>
orders = orders.sort_values("order_datetime").reset_index(drop=True)
orders["order_id"] = range(1, n + 1)

# a little mess for data-cleaning practice
orders["quantity"] = orders["quantity"].astype("float")
orders.loc[rng.choice(n, 8, replace=False), "quantity"] = np.nan
orders["payment_method"] = orders["payment_method"].astype(object)
orders.loc[rng.choice(n, 12, replace=False), "payment_method"] = "card"
orders.loc[rng.choice(n, 4, replace=False), "payment_method"] = " Cash "
orders = pd.concat([orders, orders.iloc[[10, 200, 450]]]).reset_index(drop=True)  # 3 duplicate rows

# ---------------------------------------------------------------- monthly targets (wide -> melt practice)
targets = pd.DataFrame({
    "store_id": stores["store_id"],
    "city": stores["city"],
    "2026-01": [2400, 1900, 1800, 1200, 1100],
    "2026-02": [2300, 1850, 1750, 1150, 1100],
    "2026-03": [2600, 2000, 1900, 1300, 1250],
})

# ================================================================ write Excel
with pd.ExcelWriter(OUT / "cafe.xlsx", engine="openpyxl") as xw:
    orders.to_excel(xw, sheet_name="orders", index=False)
    products.to_excel(xw, sheet_name="products", index=False)
    stores.to_excel(xw, sheet_name="stores", index=False)
    employees.to_excel(xw, sheet_name="employees", index=False)
    targets.to_excel(xw, sheet_name="targets", index=False)
    for ws in xw.book.worksheets:  # readable column widths
        for col in ws.columns:
            ws.column_dimensions[col[0].column_letter].width = max(len(str(c.value or "")) for c in col) + 2
        ws.freeze_panes = "A2"

# ================================================================ write JSON
(OUT / "cafe.json").write_text(json.dumps(customers, indent=2, ensure_ascii=False), encoding="utf-8")


# ================================================================ write SQL
def sql_value(v):
    if v is None or v is pd.NA or (isinstance(v, float) and np.isnan(v)):
        return "NULL"
    if isinstance(v, (bool, np.bool_)):
        return "1" if v else "0"
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        v = round(float(v), 2)
        return str(int(v)) if v.is_integer() else repr(v)
    if isinstance(v, pd.Timestamp):
        v = v.strftime("%Y-%m-%d %H:%M:%S") if (v.hour or v.minute) else v.strftime("%Y-%m-%d")
    return "'" + str(v).replace("'", "''") + "'"


def inserts(table, df):
    cols = ", ".join(df.columns)
    rows = ",\n  ".join("(" + ", ".join(sql_value(v) for v in row) + ")"
                        for row in df.astype(object).itertuples(index=False))
    return f"INSERT INTO {table} ({cols}) VALUES\n  {rows};\n"


customers_flat = pd.DataFrame([{
    "customer_id": c["customer_id"], "name": c["name"], "email": c["email"], "joined": c["joined"],
    "home_store_id": c["home_store_id"], "tier": c["loyalty"]["tier"],
    "points": c["loyalty"]["points"], "newsletter": c["newsletter"],
} for c in customers])

schema = """-- Practice database for pandas: fictional Baltic coffee-shop chain (SQLite syntax)
-- Load in Python:  sqlite3.connect("cafe.db")  or  conn.executescript(open("cafe.sql").read())

DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS stores;

CREATE TABLE stores (
  store_id     INTEGER PRIMARY KEY,
  city         TEXT NOT NULL,
  country      TEXT NOT NULL,
  opened       DATE,
  size_m2      INTEGER,
  has_terrace  INTEGER,          -- 0/1
  manager_id   INTEGER
);

CREATE TABLE products (
  product_id  INTEGER PRIMARY KEY,
  name        TEXT NOT NULL,
  category    TEXT NOT NULL,
  price       REAL NOT NULL,
  cost        REAL NOT NULL
);

CREATE TABLE employees (
  employee_id     INTEGER PRIMARY KEY,
  first_name      TEXT,
  last_name       TEXT,
  store_id        INTEGER REFERENCES stores(store_id),
  role            TEXT,
  hire_date       DATE,
  monthly_salary  REAL
);

CREATE TABLE customers (
  customer_id    INTEGER PRIMARY KEY,
  name           TEXT,
  email          TEXT,
  joined         DATE,
  home_store_id  INTEGER REFERENCES stores(store_id),
  tier           TEXT,
  points         INTEGER,
  newsletter     INTEGER          -- 0/1
);

CREATE TABLE orders (
  order_id        INTEGER,        -- not a PK on purpose: table contains a few duplicate rows
  order_datetime  DATETIME,
  store_id        INTEGER REFERENCES stores(store_id),
  product_id      INTEGER REFERENCES products(product_id),
  quantity        INTEGER,
  discount_pct    INTEGER,
  payment_method  TEXT,
  customer_id     INTEGER REFERENCES customers(customer_id)   -- NULL = walk-in customer
);

"""
sql = (schema
       + inserts("stores", stores) + "\n"
       + inserts("products", products) + "\n"
       + inserts("employees", employees) + "\n"
       + inserts("customers", customers_flat) + "\n"
       + inserts("orders", orders))
(OUT / "cafe.sql").write_text(sql, encoding="utf-8")

# ================================================================ build SQLite db from the script
db_path = OUT / "cafe.db"
db_path.unlink(missing_ok=True)
with sqlite3.connect(db_path) as conn:
    conn.executescript(sql)
conn.close()

print(f"orders: {len(orders)} rows | products: {len(products)} | stores: {len(stores)} | "
      f"employees: {len(employees)} | customers: {len(customers)}")
print("Wrote cafe.xlsx, cafe.json, cafe.sql, cafe.db")
