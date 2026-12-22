import { chromium } from '@playwright/test';
const browser=await chromium.launch({headless:true});
const viewports=[[1440,900],[1280,800],[768,1024],[390,844],[360,800]];
for (const [width,height] of viewports) {
 const page=await browser.newPage({viewport:{width,height}}); const errors=[];
 page.on('console',m=>{if(m.type()==='error') errors.push(m.text())}); page.on('pageerror',e=>errors.push(e.message));
 await page.goto('http://127.0.0.1:8080/',{waitUntil:'networkidle'});
 await page.screenshot({path:`/tmp/routeguard-${width}x${height}-initial.png`,fullPage:true});
 if(width===1440){await page.getByRole('button',{name:'Try example trip'}).click();await page.getByRole('button',{name:/Analyze routes/}).click();await page.waitForTimeout(45000);await page.screenshot({path:'/tmp/routeguard-1440x900-analysis.png',fullPage:true});console.log('analysis-errors',JSON.stringify(errors));}
 console.log(`${width}x${height}`,await page.title(), 'errors',JSON.stringify(errors)); await page.close();
}
await browser.close();
