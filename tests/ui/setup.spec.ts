import { test, expect } from '@playwright/test';
test.beforeEach(async ({ page }) => {
  await page.addInitScript(() => {
    const preferences = {character:'一二',scale:100,opacity:100,alwaysOnTop:true,keyProjection:true,devicesFacePet:false,aiCompanion:false};
    Object.assign(window,{setupCount:0,setupFailure:false,received:false,__TAURI__:{core:{invoke:async(command:string)=>{
      if(command==='get_pet_settings')return {preferences,inputEnabled:true,autostart:false};
      if(command==='get_ai_setup_status')return {configured:false,hooksPath:'/example/.codex/hooks.json'};
      if(command==='get_ai_status')return {listening:preferences.aiCompanion,error:null,lastEventAt:(window as any).received?123:0};
      if(command==='configure_ai_hooks'){
        (window as any).setupCount++;
        await new Promise(resolve=>setTimeout(resolve,250));
        if((window as any).setupFailure)throw '未找到 Python 3.9 或更新版本';
        preferences.aiCompanion=true;
        return {changed:(window as any).setupCount===1,backupPath:'/example/backup',hooksPath:'/example/.codex/hooks.json'};
      }
    }}}});
  });
  await page.goto('/settings.html');
});
test('one click configures and enables; trust and real-event status stay distinct',async({page})=>{
  await page.getByRole('button',{name:'一键配置联动'}).click();
  await expect(page.getByRole('button',{name:'一键配置联动'})).toBeDisabled();
  await expect(page.locator('#ai-setup-status')).toContainText('配置完成');
  await expect(page.getByRole('checkbox',{name:'联动 Codex'})).toBeChecked();
  await expect(page.locator('#ai-connection-status')).toContainText('等待 Codex 首个事件');
  await page.evaluate(()=>{(window as any).received=true;});
  await expect(page.locator('#ai-connection-status')).toContainText('已收到 Codex 事件');
  await page.getByRole('button',{name:'检查并修复配置'}).click();
  await expect(page.locator('#ai-setup-status')).toContainText('配置已是最新');
});
test('missing runtime leaves controls usable and does not claim success',async({page})=>{
  await page.evaluate(()=>{(window as any).setupFailure=true;});
  await page.getByRole('button',{name:'一键配置联动'}).click();
  await expect(page.locator('#ai-setup-status')).toContainText('未找到 Python');
  await expect(page.getByRole('button',{name:'一键配置联动'})).toBeEnabled();
  await expect(page.getByRole('checkbox',{name:'联动 Codex'})).not.toBeChecked();
});
