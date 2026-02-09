import asyncio
import os
from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from urllib.parse import urlparse

async def download_images(page, all_images, output_dir="downloaded_images"):
    """Download all images using Playwright to maintain browser context."""
    os.makedirs(output_dir, exist_ok=True)
    
    download_count = 0
    for i, img in enumerate(all_images):
        src = img.get("src")
        alt = img.get("alt", f"image_{i}")
        
        if not src:
            continue
        
        try:
            # Fix relative URLs
            if src.startswith("//"):
                src = "https:" + src
            elif src.startswith("/"):
                src = "https://wiki.leagueoflegends.com" + src
            
            # Extract filename from URL
            parsed_url = urlparse(src)
            filename = os.path.basename(parsed_url.path)
            
            # Fallback filename if no extension
            if not filename or "." not in filename:
                ext = ".png" if ".png" in src.lower() else ".jpg" if ".jpg" in src.lower() else ".webp"
                filename = f"{alt.replace(' ', '_')}_{i}{ext}"
            
            filepath = os.path.join(output_dir, filename)
            
            # Download using Playwright's browser context
            print(f"Downloading ({i+1}/{len(all_images)}): {filename}...")
            response = await page.goto(src)
            if response and response.ok:
                with open(filepath, 'wb') as f:
                    f.write(await response.body())
                download_count += 1
            
        except Exception as e:
            print(f"  ⚠ Failed: {e}")
    
    print(f"\n✓ Downloaded {download_count} images to '{output_dir}' folder!")
    return download_count
    
    print(f"\n✓ Downloaded {download_count} images to '{output_dir}' folder!")
    return download_count

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        url = "https://wiki.leagueoflegends.com/en-us/Category:Champion_squares"
        print(f"Loading {url}...")
        
        try:
            await page.goto(url, wait_until="domcontentloaded", timeout=60000)
            print("Page loaded successfully")
            
            # Wait and scroll to load lazy-loaded images
            await page.wait_for_timeout(3000)
            await page.evaluate("window.scrollBy(0, document.body.scrollHeight)")
            await page.wait_for_timeout(3000)
            
            content = await page.content()
            soup = BeautifulSoup(content, "html.parser")
            
            # Look for all images
            all_images = soup.find_all("img", recursive=True)
            print(f"Found {len(all_images)} total images")
            
            # Download all images using Playwright
            await download_images(page, all_images)
        
        except Exception as e:
            print(f"Error: {e}")
        
        finally:
            await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        print(f"Runtime Error: {e}")

