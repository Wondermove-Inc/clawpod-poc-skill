'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { expectedFromArgs, finalOk, readSecretFile, classifyPopup, recoverPopup, POPUP_ALLOWLIST } = require('../bin/harness.js');

const easyAccess = (system, client, title='SAP Easy Access') => ({
  system_name: system, client, transaction: 'SESSION_MANAGER',
  program: 'SAPLSMTR_NAVIGATION', screen_number: '100', title,
});

test('preserves YPD/700/SAP Easy Access verification defaults', () => {
  const expected = expectedFromArgs({});
  assert.equal(expected.system_name, 'YPD');
  assert.equal(expected.client, '700');
  assert.equal(expected.title, 'SAP Easy Access');
  assert.equal(finalOk(easyAccess('YPD', '700'), expected), true);
});

test('accepts explicit YPP/100 expected state', () => {
  const expected = expectedFromArgs({'expected-system':'YPP','expected-client':'100','expected-title':'SAP Easy Access'});
  assert.equal(finalOk(easyAccess('YPP', '100'), expected), true);
  assert.equal(finalOk(easyAccess('YPD', '700'), expected), false);
});

test('login expected client follows selected client unless explicitly overridden', () => {
  assert.equal(expectedFromArgs({}, '100').client, '100');
  assert.equal(expectedFromArgs({'expected-client':'200'}, '100').client, '200');
});

test('title matching retains prefix behavior', () => {
  const expected = expectedFromArgs({'expected-system':'YPP','expected-client':'100'});
  assert.equal(finalOk(easyAccess('YPP', '100', 'SAP Easy Access - User Menu'), expected), true);
});

test('secret file remains structured JSON-only and rejects missing fields', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'sap-yp-login-test-'));
  const file = path.join(dir, 'invalid.json');
  try {
    fs.writeFileSync(file, JSON.stringify({}), {mode:0o600});
    assert.throws(() => readSecretFile(file), /secret JSON missing sapUser/);
  } finally { fs.rmSync(dir, {recursive:true, force:true}); }
});

test('manifest exposes expected state controls but no plaintext password argument', () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'harness.json'), 'utf8'));
  for (const command of ['verify-login', 'login']) {
    const props = manifest.commands[command].inputSchema.properties;
    assert.ok(props['expected-system']);
    assert.ok(props['expected-client']);
    assert.ok(props['expected-title']);
    assert.equal(Object.hasOwn(props, 'password'), false);
    assert.equal(Object.hasOwn(props, 'sapPass'), false);
  }
  assert.deepEqual(manifest.commands.login.inputSchema.required, ['secret-file']);
  assert.equal(manifest.commands.login.argMap.find(x => x.arg === 'secret-file').redact, true);
});

const fixtureRule={id:'fixture-info-001',title:'Information',texts:['Fixture-only harmless notice'],buttonId:'wnd[1]/usr/btnOK',buttonText:'OK'};
const observation=(overrides={})=>({session:{system_name:'YPP',client:'100',transaction:'SESSION_MANAGER',program:'SAPLSMTR_NAVIGATION',screen_number:'100'},window:{id:'wnd[1]',title:'Information'},elements:[{id:'wnd[1]/usr/txtMSG',type:'GuiTextField',text:'Fixture-only harmless notice',tooltip:'',enabled:true,visible:true},{id:'wnd[1]/usr/btnOK',type:'GuiButton',text:'OK',tooltip:'',enabled:true,visible:true}],...overrides});

test('production popup allowlist is immutable, empty, and not runtime-configurable',()=>{ assert.equal(Object.isFrozen(POPUP_ALLOWLIST),true); assert.deepEqual(POPUP_ALLOWLIST,[]); const manifest=JSON.parse(fs.readFileSync(path.join(__dirname,'..','harness.json'),'utf8')); assert.equal(Object.hasOwn(manifest.commands['recover-warning-popup'].inputSchema.properties,'allowlist'),false); });
test('exact safe fixture popup can be dismissed once',async()=>{ let calls=0; const before=observation(); const after=observation({window:{id:'wnd[0]',title:'SAP Easy Access'},elements:[]}); const result=await recoverPopup({inspect:async()=>calls++?after:before,press:async id=>{assert.equal(id,fixtureRule.buttonId);return {isError:false};}},{system_name:'YPP',client:'100',title:'SAP Easy Access'},[fixtureRule]); assert.equal(result.ok,true); assert.equal(result.attempts,1); });
test('unknown popup is blocked without action',async()=>{ let presses=0; const result=await recoverPopup({inspect:async()=>observation(),press:async()=>{presses++;}},{system_name:'YPP',client:'100',title:'SAP Easy Access'},[]); assert.equal(result.code,'UNKNOWN_POPUP'); assert.equal(presses,0); });
for(const text of ['Enter OTP now','Save and overwrite transport?','Production commit confirmation']) test(`security or mutation popup blocked: ${text}`,()=>{ const o=observation(); o.elements[0].text=text; assert.equal(classifyPopup(o,[{...fixtureRule,texts:[text]}]).code,'BLOCKED_SECURITY_OR_MUTATION_POPUP'); });
test('dismissal remains bounded to one press when popup persists',async()=>{ let presses=0; const result=await recoverPopup({inspect:async()=>observation(),press:async()=>{presses++;return {isError:false};}},{system_name:'YPP',client:'100',title:'SAP Easy Access'},[fixtureRule]); assert.equal(presses,1); assert.equal(result.code,'POST_DISMISS_STATE_MISMATCH'); });
test('post-dismiss system/client mismatch fails closed',async()=>{ let n=0; const after=observation({session:{system_name:'YPD',client:'700',transaction:'SESSION_MANAGER',program:'SAPLSMTR_NAVIGATION',screen_number:'100'},window:{id:'wnd[0]',title:'SAP Easy Access'},elements:[]}); const result=await recoverPopup({inspect:async()=>n++?after:observation(),press:async()=>({isError:false})},{system_name:'YPP',client:'100',title:'SAP Easy Access'},[fixtureRule]); assert.equal(result.code,'POST_DISMISS_STATE_MISMATCH'); });
