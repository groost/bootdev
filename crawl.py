from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Tag

def normalize_url(website):
    split_web = urlsplit(website)
    return split_web.netloc + split_web.path

def get_heading_from_html(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    headers = soup.find('h1')
    return headers.get_text(strip=True) if isinstance(headers, Tag) else ""

def get_first_paragraph_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    main = soup.find('main')
    if main:
        p = main.find('p')
        if isinstance(p, Tag):
            return p.get_text(strip=True)
        else:
            p = soup.find('p')
            return p.get_text(strip=True) if isinstance(p, Tag) else ""
    else:
        p = soup.find('p')
        return p.get_text(strip=True) if isinstance(p, Tag) else ""

def get_urls_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    links = soup.find_all('a')
    urls = []

    for link in links:
        urls.append(urljoin(base_url, link.get('href')))

    return urls

def get_images_from_html(html, base_url):
    soup = BeautifulSoup(html, "html.parser")
    imgs = soup.find_all('img')
    urls = []

    for img in imgs:
        urls.append(urljoin(base_url, img.get("src")))

    return urls

def extract_page_data(html: str, page_url: str): 
    return {
        "url": page_url,
        "heading": get_heading_from_html(html),
        "first_paragraph": get_first_paragraph_from_html(html),
        "outgoing_links": get_urls_from_html(html, page_url),
        "image_urls": get_images_from_html(html, page_url)
    }