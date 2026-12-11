"""Check local website layout at common desktop, tablet and phone sizes."""
import asyncio,shutil
from pathlib import Path
from playwright.async_api import async_playwright
async def main():
 root=Path(__file__).resolve().parents[1]
 async with async_playwright() as p:
  browser=await p.chromium.launch(executable_path=shutil.which('google-chrome') or shutil.which('chromium'),headless=True,args=['--no-sandbox'])
  page=await browser.new_page()
  for width,height in [(375,812),(390,844),(768,1024),(1366,768)]:
   await page.set_viewport_size({'width':width,'height':height});await page.goto((root/'index.html').as_uri())
   await page.locator('img').evaluate_all('(xs)=>xs.forEach(x=>x.loading="eager")')
   await page.wait_for_function('Array.from(document.images).filter(x=>x.src.startsWith("file:")).every(x=>x.complete)')
   assert await page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'Page overflow at {width}px'
   assert await page.locator('#downloads a.download').count()==3
   assert await page.locator('#downloads a.download').evaluate_all('(xs)=>xs.every(x=>x.href.endsWith("-v1.3.1-Setup.exe"))')
   broken=await page.locator('img').evaluate_all('(xs)=>xs.filter(x=>x.src.startsWith("file:") && !x.naturalWidth).map(x=>x.src)');assert not broken,broken
   print(f'PASS: {width}px; no page overflow; 3 EXE links; local images load')
  await browser.close()
asyncio.run(main())
