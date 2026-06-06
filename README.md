# Currency Exchange ETL Pipeline & Power BI Analytics

> **Project TZ** — A complete ETL pipeline that automatically fetches currency exchange rates from the Central Bank of Uzbekistan (CBU), stores them in SQL, and visualizes them through a Power BI dashboard.

---

## 📋 Table of Contents

- [About the Project](#-about-the-project)
- [Technologies Used](#-technologies-used)
- [Project Structure](#-project-structure)
- [Database](#-database)
- [How the ETL Pipeline Works](#-how-the-etl-pipeline-works)
- [Getting Started](#-getting-started)
- [Power BI Dashboard](#-power-bi-dashboard)
- [Automation](#-automation)

---

## 📌 About the Project

This project simulates a **real Data Analyst workflow**. Daily currency exchange rates are fetched from the open JSON API of the Central Bank of Uzbekistan (CBU), loaded into a SQL database, cleaned using Python + pandas, and presented visually in a Power BI dashboard.

**Main Goal:** Track daily changes in currency exchange rates, perform automated analysis, and build a business-friendly dashboard.

**Data Source:** [CBU — Central Bank of Uzbekistan](https://cbu.uz/en/arkhiv-kursov-valyut/)

---

## 🛠 Technologies Used

| Library / Technology    | Purpose                                                  |
|-------------------------|----------------------------------------------------------|
| **Python 3.x**          | Core of the ETL pipeline                                 |
| **requests**            | Sending requests to the CBU JSON API                     |
| **json**                | Parsing the JSON response                                |
| **pandas**              | Data cleaning and transformation                         |
| **sqlalchemy**          | Connecting to the database via `create_engine`           |
| **deep-translator**     | `GoogleTranslator` — translating currency names          |
| **datetime**            | Working with dates and times                             |
| **config.py**           | DB connection path and settings                          |
| **SQL Server / PostgreSQL** | Database                                             |
| **Power BI Desktop**    | Dashboard and visualizations                             |
| **Windows Task Scheduler** | Automating the pipeline                              |

---

## 📂 Project Structure

```
currency_exchange_project/
│
├── config.py                  # DB connection settings and constants
├── extract_to_raw.py          # Fetch data from CBU + load to raw table
├── transform_to_clean.py      # Clean raw data + load to clean table
├── run_pipeline.py            # Run the complete pipeline
├── requirements.txt           # List of Python libraries
├── README.md                  # Project documentation (this file)
│
├── sql/
│   └── CREATE_DATABASE.sql    # Create the database
│
└── logs/
    └── etl_log.txt            # Log file for each pipeline run
```

---

## 🗄 Database

The project uses **2 tables**:

### 1. `raw_currency_rates` — Raw Data Table

Data fetched from CBU is stored **without any modifications**.

| Column         | Description                                  |
|----------------|----------------------------------------------|
| `raw_id`       | Primary key (auto increment)                 |
| `ccy`          | Currency code (e.g. USD, EUR)                |
| `ccy_nm_uz`    | Currency name (Uzbek)                        |
| `ccy_nm_ru`    | Currency name (Russian)                      |
| `ccy_nm_en`    | Currency name (English)                      |
| `nominal`      | Nominal value                                |
| `rate`         | Exchange rate (in UZS)                       |
| `diff`         | Daily difference                             |
| `date`         | Date of the exchange rate                    |
| `loaded_at`    | Time the ETL loaded the data                 |
| `source_system`| Data source (`CBU_JSON`)                     |
| `raw_json`     | Original JSON record                         |

---

### 2. `clean_currency_rates` — Cleaned Data Table

Transformed data ready for Power BI and analytics.

| Column             | Description                                            |
|--------------------|--------------------------------------------------------|
| `clean_id`         | Primary key                                            |
| `currency_code`    | Currency code                                          |
| `currency_name`    | Currency name (English)                                |
| `nominal`          | Nominal value                                          |
| `rate_uzs`         | Exchange rate (in UZS)                                 |
| `diff_uzs`         | Daily change                                           |
| `rate_date`        | Date of the exchange rate                              |
| `loaded_at`        | Load timestamp                                         |
| `rate_per_unit`    | Rate per one unit (`rate / nominal`)                   |
| `change_direction` | Direction of change (`Increased` / `Decreased` / `No Change`) |
| `is_appreciated`   | `Yes` if the rate has increased                        |
| `is_depreciated`   | `No` if the rate has decreased                         |

---

## 🔄 How the ETL Pipeline Works

The pipeline consists of **3 stages**:

```
[ CBU API ]
     │
     ▼  (1) EXTRACT
[ Fetch JSON data ]
     │
     ▼  (2) LOAD RAW
[ Write to raw_currency_rates table ]
     │
     ▼  (3) TRANSFORM
[ pandas: clean, calculate, add flags ]
     │
     ▼  (4) LOAD CLEAN
[ Write to clean_currency_rates table ]
     │
     ▼
[ Power BI Dashboard ]
```

### Stage Descriptions

**1️⃣ Extract (`extract_to_raw.py`)**
- A request is sent to the CBU JSON endpoint using `requests`
- The response status code is validated
- Data is imported into the SQL database via `pd.to_sql`

**2️⃣ Transform (`transform_to_clean.py`)**
- Raw table is read into a pandas DataFrame
- Duplicates are removed
- Data types (`rate`, `diff`, `nominal`) are converted to `float` / `date`
- `NULL` values are checked
- New columns are calculated:
  - `rate_per_unit = rate / nominal`
  - `change_direction` — determined based on the `diff` value
  - `is_appreciated` and `is_depreciated` — Yes/No flags
- Duplicate check is performed based on `currency_code + rate_date` combination

**3️⃣ Load Clean**
- The cleaned DataFrame is imported into the `clean_currency_rates` SQL table via `pd.to_sql`

---

## 🚀 Getting Started

### 1. Install Requirements

Contents of `requirements.txt`:
```
requests
pandas
sqlalchemy
deep-translator
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Configuration

Enter the DB connection string in `config.py`:

```python
# config.py
# For SQL Server:
# path = "mssql+pyodbc://user:password@server/currency_db?driver=ODBC+Driver+17+for+SQL+Server"

CBU_URL       = "https://cbu.uz/en/arkhiv-kursov-valyut/json/"
SOURCE_SYSTEM = "CBU_JSON"
```

> **Note:** Only `path` is imported from `config.py` — this is the connection string for SQLAlchemy's `create_engine(path)`.

### 3. Create SQL Tables

```sql
-- Run in SQL Server
\i sql/CREATE_DATABASE.sql
```

### 4. Run the Pipeline

```bash
# Full pipeline (extract + transform + load)
python run_pipeline.py
```

---

## 📊 Power BI Dashboard

Power BI connects directly to the `clean_currency_rates` table.

### KPI Cards

| KPI                       | Description                              |
|---------------------------|------------------------------------------|
| **Total Currencies**      | Total number of currencies               |
| **Latest USD Rate**       | Most recent USD exchange rate            |
| **Latest EUR Rate**       | Most recent EUR exchange rate            |
| **Average Exchange Rate** | Average exchange rate                    |
| **Currencies Increased**  | Number of currencies with rising rates   |
| **Currencies Decreased**  | Number of currencies with falling rates  |
| **Last Refresh Date**     | CBU's latest update date                 |

### Visuals

- 📊 **Bar Chart** — Currency rate comparison
- 📋 **Table Visual** — `currency_code`, `nominal`, `rate`, `diff`, `change_direction`
- 🔽 **Slicer** — Currency filter
- 🏆 **Top 5** — Currencies with the highest rates
- ⬆️⬇️ **Top 5 Diff** — Currencies with the largest positive and negative changes

---

## ⏱ Automation

The pipeline runs automatically every day at **09:00 AM** via **Windows Task Scheduler**.

### Task Scheduler Setup

1. Open `Task Scheduler`
2. `Create Basic Task` → Name it `CBU_run_pipeline`
3. Trigger: **Daily** → `09:00 AM`
4. Action: **Start a program**
   ```
   Program: python
   Arguments: run_pipeline.py
   Start in: C:\path\to\currency_exchange_project\
   ```
5. Save and click **Run** to test

Every run result is written to `logs/etl_log.txt`.

---

## 👨‍💻 Author

**Project:** Project TZ — Currency Exchange ETL Pipeline
**Data Source:** [cbu.uz](https://cbu.uz/ru/arkhiv-kursov-valyut/json/)
**Technologies:** Python · pandas · SQLAlchemy · deep-translator · SQL · Power BI · Task Scheduler
