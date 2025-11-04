import requests
from bs4 import BeautifulSoup
import sys
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from playwright.sync_api import sync_playwright
from urllib.parse import urljoin
import argparse
import os
import json

URL = "https://webdriveruniversity.com/Login-Portal/index.html"
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    )
}


def requests_session_with_retries(total_retries=3, backoff_factor=0.3, status_forcelist=(429, 500, 502, 503, 504)):
    session = requests.Session()
    retries = Retry(total=total_retries, backoff_factor=backoff_factor, status_forcelist=status_forcelist, allowed_methods=False)
    adapter = HTTPAdapter(max_retries=retries)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session


def fetch_html_requests(url, headers=None, timeout=10):
    headers = headers or HEADERS
    session = requests_session_with_retries()
    try:
        resp = session.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        return resp.text
    except requests.RequestException as exc:
        print(f"Requests error fetching {url}: {exc}")
        return None


def fetch_html_playwright(url, headless=True, timeout=30000):
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            page = browser.new_page()
            page.goto(url, timeout=timeout)
            content = page.content()
            browser.close()
            return content
    except Exception as exc:
        print(f"Playwright error fetching {url}: {exc}")
        return None


def choose_parser():
    try:
        import lxml  # noqa: F401
        return "lxml"
    except Exception:
        return "html.parser"


def parse_html(html, base_url=None):
    parser = choose_parser()
    soup = BeautifulSoup(html, parser)

    title = soup.title.string.strip() if soup.title and soup.title.string else None

    # Headings h1-h5
    headings = [h.get_text(strip=True) for h in soup.select("h1,h2,h3,h4,h5")]

    # Meta description
    meta_desc = None
    meta = soup.find('meta', attrs={'name': 'description'})
    if meta and meta.get('content'):
        meta_desc = meta['content'].strip()

    # Forms and inputs
    forms = []
    for form in soup.find_all('form'):
        form_action = (urljoin(base_url or URL, form.get('action'))) if form.get('action') else None
        form_method = form.get('method', 'get').lower()
        inputs = []
        for inp in form.find_all(['input', 'textarea', 'select']):
            inp_info = {
                'tag': inp.name,
                'name': inp.get('name'),
                'type': inp.get('type'),
                'placeholder': inp.get('placeholder'),
                'required': bool(inp.get('required'))
            }
            inputs.append(inp_info)
        buttons = []
        for b in form.find_all(['button', 'input']):
            if b.name == 'button' or (b.name == 'input' and b.get('type') in ('submit', 'button')):
                buttons.append({'text': b.get_text(strip=True), 'type': b.get('type'), 'name': b.get('name')})
        forms.append({'action': form_action, 'method': form_method, 'inputs': inputs, 'buttons': buttons})

    # Links (absolute)
    links = [urljoin(base_url or URL, a.get('href')) for a in soup.find_all('a', href=True)]

    # Body text snippet (first 300 chars of visible text)
    body = soup.body.get_text(separator=' ', strip=True) if soup.body else ''
    snippet = body[:300] + ('...' if len(body) > 300 else '')

    return {
        'title': title,
        'meta_description': meta_desc,
        'headings': headings,
        'forms': forms,
        'links': links,
        'snippet': snippet
    }


def save_summary(data, path='tmp/summary.json'):
    """Save the parsed summary dictionary to a JSON file.

    Creates the directory if it doesn't exist and writes pretty-printed JSON.
    """
    dirpath = os.path.dirname(path) or '.'
    os.makedirs(dirpath, exist_ok=True)
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"Saved summary to {path}")
    except Exception as exc:
        print(f"Error saving summary to {path}: {exc}")


def main() -> int:
    parser = argparse.ArgumentParser(description='Simple scraping helper with Playwright fallback')
    parser.add_argument('--force-playwright', action='store_true', help='Always use Playwright (skip requests)')
    parser.add_argument('--save-html', action='store_true', help='Save the fetched HTML to a local file for inspection')
    parser.add_argument('--save-summary', action='store_true', help='Save the parsed page summary as JSON')
    args = parser.parse_args()

    html = None
    if not args.force_playwright:
        html = fetch_html_requests(URL)
        if html is None:
            print("Falling back to Playwright to retrieve the page...")
            html = fetch_html_playwright(URL, headless=True)
    else:
        html = fetch_html_playwright(URL, headless=True)

    if not html:
        print("No HTML content to parse. Exiting.")
        return 1

    if args.save_html:
        os.makedirs('tmp', exist_ok=True)
        path = os.path.join('tmp', 'page.html')
        with open(path, 'w', encoding='utf-8') as f:
            f.write(html)
        print(f"Saved HTML to {path}")

    data = parse_html(html, base_url=URL)

    if args.save_summary:
        # Save a JSON-friendly summary (convert any non-serializable items)
        summary = {
            'title': data.get('title'),
            'meta_description': data.get('meta_description'),
            'headings': data.get('headings'),
            'forms': data.get('forms'),
            'links': data.get('links'),
            'snippet': data.get('snippet')
        }
        save_summary(summary, path=os.path.join('tmp', 'summary.json'))

    print('\n--- Page summary ---')
    print("Title:", data['title'] or '(none)')
    if data['meta_description']:
        print('Meta description:', data['meta_description'])
    if data['headings']:
        print('Headings:')
        for h in data['headings']:
            print(' -', h)
    else:
        print('No headings found.')

    if data['forms']:
        print(f"Found {len(data['forms'])} form(s):")
        for i, f in enumerate(data['forms'], start=1):
            print(f" Form #{i}: action={f['action']} method={f['method']}")
            if f['inputs']:
                print('  Inputs:')
                for inp in f['inputs']:
                    print(f"   - {inp['tag']} name={inp['name']} type={inp.get('type')} placeholder={inp.get('placeholder')} required={inp['required']}")
            if f['buttons']:
                print('  Buttons:')
                for b in f['buttons']:
                    print(f"   - text='{b['text']}' type={b['type']} name={b['name']}")
    else:
        print('No forms found.')

    if data['links']:
        print(f"Found {len(data['links'])} links. Sample: {data['links'][:10]}")

    print('\nText snippet:')
    print(data['snippet'])

    return 0


if __name__ == "__main__":
    sys.exit(main())