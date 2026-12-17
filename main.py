import asyncio
import sys
import requests
from crawl import normalize_url, extract_page_data
from asynccrawler import AsyncCrawler
from json_report import write_json_report

def get_html(url):
    
    try:
        request = requests.get(url, headers={"User-Agent": "BootCrawler/1.0"})
        html = request.text
        content_type = request.headers.get("content-type", "")
        if "text/html" not in content_type:
            raise Exception()

        return html
    except requests.exceptions.HTTPError as err:
        print(f"HTTP error:", err)
    except requests.exceptions.RequestException as err:
        print("Request Failed:", err)
    except Exception as err:
        print("other error:", err)

def crawl_page(base_url, current_url=None, page_data=None):
    if not current_url.startswith(base_url):
        return

    normalized_url = normalize_url(current_url)
    if normalized_url in page_data:
        return

    html = get_html(current_url)

    sub_data = extract_page_data(html, normalized_url)
    page_data[normalized_url] = sub_data

    for url in sub_data['outgoing_links']:
        crawl_page(base_url, url, page_data)
    

async def main():
    if len(sys.argv) < 2:
        print("no website provided")
        sys.exit(1)
    elif len(sys.argv) > 4:
        print("too many arguments provided")
        sys.exit(1)
    else:
        url = sys.argv[1]
        max_pages = int(sys.argv[3])
        max_concurrency = int(sys.argv[2])
        print("starting crawl of:", url)
        
        page_data = await AsyncCrawler.crawl_site_async(url, max_pages, max_concurrency)

        for data in page_data.values():
            print(data)

        write_json_report(page_data)            
        print("number of websites: ", len(page_data))
        
if __name__ == "__main__":
    asyncio.run(main())
