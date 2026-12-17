import asyncio, aiohttp, requests
from urllib.parse import urlsplit
from crawl import extract_page_data, normalize_url

class AsyncCrawler:
    def __init__(self, base_url: str, max_pages: int, max_concurrency: int):
        self.base_url = base_url
        self.max_pages = max_pages
        self.max_concurrency = max_concurrency

        self.base_domain = urlsplit(self.base_url).netloc
        self.page_data = {}
        self.visited = set()
        self.lock = asyncio.Lock()
        self.semaphore = asyncio.Semaphore(self.max_concurrency)
        self.session = None
        self.all_tasks = set()
        self.should_stop = False

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.session.close()

    async def add_page_visit(self, normalized_url):
        async with self.lock:
            if self.should_stop:
                return False
            
            if normalized_url in self.visited:
                return False

            if self.max_pages <= len(self.visited):
                self.should_stop = True
                print("Reached maximum number of pages to crawl.")
                return False
            
            self.visited.add(normalized_url)
            return True

    async def get_html(self, url: str) -> str | None:
        if self.session is None:
            return None
        
        try:
            async with self.session.get(url, headers={"User-Agent": "BootCrawler/1.0"}) as response:
                if response.status > 399:
                    print("HTTP Error: ", response.status)
                    return None
                
                content_type = response.headers.get("content-type", "")
                if "text/html" not in content_type:
                    print("text failed")
                    return None
                
                html = await response.text()
                return html
            
        except Exception as err:
            print("other error:", err)

    async def crawl_page(self, current_url: str) -> None:
        if urlsplit(current_url).netloc != self.base_domain:
            return

        if self.should_stop:
            return

        normalized_url = normalize_url(current_url)
        if normalized_url in self.page_data:
            return

        visit = await self.add_page_visit(normalized_url)
        if not visit:
            return

        async with self.semaphore:
            html = await self.get_html(current_url)
            if html is None:
                return
            
            sub_data = extract_page_data(html, normalized_url)
            print(sub_data)
            for url in sub_data["outgoing_links"]:
                print(url)
            async with self.lock:
                self.page_data[normalized_url] = sub_data

            tasks = []
            for url in sub_data['outgoing_links']:
                task = asyncio.create_task(self.crawl_page(url))
                tasks.append(task)
                self.all_tasks.add(task)

            try:
                if tasks:
                    await asyncio.gather(*tasks)
            finally:
                for task in tasks:
                    self.all_tasks.discard(task)

    async def crawl(self):
        print("crawling...")
        await self.crawl_page(self.base_url)
        return self.page_data

    async def crawl_site_async(base_url: str, max_pages: int, max_concurrency: int):
        async with AsyncCrawler(base_url, max_pages, max_concurrency) as crawler:
            return await crawler.crawl()