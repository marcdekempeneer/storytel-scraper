import asyncio
from playwright.async_api import async_playwright
import pandas as pd
import time

URL = "https://www.storytel.com/be/series/aangrijpende-waargebeurde-verhalen-38218"

def split_author(author: str):
    parts = author.split()
    if len(parts) == 1:
        return author, ""
    return " ".join(parts[:-1]), parts[-1]

async def scrape_storytel():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto(URL, wait_until="networkidle")

        # Scroll zodat alles geladen wordt
        await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        await asyncio.sleep(3)

        items = page.locator("li[role='listitem']")
        count = await items.count()

        books = []
        for i in range(count):
            try:
                title = await items.nth(i).locator("h3").inner_text()
                author = await items.nth(i).locator("p").inner_text()
                first, last = split_author(author.strip())
                books.append({
                    "titel": title.strip(),
                    "auteur_voornaam": first,
                    "auteur_familienaam": last
                })
            except Exception:
                continue

        await browser.close()
        return books

def save_to_files(books):
    df = pd.DataFrame(books)
    df.index += 1
    df.to_csv("storytel_reeks.csv", index_label="volgnummer", encoding="utf-8")
    df.to_excel("storytel_reeks.xlsx", index_label="volgnummer")
    print("CSV en Excel zijn aangemaakt.")

if __name__ == "__main__":
    books = asyncio.run(scrape_storytel())
    print(f"Totaal gevonden boeken: {len(books)}")
    save_to_files(books)
