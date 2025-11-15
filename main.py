from extract_profile_data import get_lawyer_details_if_with_no_website, is_page_work
from list_lawers_page_links import extract_lawyer_links
import requests
import json
import csv
from concurrent.futures import ThreadPoolExecutor, as_completed
from threading import Lock
import time

CITY_LINKS = [
    "https://www.elabogado.com/madrid/",
    "https://www.elabogado.com/barcelona/",
    "https://www.elabogado.com/valencia/",
    "https://www.elabogado.com/sevilla/",
    "https://www.elabogado.com/zaragoza/",
    "https://www.elabogado.com/malaga/",
    "https://www.elabogado.com/murcia/",
    "https://www.elabogado.com/palma-de-mallorca/",
    "https://www.elabogado.com/las-palmas-de-gran-canaria/",
    "https://www.elabogado.com/bilbao/",
    "https://www.elabogado.com/alicante/",
    "https://www.elabogado.com/cordoba/",
    "https://www.elabogado.com/valladolid/",
    "https://www.elabogado.com/vitoria-gasteiz/",
    "https://www.elabogado.com/a-coruna/",
    "https://www.elabogado.com/granada/",
    "https://www.elabogado.com/oviedo/",
    "https://www.elabogado.com/santa-cruz-de-tenerife/",
    "https://www.elabogado.com/pamplona-iruna/",
    "https://www.elabogado.com/almeria/",
    "https://www.elabogado.com/donostia-san-sebastian/",
    "https://www.elabogado.com/burgos/",
    "https://www.elabogado.com/albacete/",
    "https://www.elabogado.com/santander/",
    "https://www.elabogado.com/castellon-de-la-plana/",
    "https://www.elabogado.com/logrono/",
    "https://www.elabogado.com/badajoz/",
    "https://www.elabogado.com/salamanca/",
    "https://www.elabogado.com/huelva/",
    "https://www.elabogado.com/lleida/",
    "https://www.elabogado.com/tarragona/",
    "https://www.elabogado.com/leon/",
    "https://www.elabogado.com/cadiz/",
    "https://www.elabogado.com/jaen/",
    "https://www.elabogado.com/ourense/",
    "https://www.elabogado.com/girona/",
    "https://www.elabogado.com/lugo/",
    "https://www.elabogado.com/caceres/",
    "https://www.elabogado.com/melilla/",
    "https://www.elabogado.com/guadalajara/",
    "https://www.elabogado.com/toledo/",
    "https://www.elabogado.com/ceuta/",
    "https://www.elabogado.com/pontevedra/",
    "https://www.elabogado.com/palencia/",
    "https://www.elabogado.com/ciudad-real/",
    "https://www.elabogado.com/zamora/",
    "https://www.elabogado.com/avila/",
    "https://www.elabogado.com/cuenca/",
    "https://www.elabogado.com/huesca/",
    "https://www.elabogado.com/soria/",
    "https://www.elabogado.com/teruel/"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
}

MAX_PAGES_PER_CITY = 200
THREAD_POOL_SIZE = 10
JSON_OUTPUT_FILE = "lawyer_profile_links.json"
CSV_OUTPUT_FILE = "lawyer_details.csv"

json_lock = Lock()
csv_lock = Lock()


def fetch_page_links(city_url: str, page_number: int) -> list:
    """Fetch lawyer profile links from a specific page."""
    try:
        page_url = f"{city_url}/pagina-{page_number}"
        response = requests.get(page_url, headers=HEADERS, timeout=30)
        
        if response.status_code == 200 and is_page_work(response.text):
            links = extract_lawyer_links(response.text)
            print(f"✓ Fetched {len(links)} links from {page_url}")
            return links
        else:
            return None
    except Exception as e:
        print(f"✗ Error fetching {page_url}: {str(e)}")
        return None


