import {chromium} from '@playwright/test';
const browser=await chromium.launch({headless:true}); const page=await browser.newPage({viewport:{width:1440,height:900}}), errors=[];
page.on('pageerror',e=>errors.push(e.message)); await page.goto('http://127.0.0.1:8080/',{waitUntil:'networkidle'}); await page.getByRole('button',{name:'Try example trip'}).click(); await page.getByRole('button',{name:/Analyze routes/}).click(); await page.waitForTimeout(25000);
for(const [w,h] of [[1440,900],[1280,800],[390,844],[360,800]]){await page.setViewportSize({width:w,height:h});await page.waitForTimeout(500);await page.screenshot({path:`../docs/screenshots/routeguard-${w}x${h}.png`,fullPage:true})}
console.log('routes',await page.locator('.route-card').count(),'frames-label',await page.locator('.timeline').innerText(),'errors',JSON.stringify(errors));await browser.close();
