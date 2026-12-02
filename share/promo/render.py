"""promo.html → StairsOfPromotion_itchio.pdf (and page PNGs for checking): python share/promo/render.py"""
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE = Path(__file__).resolve().parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 720})
    pg.goto((HERE / 'promo.html').as_uri()); pg.wait_for_load_state('networkidle'); pg.evaluate('document.fonts.ready')
    pg.pdf(path=str(HERE / 'StairsOfPromotion_itchio.pdf'), width='1280px', height='720px', print_background=True, prefer_css_page_size=True)
    for i, el in enumerate(pg.locator('section.page').all(), 1):
        el.screenshot(path=str(HERE / f'page{i}.png'))
    b.close()
print('saved', HERE / 'StairsOfPromotion_itchio.pdf')
