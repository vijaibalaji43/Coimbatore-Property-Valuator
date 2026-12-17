import os
import time
import pandas as pd
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options


class CoimbatoreCDPScraper:
    """Scrapes 99acres across 50+ Coimbatore micro-markets for Residential/Commercial Buy & Rent modes."""

    def __init__(self):
        options = Options()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        self.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()), options=options
        )

        self.driver.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {
                "source": """
                    Object.defineProperty(navigator, 'webdriver', {
                        get: () => undefined
                    })
                """
            },
        )

    def scrape(self, feed_meta: dict, max_scrolls: int = 15) -> list:
        url = feed_meta["url"]
        category = feed_meta["category"]
        tx_type = feed_meta["type"]

        print(f"\n[{category} - {tx_type}] Fetching: {url}")
        try:
            self.driver.get(url)
            time.sleep(4)

            for i in range(1, max_scrolls + 1):
                self.driver.execute_script("window.scrollBy(0, 900);")
                time.sleep(1.2)

            soup = BeautifulSoup(self.driver.page_source, "html.parser")
            cards = soup.find_all(
                ["section", "div"],
                class_=lambda c: c and any(k in c for k in ["srpTuple", "tupleNew", "srtTuple", "tupleBox"]),
            )

            records = []
            for card in cards:
                title_elem = card.find(
                    ["h2", "h3", "a"],
                    class_=lambda c: c and any(k in c.lower() for k in ["heading", "title", "tupletitle"]),
                )
                price_elem = card.find(
                    ["span", "div"],
                    class_=lambda c: c and any(k in c.lower() for k in ["price", "cost", "val"]),
                )
                loc_elem = card.find(
                    ["span", "div", "p"],
                    class_=lambda c: c and any(k in c.lower() for k in ["locality", "address", "location", "subheading"]),
                )
                area_elem = card.find(
                    ["span", "div"],
                    class_=lambda c: c and any(k in c.lower() for k in ["area", "sqft", "size"]),
                )

                title = title_elem.get_text(strip=True) if title_elem else None
                price = price_elem.get_text(strip=True) if price_elem else None
                area = area_elem.get_text(strip=True) if area_elem else None
                locality = loc_elem.get_text(strip=True) if loc_elem else "Coimbatore"

                if price or title:
                    records.append(
                        {
                            "title": title,
                            "raw_price": price,
                            "locality": locality,
                            "raw_area": area,
                            "category": category,
                            "transaction_type": tx_type,
                            "source_portal": "99acres",
                        }
                    )

            print(f"   -> Extracted {len(records)} listings")
            return records
        except Exception as e:
            print(f"   -> Failed {url}: {e}")
            return []

    def close(self):
        self.driver.quit()


def generate_coimbatore_feed_matrix():
    """Generates 200+ targeted feeds spanning 50+ localities and all real estate modes."""

    localities = [
        # General city-wide anchor
        "coimbatore",
        # Central & Luxury Core
        "rs-puram", "race-course", "saibaba-colony", "ramanathapuram", "ganapathy",
        "town-hall", "gandhi-park", "vysial-street", "ukkadam",
        # IT & Avinashi Corridor
        "saravanampatti", "peelamedu", "kalapatti", "vilankurichi", "chinnavedampatti",
        "keeranatham", "chinniyampalayam", "goldwins", "mylampatti", "nehru-nagar-west",
        "neelambur", "sihs-colony",
        # East & Trichy Road Corridor
        "sowripalayam", "uppilipalayam", "singanallur", "ondipudur", "varadharajapuram",
        "udayampalayam", "sulur", "muthalipalayam", "muthugoundampudur", "thennampalayam",
        "arasur", "kaniyur", "karumathampatti", "somanur",
        # West & Foothills Corridor
        "vadavalli", "kovaipudur", "pn-pudur", "vedapatti", "thondamuthur", "selvapuram",
        "perur", "kuniyamuthur", "madukkarai",
        # North & Highway Corridors
        "thudiyalur", "koundampalayam", "edayarpalayam", "kanuvai", "press-colony",
        "periyanaickenpalayam", "karamadai", "kovilpalayam", "vellanaipatti"
    ]

    feeds = []
    for loc in localities:
        if loc == "coimbatore":
            feeds.extend([
                {"url": "https://www.99acres.com/property-in-coimbatore-ffid", "category": "Residential", "type": "Sale"},
                {"url": "https://www.99acres.com/property-for-rent-in-coimbatore-ffid", "category": "Residential", "type": "Rent"},
                {"url": "https://www.99acres.com/commercial-property-in-coimbatore-ffid", "category": "Commercial", "type": "Sale"},
                {"url": "https://www.99acres.com/commercial-property-for-rent-in-coimbatore-ffid", "category": "Commercial", "type": "Rent"},
            ])
        else:
            feeds.extend([
                {"url": f"https://www.99acres.com/property-in-{loc}-coimbatore-ffid", "category": "Residential", "type": "Sale"},
                {"url": f"https://www.99acres.com/property-for-rent-in-{loc}-coimbatore-ffid", "category": "Residential", "type": "Rent"},
                {"url": f"https://www.99acres.com/commercial-property-in-{loc}-coimbatore-ffid", "category": "Commercial", "type": "Sale"},
                {"url": f"https://www.99acres.com/commercial-property-for-rent-in-{loc}-coimbatore-ffid", "category": "Commercial", "type": "Rent"},
            ])
    return feeds


if __name__ == "__main__":
    feeds = generate_coimbatore_feed_matrix()
    print(f"Generated complete matrix: {len(feeds)} target feeds across Coimbatore.")

    scraper = CoimbatoreCDPScraper()
    new_data = []

    for idx, feed in enumerate(feeds, 1):
        print(f"Progress: [{idx}/{len(feeds)}]", end=" ")
        data = scraper.scrape(feed, max_scrolls=15)
        new_data.extend(data)
        time.sleep(2)

    scraper.close()

    out_path = "data/raw/coimbatore_raw.csv"

    if os.path.exists(out_path):
        existing_df = pd.read_csv(out_path)
        new_df = pd.DataFrame(new_data)
        combined_df = pd.concat([existing_df, new_df], ignore_index=True)
    else:
        combined_df = pd.DataFrame(new_data)

    if not combined_df.empty:
        cleaned_df = combined_df.drop_duplicates(
            subset=["title", "raw_price", "raw_area", "category", "transaction_type"]
        )
        cleaned_df.to_csv(out_path, index=False)
        print(f"\nDataset build complete! Total unique entries: {len(cleaned_df)} -> {out_path}")