# Multi-Brand Bulk Warranty Checker

A Python web app that checks the warranty status of many laptops at once. Instead of typing serial numbers one by one on each vendor's support site, you paste a list (or upload a CSV/Excel file) and the app checks them all and gives you a downloadable report.

Built for IT asset audits, where hundreds of laptops need their warranty status checked.

## Features

- **Multi-brand support** – Apple (MacBook) and Lenovo are supported. Dell and HP are listed in the menu and ready to be added.
- **Bulk input** – Paste serial numbers line by line, or upload a CSV / Excel file with a `Serial` column.
- **Browser automation** – Uses Playwright to open the vendor's warranty page, enter each serial number and read the result.
- **Model and status** – Returns the device model and its warranty status (`In Warranty`, `Expired`, `Incorrect Serial Number` or `Not Found`).
- **Input validation** – Serial numbers that are too short or contain invalid characters are flagged without opening the browser.
- **Error handling** – Timeouts and page errors are recorded for that serial number, and the rest of the batch keeps running.
- **Live progress** – A progress bar and status line show which serial number is being checked.
- **CSV report** – Results are shown in a table and can be downloaded as a CSV file with one click.

## Tech Stack

| Part | Technology |
|------|------------|
| Language | Python 3 |
| Web UI | Streamlit |
| Browser automation | Playwright (Chromium) |
| Data handling | Pandas, openpyxl (Excel files) |

## How It Works

1. Choose the laptop brand and how you want to give the serial numbers.
2. Click **Start Warranty Check**.
3. A Chromium window opens and the app visits the vendor's warranty page for each serial number.
4. For Apple, the page shows a CAPTCHA: type it in the browser window and the app picks up the result automatically (it waits up to 60 seconds per serial number).
5. When all serial numbers are done, the results table appears with a **Download Results as CSV** button.

## Setup

```bash
git clone https://github.com/BesaneHemant/warranty-checker.git
cd warranty-checker

python3 -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate

pip install -r requirements.txt
playwright install chromium
```

## Run

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

## Input File Format

For CSV or Excel upload, the file needs a column named `Serial`:

| Serial |
|--------|
| C02XXXXXXXXX |
| PF3XXXXX |

## Output

| Serial Number | Model Number | Warranty Status |
|---------------|--------------|-----------------|
| C02XXXXXXXXX | MacBook Pro (14-inch, 2023) | In Warranty |
| PF3XXXXX | Lenovo Laptop | Expired |
| ABC12 | N/A | Incorrect Serial Number |

## Roadmap

- Add Dell and HP warranty lookup
- Export results to Excel as well as CSV
- Run checks in parallel for faster results on large lists

## Note

Vendor websites change their page layout from time to time. If a brand stops returning results, the page selectors in `app.py` may need updating.
