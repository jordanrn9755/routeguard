import {chromium} from '@playwright/test';
const browser=await chromium.launch({headless:true}); const page=await browser.newPage({viewport:{width:1440,height:900}});
page.on('console',m=>console.log('console',m.type(),m.text())); page.on('pageerror',e=>console.log('pageerror',e.stack)); page.on('requestfailed',r=>console.log('failed',r.url(),r.failure()?.errorText));
await page.goto('http://127.0.0.1:8080/',{waitUntil:'networkidle'}); await page.getByRole('button',{name:'Try example trip'}).click(); await page.getByRole('button',{name:/Analyze routes/}).click(); await page.waitForTimeout(25000);
console.log('root',await page.locator('#root').innerText()); console.log('html',await page.locator('body').innerHTML().then(x=>x.slice(0,300))); await page.screenshot({path:'/tmp/routeguard-debug.png'}); await browser.close();
