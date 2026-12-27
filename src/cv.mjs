// Prints src/cv.html to CV.pdf:  npm i playwright && node src/cv.mjs
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(new URL('cv.html', import.meta.url).href);
await page.evaluate(() => document.fonts.ready);
await page.pdf({ path: new URL('../CV.pdf', import.meta.url).pathname, preferCSSPageSize: true, printBackground: true, tagged: true });
await browser.close();
