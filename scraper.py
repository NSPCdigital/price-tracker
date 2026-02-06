from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import re
import time


class PriceScraper:
    """Scraper cen dla polskich sklepow internetowych"""

    def __init__(self):
        self.playwright = None
        self.browser = None

    def __enter__(self):
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=False)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def get_price(self, url):
        """Pobiera cene z URL"""
        context = None
        page = None

        try:
            context = self.browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            )
            page = context.new_page()

            print(f"Sprawdzam: {url[:50]}...")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)

            time.sleep(3)

            if "x-kom.pl" in url:
                return self._parse_xkom_js(page)
            elif "mediaexpert.pl" in url:
                return self._parse_mediaexpert_js(page)
            elif "morele.net" in url:
                return self._parse_morele_js(page)
            else:
                html = page.content()
                soup = BeautifulSoup(html, "html.parser")
                return self._parse_generic(soup)

        except Exception as e:
            print(f"Blad: {e}")
            return None, None
        finally:
            if page:
                page.close()
            if context:
                context.close()

    def _parse_xkom_js(self, page):
        """Parser dla x-kom.pl"""
        try:
            price_data = page.evaluate(
                """
                () => {
                    const priceSelectors = [
                        '[class*="Price"]',
                        '[class*="price"]',
                        'span[data-price]'
                    ];

                    for (let selector of priceSelectors) {
                        const elem = document.querySelector(selector);
                        if (elem && elem.textContent) {
                            const text = elem.textContent.trim();
                            if (/\\d/.test(text)) {
                                return text;
                            }
                        }
                    }

                    const spans = document.querySelectorAll('span');
                    for (let span of spans) {
                        const text = span.textContent.trim();
                        if (/^\\d+([,\\.]\\d{1,2})?$/.test(text)) {
                            const num = parseFloat(text.replace(',', '.'));
                            if (num > 50 && num < 50000) {
                                return text;
                            }
                        }
                    }

                    return null;
                }
            """
            )

            title = page.evaluate(
                """
                () => {
                    const h1 = document.querySelector('h1');
                    return h1 ? h1.textContent.trim() : 'Produkt x-kom';
                }
            """
            )

            if price_data:
                price = self._extract_price(price_data)
                if price:
                    print(f"x-kom: {price} zl")
                    return price, title

            print("Nie znaleziono ceny na x-kom")
            return None, None

        except Exception as e:
            print(f"Blad x-kom: {e}")
            return None, None

    def _parse_mediaexpert_js(self, page):
        """Parser dla MediaExpert"""
        try:
            try:
                page.wait_for_selector(".whole", timeout=10000)
                print("Znaleziono element z cena")
            except:
                print("Czekam na zaladowanie...")

            price_data = page.evaluate(
                """
                () => {
                    const wholePrice = document.querySelector('.whole');
                    if (wholePrice) {
                        return wholePrice.textContent.trim();
                    }

                    const selectors = [
                        'span.whole',
                        '[class="whole"]',
                        '.a-price_price',
                        '.price'
                    ];

                    for (let selector of selectors) {
                        const elem = document.querySelector(selector);
                        if (elem && elem.textContent) {
                            const text = elem.textContent.trim();
                            if (/\\d/.test(text)) {
                                return text;
                            }
                        }
                    }

                    return null;
                }
            """
            )

            decimal_data = page.evaluate(
                """
                () => {
                    const decimal = document.querySelector('.decimal');
                    return decimal ? decimal.textContent.trim() : '00';
                }
            """
            )

            title = page.evaluate(
                """
                () => {
                    const h1 = document.querySelector('h1');
                    return h1 ? h1.textContent.trim() : 'Produkt MediaExpert';
                }
            """
            )

            if price_data:
                full_price = f"{price_data}.{decimal_data}" if decimal_data else price_data
                price = self._extract_price(full_price)

                if price:
                    print(f"MediaExpert: {price} zl")
                    return price, title

            print("Nie znaleziono ceny na MediaExpert")
            return None, None

        except Exception as e:
            print(f"Blad MediaExpert: {e}")
            return None, None

    def _parse_morele_js(self, page):
        """Parser dla Morele.net"""
        try:
            price_data = page.evaluate(
                """
                () => {
                    const priceElem = document.querySelector('.product-price') ||
                                     document.querySelector('[class*="price"]');

                    if (priceElem) {
                        return priceElem.textContent.trim();
                    }
                    return null;
                }
            """
            )

            title = page.evaluate(
                """
                () => {
                    const h1 = document.querySelector('h1');
                    return h1 ? h1.textContent.trim() : 'Produkt Morele';
                }
            """
            )

            if price_data:
                price = self._extract_price(price_data)
                if price:
                    print(f"Morele: {price} zl")
                    return price, title

            return None, None

        except:
            return None, None

    def _parse_generic(self, soup):
        """Uniwersalny parser"""
        try:
            title = soup.find("h1") or soup.find("title")
            title_text = title.text.strip() if title else "Produkt"

            text = soup.get_text()

            patterns = [
                r"(\d+[,\s]?\d*)\s*zl",
                r"(\d+[,\s]?\d*)\s*PLN",
                r"(\d+\.\d{2})",
            ]

            prices = []
            for pattern in patterns:
                matches = re.findall(pattern, text)
                for m in matches:
                    p = self._extract_price(m)
                    if p and 1 < p < 100000:
                        prices.append(p)

            if prices:
                prices.sort()
                price = prices[len(prices) // 2]
                print(f"Generic: {price} zl")
                return price, title_text

            return None, None

        except:
            return None, None

    def _extract_price(self, text):
        """Wyciaga cene z tekstu"""
        try:
            if not text:
                return None

            text = str(text).strip()

            cleaned = re.sub(r"[^\d,.]", "", text)
            cleaned = cleaned.replace(" ", "").replace(",", ".")

            parts = cleaned.split(".")
            if len(parts) > 2:
                cleaned = "".join(parts[:-1]) + "." + parts[-1]

            result = float(cleaned)

            return round(result, 2) if result > 0 else None
        except:
            return None


def test_scraper():
    """Funkcja testowa"""
    print("\n" + "=" * 60)
    print("TEST SCRAPERA - Polskie sklepy")
    print("=" * 60 + "\n")

    print("Przyklady linkow:")
    print("1. x-kom: https://www.x-kom.pl/...")
    print("2. MediaExpert: https://www.mediaexpert.pl/...")
    print("3. Morele: https://www.morele.net/...")
    print()

    custom_url = input("Podaj link do produktu: ").strip()

    if custom_url:
        print("\n" + "-" * 60)
        print("Uruchamiam scraper...")
        print("-" * 60 + "\n")

        with PriceScraper() as scraper:
            price, name = scraper.get_price(custom_url)

            print("\n" + "=" * 60)
            if price:
                print("SUKCES!")
                print(f"Produkt: {name}")
                print(f"Cena: {price} zl")
            else:
                print("Nie udalo sie pobrac ceny")
            print("=" * 60 + "\n")
    else:
        print("\nAnulowano\n")


if __name__ == "__main__":
    test_scraper()