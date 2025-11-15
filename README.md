# elabogado Webscraping

A two-phase scraper that collects individual lawyer profile links from [elabogado.com](https://www.elabogado.com) for key Spanish cities and then extracts contact/location details for lawyers who do **not** list an external website.

## Features
1. **City coverage** – Scrapes the built-in `CITY_LINKS` list (61 major cities) and stops early once empty/error pages appear.
2. **Threaded crawling** – Uses `ThreadPoolExecutor` both for link discovery and profile parsing to accelerate collection while keeping the code simple.
3. **Deduplicated persistence** – Saves all discovered profile URLs in `lawyer_profile_links.json` and exports detailed rows to `lawyer_details.csv`.

## Requirements
- Python 3.10+
- pip
- Google Chrome-compatible User-Agent (already defined in `HEADERS`)

Install Python dependencies:
```bash
pip install -r requirements.txt
```

## Project layout
```
.
├── main.py                     # Entry point orchestrating both phases
├── extract_profile_data.py     # HTML parsing utilities for individual profiles
├── list_lawers_page_links.py   # Extracts profile links from result pages
├── requirements.txt            # Runtime Python dependencies
└── readme.me                   # This file
```

## Usage
1. **Configure constants (optional)** – Adjust `CITY_LINKS`, `MAX_PAGES_PER_CITY`, `THREAD_POOL_SIZE`, or output filenames (`JSON_OUTPUT_FILE`, `CSV_OUTPUT_FILE`) inside `main.py`.
2. **Run the scraper**:
   ```bash
   python main.py
   ```
3. **Outputs**:
   - `lawyer_profile_links.json`: mapping of each city URL to the list of discovered profile links.
   - `lawyer_details.csv`: structured rows containing profile URL, name, phone, and location data for lawyers without external websites.

## Operational notes
- **Politeness**: keep `THREAD_POOL_SIZE` conservative and consider adding delays if the target site enforces rate limits.
- **Resumability**: delete or archive previous CSV/JSON outputs before re-running to avoid mixing datasets.
- **Error handling**: network/HTML parsing exceptions are logged to stdout; the scraper skips profiles that return errors or already have a website link.

## Troubleshooting
| Symptom | Likely cause | Fix |
| --- | --- | --- |
| `requests.exceptions.Timeout` | Target site slow or blocking | Retry with higher timeout or lower thread count |
| CSV missing columns | Manual edits removed header row | Re-run `main.py` so `initialize_csv_file()` recreates headers |
| No data extracted | `is_page_work` detects error container | Verify city URLs are correct and reachable |

## Next steps
- Add persistence to resume from partially processed cities.
- Introduce CLI arguments (argparse) for thread count and city selection.
- Schedule periodic runs via cron/Task Scheduler for automatic refreshes.
