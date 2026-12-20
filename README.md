# E-Commerce Orders ETL Pipeline

![Python](https://shields.io)
![Pandas](https://shields.io)
![Status](https://shields.io)

A modular, production-ready Python ETL (Extract, Transform, Load) pipeline built to clean, standardize, validate, and process raw e-commerce order records.

## Project Architecture

```text
python-project/
├── data/
│   ├── orders_raw.csv          # Raw input dataset (294 rows, 10 columns)
│   └── orders_cleaned.csv      # Processed and validated output dataset
├── logs/
│   ├── .gitkeep
│   └── pipeline.log            # Execution logs, performance metrics, and error tracebacks
├── src/
│   ├── config.py               # Centralized configuration and dynamic paths
│   ├── exceptions.py           # Custom pipeline exceptions
│   ├── extract.py              # Data extraction and schema verification
│   ├── load.py                 # Safe data loading and post-write verification
│   ├── main.py                 # Pipeline orchestrator and error handler
│   ├── timing.py               # Custom decorator for execution time logging
│   ├── transform.py            # Modular data cleaning and transformation functions
│   └── validation.py           # Strict data quality checks
├── .gitignore
├── requirements.txt
└── README.md
```

## Key Features & Engineering Practices

- **Modular Design:** Separation of concerns across dedicated layers (`extract`, `transform`, `validation`, `load`) using method chaining (`.pipe()`).
- **Dynamic Path Management:** Uses `pathlib.Path(__file__).resolve()` to ensure environment-independent execution across any machine.
- **Performance Monitoring:** Custom `@log_time` decorator utilizing `functools.wraps` to log function execution times.
- **Explicit Error Handling:** Custom exception hierarchy (`PipelineError`, `DataValidationError`, `PipelineSecurityError`) paired with `logging.exception()` for full traceback logging and clean exits.
- **Data Protection:** Prevents accidental overwriting of raw source files and verifies output integrity via post-load read checks.

## Data Transformation & Quality Rules

| Column          | Cleaning & Validation Rules                                                                                               |
| :-------------- | :------------------------------------------------------------------------------------------------------------------------ |
| `order_id`      | Checked for uniqueness after deduplication.                                                                               |
| `customer_name` | Trimmed whitespace, collapsed internal multiple spaces, converted to Title Case.                                          |
| `email`         | Trimmed whitespace, lowercased, invalid emails missing `@` replaced with `NaN`.                                           |
| `city`          | Trimmed, Title Case, nulls preserved, validated to contain exactly 6 unique cities.                                       |
| `category`      | Standardized casing, fixed typo (`Kitchn` -> `Kitchen`), validated against 5 allowed categories.                          |
| `product`       | Standardized whitespace/casing, validated 1-to-1 mapping with `category`.                                                 |
| `quantity`      | Removed negative values, preserved `NaN` with count logging, cast to nullable integer (`Int64`).                          |
| `unit_price`    | Stripped currency (`EGP`) and commas, verified zero decimals, cast to `int64`.                                            |
| `order_date`    | Parsed mixed formats (`YYYY-MM-DD`, `Month DD, YYYY`, `DD/MM/YYYY`, `DD-MM-YYYY` with day-first logic) into `YYYY-MM-DD`. |
| `status`        | Trimmed, Title Case, validated to contain exactly 4 unique statuses.                                                      |

## How to Run

1. **Clone the repository:**

   ```bash
   git clone <your-repository-url>
   cd python-project
   ```

2. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Execute the pipeline:**
   ```bash
   python src/main.py
   ```
# orders-data-cleaning-pipeline
# orders-data-cleaning-pipeline
