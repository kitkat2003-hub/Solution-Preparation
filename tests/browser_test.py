import os, threading, functools, http.server, pathlib, unittest
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
  threading.Thread(target=cls.server.serve_forever,daemon=True).start(); cls.url=f'http://127.0.0.1:{cls.server.server_port}/'; cls.p=sync_playwright().start(); cls.browser=cls.p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
 @classmethod
 def tearDownClass(cls):
  cls.browser.close();cls.p.stop();cls.server.shutdown();cls.server.server_close()
 def setUp(self):
  self.ctx=self.browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);self.page=self.ctx.new_page();self.errors=[];self.page.on('pageerror',lambda e:self.errors.append(str(e)));self.inline=os.environ.get('INLINE_TEST')=='1';self.page.set_content('<script>const mockStore=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mockStore.get(k)??null,setItem:(k,v)=>mockStore.set(k,String(v)),removeItem:k=>mockStore.delete(k)}});</script>'+ (ROOT/'index.html').read_text()) if self.inline else self.page.goto(self.url)
 def tearDown(self):
  self.ctx.close();self.assertEqual(self.errors,[])
 def fill(self,path,value):
  self.page.locator(f'[data-path="{path}"]').fill(str(value))
 def select(self,path,value):
  self.page.locator(f'[data-path="{path}"]').select_option(value)
 def out(self):
  return self.page.locator('#results').inner_text()
 def add(self):
  self.page.locator('#addMaterial').click();i=self.page.locator('#materials > .item').count()-1;self.fill(f'materials.{i}.available',500);return i
 def test_initial_and_mobile(self):
  self.assertIn('400',self.out());self.page.locator('#toggle').click();self.assertFalse(self.page.locator('#editor').is_visible());self.assertIn('400',self.out());self.page.locator('#toggle').click();self.page.locator('#addSample').click();self.assertIn('試料2',self.out());self.assertIn('不足',self.out());self.assertTrue(self.page.locator('#copy').is_disabled())
 def test_mass_and_dilution(self):
  self.add();self.fill('materials.0.stock',30);self.fill('samples.0.ratios.0',200);self.fill('samples.0.ratios.1',3);self.fill('materials.1.stock',4);self.fill('materials.1.target',4);self.assertIn('15',self.out());self.assertIn('133.3',self.out());self.assertIn('266.7',self.out());self.assertEqual(self.page.locator('#results table').nth(1).locator('tr').nth(2).locator('td').nth(1).inner_text(),'15');self.assertFalse(self.page.locator('#copy').is_disabled());
  if not self.inline:self.page.reload();self.assertIn('15',self.out())
 def test_addition(self):
  self.add();self.page.locator('#samples details').filter(has_text='添加率・使用量を個別に指定').first.locator('summary').first.click();self.select('samples.0.rules.1.kind','mass');self.page.locator('[data-ref="0:1:0"]').check();self.fill('samples.0.rules.1.rate',20);self.assertIn('80',self.out());self.select('samples.0.rules.1.basis','after');self.assertIn('100',self.out());self.fill('materials.0.name','Base');self.assertIn('Base',self.out());self.fill('samples.0.rules.1.rate',100);self.assertIn('100%未満',self.out());self.assertTrue(self.page.locator('#csv').is_disabled())
 def test_engine(self):
  self.assertTrue(self.page.evaluate('''()=>{const near=(a,b)=>Math.abs(a-b)<1e-8;let s=initial();s.materials=[{name:'A',stock:'30',target:'10',available:'1000',mw:'100'},{name:'B',stock:'4',target:'4',available:'1000',mw:'200'},{name:'C',stock:'4',target:'4',available:'1000',mw:'100'}];s.samples=[{name:'1',basis:'0',v:'400',ratios:['200','3','1'],targets:['','',''],pre:[1,2]},{name:'2',basis:'0',v:'400',ratios:['200','3','1'],targets:['20','',''],pre:[1,2]}];s.preExtra='20';s.preExtraMode='volume';let o=calculate(s);if(o.groups.length!==1||!near(o.groups[0].made,80)||!near(o.stocks[0].stock,400))return false;s.samples=[{name:'1',basis:'total',v:'500',ratios:['1','1','0'],targets:['','',''],pre:[]}];s.mode='volume';o=calculate(s);if(!near(o.samples[0].volumes[0],250))return false;s.mode='mol';o=calculate(s);if(!near(o.samples[0].volumes[0],500/6))return false;s.mode='mass';s.samples[0].basis='0';s.samples[0].v='400';s.samples[0].rules=[blankRule(),{kind:'mol',rate:'20',basis:'before',refs:[0]},{kind:'direct',rate:'5',refs:[]}];o=calculate(s);return near(o.samples[0].volumes[1],400)&&near(o.samples[0].volumes[2],5)}'''))
 def test_auto_ui(self):
  self.fill('materials.0.stock',30);self.fill('materials.0.available',500);self.page.locator('#allocation').select_option('auto');self.fill('materials.0.keep',100);self.page.locator('#addSample').click();self.page.locator('#addSample').click();self.page.locator('#samples > .item').nth(1).get_by_text('試料ごとに使用濃度を変更（任意）',exact=True).click();self.fill('samples.1.targets.0',20);self.page.locator('#samples > .item').nth(2).get_by_text('試料ごとに使用濃度を変更（任意）',exact=True).click();self.fill('samples.2.targets.0',30)
  self.assertIn('200',self.out());self.assertIn('66.7',self.out());self.assertIn('133.3',self.out());self.assertFalse(self.page.locator('#copy').is_disabled());self.page.get_by_text('計算式・計算根拠を見る',exact=True).click();self.assertIn('採用した k = 200',self.out());self.fill('samples.1.minimum',201);self.assertIn('最低必要量 201',self.out());self.assertTrue(self.page.locator('#copy').is_disabled());self.fill('samples.1.minimum',0);self.page.locator('#distribution').select_option('weighted');self.fill('samples.1.weight',2);self.assertFalse(self.page.locator('#copy').is_disabled());self.page.locator('#distribution').select_option('stock');self.assertIn('400',self.out());self.page.locator('#allocation').select_option('manual');self.assertEqual(self.page.locator('[data-path="samples.0.v"]').input_value(),'400')
 def test_auto_engine(self):
  self.assertTrue(self.page.evaluate('''()=>{const near=(a,b)=>Math.abs(a-b)<1e-7;let s=initial();s.allocation='auto';s.distribution='equal';s.materials=[{name:'A',stock:'30',target:'10',available:'500',keep:'100'}];s.samples=[10,20,30].map((c,i)=>({name:String(i),basis:'0',v:'400',ratios:['1'],targets:[String(c)],pre:[],minimum:'0',weight:'1'}));let o=calculate(s);if(o.errors.length||!o.samples.every(t=>near(t.total,200))||!near(o.stocks[0].stock,400))return false;s.distribution='weighted';s.samples[1].weight='2';o=calculate(s);if(!near(o.samples[1].total,300)||!near(o.samples[0].total,150))return false;s.distribution='stock';o=calculate(s);if(!near(o.samples[0].total,400)||!near(o.samples[1].total,200)||!near(o.samples[2].total,400/3))return false;s.distribution='equal';s.samples[0].minimum='201';o=calculate(s);if(!o.errors.length)return false;s.samples[0].minimum='0';s.materials=[{name:'A',stock:'30',target:'10',available:'1000',keep:'0'},{name:'B',stock:'4',target:'4',available:'100',keep:'0'},{name:'C',stock:'4',target:'4',available:'100',keep:'0'}];s.samples=[10,20].map((c,i)=>({name:String(i),basis:'0',v:'400',ratios:['200','3','1'],targets:[String(c),'',''],pre:[1,2]}));s.preExtra='20';s.preExtraMode='volume';s.reserve='10';o=calculate(s);if(o.errors.length||o.groups.length!==1||!near(o.stocks[1].stock,100)||!near(o.groups[0].made-o.groups[0].need,20)||o.allocation.limiting[0]!=='B')return false;s.samples[0].rules=[blankRule(),{kind:'direct',rate:'5'},blankRule()];try{calculate(s);return false}catch(e){return e.message.includes('直接指定')}}'''))
 def test_detail_precision(self):
  self.assertEqual(self.page.evaluate("[detailFmt(1.234567),detailFmt(0.333333),detailFmt(0.000012345),detailFmt(200)]"),['1.23','0.33','1.23e-5','200'])
  self.fill('materials.0.stock',30);self.page.get_by_text('計算式・計算根拠を見る',exact=True).click()
  details=self.page.locator('#results details').inner_text();self.assertIn('133.33',details);self.assertIn('266.67',details);self.assertNotRegex(details,r'\d+\.\d{3,}');self.assertIn('丸め前',details)
  self.assertIn('133.3',self.page.locator('#results table').first.inner_text());self.assertTrue(self.page.evaluate("Math.abs(output.prep[0].stock-400/3)<1e-10"))
 def test_batch_ui(self):
  self.fill('materials.0.stock',30);self.fill('materials.0.available',2000);self.add();self.fill('samples.0.ratios.0',200);self.fill('samples.0.ratios.1',3)
  self.page.locator('#batchPanel summary').click();self.page.locator('[data-axis="0"][data-key="values"]').fill('10,20,30');self.page.locator('#batchAddAxis').click();self.page.locator('[data-axis="1"][data-key="values"]').fill('200:3,80:3');self.assertIn('6 試料',self.page.locator('#batchPreview').inner_text());self.page.locator('#batchCombine').select_option('pair');self.assertTrue(self.page.locator('#batchApply').is_disabled());self.page.locator('#batchCombine').select_option('all');self.page.locator('#batchApply').click();self.assertEqual(self.page.locator('#samples > .item').count(),6);self.assertEqual(self.page.evaluate('state.samples[5].targets[0]'),'30');self.assertEqual(self.page.evaluate('state.samples[5].ratios[0]'),'80');self.assertFalse(self.page.locator('#copy').is_disabled())
 def test_batch_engine(self):
  self.assertTrue(self.page.evaluate("""()=>{let s=initial();s.materials.push({name:'B',stock:'4',target:'4',available:'500'});s.samples[0].ratios=['1','0'];s.samples[0].targets=['',''];s.samples[0].rules=[blankRule(),{kind:'mass',rate:'0.5',basis:'before',refs:[0]}];s.samples[0].pre=[];let a=[{kind:'addition',material:'1',values:'0,0.5,1'}];let r=makeBatch(s,0,a,'all','append');if(r.length!==3||r[0].sample.rules[1].rate!=='0'||r[2].sample.rules[1].rate!=='1'||s.samples[0].rules[1].rate!=='0.5')return false;r[0].sample.rules[1].refs.push(1);if(r[1].sample.rules[1].refs.length!==1)return false;try{makeBatch(s,0,[{kind:'concentration',material:'0',values:'99'}],'all','replace');return false}catch(e){}return true}"""))
 def test_batch_selected_ratio_ui(self):
  for _ in range(4):self.add()
  self.fill('samples.0.ratios.0',200);self.fill('samples.0.ratios.1',3);self.fill('materials.0.available',3000)
  self.page.locator('#batchPanel summary').click();self.page.locator('[data-axis="0"][data-key="kind"]').select_option('ratio')
  self.assertEqual(self.page.locator('[data-ratio-axis="0"]:checked').count(),2)
  values=self.page.locator('[data-axis="0"][data-key="values"]');values.fill('200:3,80:3,40:3');self.assertIn('3 試料',self.page.locator('#batchPreview').inner_text());self.assertFalse(self.page.locator('#batchApply').is_disabled())
  self.page.locator('[data-ratio-material="2"]').check();self.assertEqual(values.input_value(),'');values.fill('200:3');self.assertTrue(self.page.locator('#batchApply').is_disabled());self.page.locator('[data-ratio-material="2"]').uncheck();values.fill('200:3,80:3,40:3');self.page.locator('#batchApply').click();self.assertEqual(self.page.evaluate('state.samples.map(t=>t.ratios)'),[['200','3','0','0','0'],['80','3','0','0','0'],['40','3','0','0','0']]);self.assertFalse(self.page.locator('#copy').is_disabled())
 def test_batch_selected_ratio_engine(self):
  self.assertTrue(self.page.evaluate("""()=>{let s=initial();s.materials=[0,1,2,3,4].map(j=>({name:'M'+j,stock:'10',target:'10',available:'5000',mw:'100'}));let t=s.samples[0];t.ratios=['200','3','1','0','0'];t.targets=['','','','',''];t.rules=s.materials.map(()=>blankRule());t.rules[4]={kind:'mass',rate:'0.5',basis:'before',refs:[0]};for(const mode of ['mass','volume','mol']){s.mode=mode;let a={kind:'ratio',ratioMaterials:[0,1],values:'80:3,40:3'};let r=makeBatch(s,0,[a],'all','replace');if(r.length!==2||r[0].sample.ratios.join(':')!=='80:3:1:0:0'||r[1].sample.rules[4].rate!=='0.5'||t.ratios[0]!=='200')return false;let d=makeBatch(s,0,[{kind:'ratio',values:'80:3:1'}],'all','replace');if(d[0].sample.ratios.join(':')!=='80:3:1:0:0')return false;}return true}"""))
 def settings(self):
  self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="settings"]').click()
 def test_navigation(self):
  self.fill('samples.0.v',321);self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="home"]').click();self.assertTrue(self.page.locator('#homePage').is_visible());self.page.locator('#homePage [data-page="settings"]').click();self.page.locator('#digits').select_option('2');self.assertEqual(self.page.evaluate('state.digits'),'2');self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="mix"]').click();self.assertEqual(self.page.locator('[data-path="samples.0.v"]').input_value(),'321');self.assertIn('321',self.out());self.assertFalse(self.page.locator('#sidebar').is_visible())
 def test_desktop_navigation(self):
  self.page.set_viewport_size({'width':1200,'height':900});self.page.locator('#sidebar').wait_for();self.page.locator('#menuToggle').click();self.assertFalse(self.page.locator('#sidebar').is_visible());self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="home"]').click();self.assertTrue(self.page.locator('#homePage').is_visible());self.assertTrue(self.page.locator('#sidebar').is_visible())
 def library_page(self):
  self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="library"]').click()
 def test_library_crud_and_import(self):
  self.library_page();self.page.locator('#libNew').click();self.page.locator('#libName').fill('Test A');self.page.locator('#libStock').fill('20');self.page.locator('#libSolvent').fill('Solvent X');self.page.locator('#libMw').fill('200');self.page.locator('#libCategory').fill('Polymer');self.page.locator('#libFavorite').check();self.page.locator('#libForm button[type="submit"]').click();self.assertIn('Test A',self.page.locator('#libList').inner_text());self.assertEqual(self.page.evaluate("JSON.parse(localStorage.getItem(LIB_KEY))[0].stock"),'20');self.page.locator('#libSearch').fill('missing');self.assertIn('ありません',self.page.locator('#libList').inner_text());self.page.locator('#libSearch').fill('Solvent X');self.page.locator('[data-lib-edit]').click();self.page.locator('#libStock').fill('25');self.page.locator('#libForm button[type="submit"]').click();self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="mix"]').click();self.page.locator('[data-lib-pick="0"]').select_option(index=1);self.assertEqual(self.page.evaluate("[state.materials[0].name,state.materials[0].stock,state.materials[0].target,state.materials[0].mw,state.materials[0].available,state.materials[0].keep,state.materials[0].solvent]"),['Test A','25','25','200','','0','Solvent X']);self.assertTrue(self.page.locator('#copy').is_disabled());self.fill('materials.0.available',500);self.fill('materials.0.keep',50);self.assertIn('450',self.page.locator('[data-available-note="0"]').inner_text());self.assertFalse(self.page.locator('#copy').is_disabled());self.library_page();self.page.on('dialog',lambda d:d.accept());self.page.locator('[data-lib-delete]').click();self.assertEqual(self.page.evaluate('library.length'),0);self.assertEqual(self.page.evaluate('state.materials[0].name'),'Test A')
 def test_library_register_from_material(self):
  self.fill('materials.0.name','Direct A');self.fill('materials.0.solvent','Solvent Y');self.page.locator('[data-lib-register="0"]').click();self.assertEqual(self.page.locator('#libName').input_value(),'Direct A');self.assertEqual(self.page.locator('#libSolvent').input_value(),'Solvent Y');self.page.locator('#libForm button[type="submit"]').click();self.assertTrue(self.page.locator('#mixPage').is_visible());self.assertEqual(self.page.evaluate('state.materials[0].available'),'500');self.assertEqual(self.page.evaluate('library[0].name'),'Direct A');self.assertFalse(self.page.evaluate("'available' in library[0]"));self.assertEqual(self.page.locator('[data-lib-pick="0"] option').count(),2)
 def test_library_persistence(self):
  if self.inline:self.skipTest('Real browser storage reload requires HTTP')
  self.library_page();self.page.locator('#libNew').click();self.page.locator('#libName').fill('Persistent A');self.page.locator('#libForm button[type="submit"]').click();self.page.reload();self.library_page();self.assertIn('Persistent A',self.page.locator('#libList').inner_text())
 def test_offline(self):
  if self.inline:self.skipTest('URL navigation blocked; service worker test requires HTTP')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('!!navigator.serviceWorker.controller');self.ctx.set_offline(True);self.page.reload();self.assertIn('400',self.out());self.fill('samples.0.v',200);self.assertIn('200',self.out());self.settings();self.page.locator('#checkUpdate').click();self.assertIn('オフライン',self.page.locator('#updateStatus').inner_text())
 def test_update(self):
  if self.inline:self.skipTest('Service worker update requires HTTP')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('!!navigator.serviceWorker.controller');self.fill('samples.0.v',321)
  sw=ROOT/'sw.js';original=sw.read_text()
  try:
   sw.write_text(original.replace('solutionlab-0701','solutionlab-0701-test'))
   self.settings();self.page.locator('#checkUpdate').click();self.page.locator('#updateApp').wait_for(timeout=30000)
   self.page.locator('#updateApp').click();self.page.wait_for_function("document.querySelector('[data-path=\"samples.0.v\"]').value==='321' && !document.querySelector('#updateApp')",timeout=30000);self.assertIn('321',self.out())
  finally:sw.write_text(original)
 def test_security_no_research_requests(self):
  if self.inline:self.skipTest('Requires HTTP and real CSP')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('!!navigator.serviceWorker.controller')
  requests=[];self.ctx.on('request',lambda r:requests.append((r.method,r.url,r.post_data)))
  token='REAGLIO_PRIVATE_CANARY_8159';self.fill('materials.0.name',token);self.fill('samples.0.name',token);self.fill('samples.0.v',123);self.page.locator('[data-lib-register="0"]').click();self.page.locator('#libForm button[type="submit"]').click();self.assertIn(token,self.out());self.page.wait_for_timeout(500);self.assertEqual(requests,[])
 def test_security_csp(self):
  if self.inline:self.skipTest('Requires HTTP and real CSP')
  self.page.evaluate("""()=>{window.violations=[];document.addEventListener('securitypolicyviolation',e=>violations.push(e.effectiveDirective));const s=document.createElement('script');s.textContent='window.injected=true';document.body.append(s);}""")
  self.assertFalse(self.page.evaluate('Boolean(window.injected)'))
  for url in [self.url+'?canary=PRIVATE','https://example.invalid/PRIVATE']:
   self.assertTrue(self.page.evaluate('(url)=>fetch(url).then(()=>false,()=>true)',url))
  self.page.wait_for_function("violations.includes('connect-src') && violations.some(v=>v.startsWith('script-src'))")
  self.page.evaluate("()=>{const f=document.createElement('form');f.action='https://example.invalid/';document.body.append(f);f.submit()}")
  self.page.wait_for_function("violations.includes('form-action')")
if __name__=='__main__':unittest.main(verbosity=2)