def collect_all_profile_links() -> dict:
    """Collect all lawyer profile links from all cities with threading."""
    all_links_data = {}
    
    print("\n=== PHASE 1: Collecting Profile Links ===\n")
    
    for city_url in CITY_LINKS:
        print(f"\n📍 Processing: {city_url}")
        all_links_data[city_url] = {"links": []}
        
        with ThreadPoolExecutor(max_workers=THREAD_POOL_SIZE) as executor:
            futures = {
                executor.submit(fetch_page_links, city_url, page): page 
                for page in range(1, MAX_PAGES_PER_CITY + 1)
            }
            
            for future in as_completed(futures):
                links = future.result()
                if links is None:
                    break
                if links:
                    all_links_data[city_url]["links"].extend(links)
        
        print(f"✓ Total links for {city_url}: {len(all_links_data[city_url]['links'])}")
    
    return all_links_data


def save_links_to_json(links_data: dict):
    """Save collected profile links to JSON file."""
    with json_lock:
        with open(JSON_OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(links_data, f, ensure_ascii=False, indent=2)
        print(f"\n✓ Profile links saved to {JSON_OUTPUT_FILE}")


def fetch_lawyer_details(profile_url: str) -> dict:
    """Fetch and extract lawyer details from profile page."""
    try:
        response = requests.get(profile_url, headers=HEADERS, timeout=30)
        
        if response.status_code == 200:
            details = get_lawyer_details_if_with_no_website(response.text)
            
            if details and details is not False:
                details['profile_url'] = profile_url
                print(f"✓ Extracted: {details.get('lawyer_name', 'Unknown')}")
                return details
            else:
                print(f"⊘ Skipped (has website): {profile_url}")
                return None
        else:
            print(f"✗ Failed to fetch: {profile_url}")
            return None
            
    except Exception as e:
        print(f"✗ Error processing {profile_url}: {str(e)}")
        return None


def initialize_csv_file():
    """Initialize CSV file with headers."""
    with open(CSV_OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'profile_url', 'lawyer_name', 'telephone_number',
            'address', 'postal_code', 'city', 'country'
        ])
        writer.writeheader()
    print(f"✓ CSV file initialized: {CSV_OUTPUT_FILE}")


def append_to_csv(lawyer_data: dict):
    """Append lawyer data to CSV file."""
    if not lawyer_data:
        return
    
    csv_row = {
        'profile_url': lawyer_data.get('profile_url', ''),
        'lawyer_name': lawyer_data.get('lawyer_name', ''),
        'telephone_number': lawyer_data.get('telephone_number', ''),
        'address': lawyer_data.get('location_details', {}).get('address', ''),
        'postal_code': lawyer_data.get('location_details', {}).get('postal_code', ''),
        'city': lawyer_data.get('location_details', {}).get('city', ''),
        'country': lawyer_data.get('location_details', {}).get('country', '')
    }
    
    with csv_lock:
        with open(CSV_OUTPUT_FILE, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=csv_row.keys())
            writer.writerow(csv_row)


def extract_all_lawyer_details(links_data: dict):
    """Extract details from all lawyer profiles with threading."""
    print("\n=== PHASE 2: Extracting Lawyer Details ===\n")
    
    all_profile_urls = []
    for city_data in links_data.values():
        all_profile_urls.extend(city_data['links'])
    
    print(f"Total profiles to process: {len(all_profile_urls)}\n")
    
    initialize_csv_file()
    processed_count = 0
    
    with ThreadPoolExecutor(max_workers=THREAD_POOL_SIZE) as executor:
        futures = {
            executor.submit(fetch_lawyer_details, url): url 
            for url in all_profile_urls
        }
        
        for future in as_completed(futures):
            details = future.result()
            if details:
                append_to_csv(details)
                processed_count += 1
    
    print(f"\n✓ Processed {processed_count} lawyers successfully")
    print(f"✓ Data saved to {CSV_OUTPUT_FILE}")


if __name__ == "__main__":
    start_time = time.time()
    
    print("🚀 Starting lawyer data extraction...")
    
    # Phase 1: Collect all profile links
    profile_links_data = collect_all_profile_links()
    save_links_to_json(profile_links_data)
    
    # Phase 2: Extract details from each profile
    extract_all_lawyer_details(profile_links_data)
    
    elapsed_time = time.time() - start_time
    print(f"\n✅ All done! Total time: {elapsed_time:.2f} seconds")

