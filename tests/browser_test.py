import os, threading, functools, http.server, pathlib, unittest, re, subprocess, sys
from playwright.sync_api import sync_playwright, expect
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
 def test_release_and_guide_0901(self):
  self.assertTrue(self.page.locator('#releaseNotice').is_visible());self.page.locator('#releaseDetails').click();self.assertTrue(self.page.locator('#releasesPage').is_visible());self.assertEqual(self.page.locator('#releasesPage .releaseEntry').count(),6);self.assertIn('Ver. 1.0.1.1',self.page.locator('#releasesPage').inner_text());self.assertNotIn('Ver. 0.',self.page.locator('#releasesPage').inner_text());self.assertEqual(self.page.evaluate("localStorage.getItem('reaglio.releaseSeen.v1')"),'1.0.1.1');self.page.evaluate('initReleaseNotice()');self.assertFalse(self.page.locator('#releaseNotice').is_visible());self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page=learn]').click();self.page.locator('#learnGuide .learnTopic').last.locator('summary').click();self.assertIn('研究支援アプリケーションです',self.page.locator('#learnPage').inner_text());self.page.locator('#learnTheoryTab').click();self.page.locator('#learnTheory .learnTopic').nth(1).locator('summary').click();self.assertIn('溶質の質量は変わらない',self.page.locator('#learnPage').inner_text());self.assertEqual(self.page.locator('#sidebar .navlabel').first.evaluate('e=>getComputedStyle(e).fontSize'),'13px');self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page=mix]').click();self.page.locator('#reportQuickOpen').click();self.page.locator('#pdfHelp summary').click();self.assertIn('iPhone',self.page.locator('#pdfHelp').inner_text())
 def test_visual_refinement_1011(self):
  self.page.locator('#releaseDismiss').click()
  self.assertIn('溶液調整アプリ',self.page.title())
  self.fill('materials.0.available',500)
  self.page.locator('[data-fold="materials:0"]').click()
  self.assertIn('手持ち 500 μL',self.page.locator('#materials .itemHead small').first.inner_text())
  self.page.locator('#toggle').click();self.page.locator('#viewCards').click()
  self.assertTrue(self.page.locator('.stockBar').first.is_visible())
  self.page.locator('#collapseDone').check();self.page.locator('[data-done="0"]').check()
  self.assertFalse(self.page.locator('.sampleResult dl').first.is_visible())
  self.page.locator('[data-done="0"]').uncheck();self.assertTrue(self.page.locator('.sampleResult dl').first.is_visible())
  self.assertTrue(self.page.locator('.resultStep').first.is_visible())
  for theme in ['light','dark']:
   self.page.evaluate("t=>{appearance=t;applyTheme()}",theme)
   self.assertGreaterEqual(int(self.page.locator('.sampleResult dt').first.evaluate('e=>getComputedStyle(e).fontWeight')),600)
 def test_alignment_and_action_wrap_1002(self):
  self.page.locator('#releaseDismiss').click()
  for width in [320,375,390,430,1024]:
   self.page.set_viewport_size({'width':width,'height':844})
   self.assertEqual(self.page.locator('input[type=number]').first.evaluate('e=>getComputedStyle(e).textAlign'),'center')
   for cell in self.page.locator('#results .scroll tr > :nth-child(2)').all():
    self.assertEqual(cell.evaluate('e=>getComputedStyle(e).textAlign'),'center')
   for id in ['copy','csv','tplQuickSave','historyQuickSave','reportQuickOpen']:
    b=self.page.locator('#'+id)
    self.assertEqual(b.evaluate('e=>getComputedStyle(e).whiteSpace'),'nowrap')
    self.assertTrue(b.evaluate('e=>e.scrollWidth<=e.clientWidth+1'),id+' at '+str(width))
   self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
 def test_column_dividers_and_card_alignment_1003(self):
  self.page.locator('#releaseDismiss').click();self.fill('materials.0.available',2000);self.add();self.fill('materials.1.available',2000);self.fill('materials.1.name','Synthetic long material name 1234567890');self.fill('samples.0.ratios.1',1);self.page.locator('#addSample').click();self.page.locator('#toggle').click();self.page.locator('#viewCards').click()
  for theme in ['light','dark']:
   self.page.evaluate("t=>{appearance=t;applyTheme()}",theme)
   for width in [320,375,390,430,1024]:
    self.page.set_viewport_size({'width':width,'height':844})
    card=self.page.locator('.sampleResult').first
    self.assertTrue(card.is_visible())
    self.assertTrue(card.evaluate("e=>{const rows=[...e.querySelectorAll('dl>div')],xs=rows.map(r=>r.querySelector('dd').getBoundingClientRect().left);return rows.length>1&&Math.max(...xs)-Math.min(...xs)<1&&rows.every(r=>getComputedStyle(r.querySelector('dd')).textAlign==='center')&&e.getBoundingClientRect().right<=innerWidth}"))
    self.assertTrue(card.locator('dl>div:not(.meta) dd').first.evaluate("e=>getComputedStyle(e).whiteSpace==='nowrap'"))
    self.page.locator('#viewTable').click()
    h=self.page.locator('.mixTable th').nth(1);v=self.page.locator('.mixTable td').nth(1)
    self.assertEqual(h.evaluate('e=>getComputedStyle(e).borderLeftWidth'),'1px');self.assertEqual(v.evaluate('e=>getComputedStyle(e).borderLeftWidth'),'1px')
    self.assertNotEqual(h.evaluate('e=>getComputedStyle(e).borderLeftColor'),v.evaluate('e=>getComputedStyle(e).borderLeftColor'))
    self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),width+1)
    self.page.locator('#viewCards').click()
  self.page.locator('[data-done="0"]').check();self.assertIn('1 / 2',self.page.locator('#mixProgress').inner_text())
 def test_report_layout_and_reserve_0903(self):
  self.assertIn('今回の調製に使用せず残しておく母液量',self.page.locator('.reserveHelp').first.inner_text())
  self.page.locator('#reportQuickOpen').click()
  self.assertGreater(self.page.locator('#reportPreview .reportSection').count(),0)
  for cell in self.page.locator('#reportPreview .reportTable tbody tr:last-child td').all():
   self.assertNotEqual(cell.evaluate('e=>getComputedStyle(e).borderBottomWidth'),'0px')
  for cell in self.page.locator('#reportPreview .reportNumber').all():
   self.assertEqual(cell.evaluate('e=>getComputedStyle(e).whiteSpace'),'nowrap')
 def test_data_cards_portrait_0902(self):
  self.library_page();self.page.locator('#libNew').click();self.page.locator('#libName').fill('Synthetic material A');self.page.locator('#libColor').select_option('2');self.page.locator('#libForm button[type=submit]').click()
  self.page.evaluate("appearance='dark';applyTheme()")
  card=self.page.locator('#libList .librow').first
  self.assertEqual(card.locator('strong').evaluate('e=>getComputedStyle(e).color'),'rgb(194, 154, 248)')
  self.assertNotEqual(card.evaluate('e=>getComputedStyle(e).backgroundColor'),'rgb(22, 22, 22)')
  self.page.evaluate("appearance='light';applyTheme();showPage('mix')")
  self.page.locator('#tplQuickSave').click();self.page.locator('#tplName').fill('Synthetic Template 200:3:1 with a very long name');self.page.locator('#tplForm button[type=submit]').click()
  for width in [320,375,390,430]:
   self.page.set_viewport_size({'width':width,'height':844})
   self.assertTrue(self.page.locator('#tplList .librow').first.evaluate("e=>{const title=e.querySelector('strong'),buttons=[...e.querySelectorAll('button')];return getComputedStyle(title).whiteSpace==='nowrap'&&buttons.every(b=>getComputedStyle(b).whiteSpace==='nowrap'&&b.scrollWidth<=b.clientWidth+1)&&e.getBoundingClientRect().right<=innerWidth}"))
  self.page.locator('[data-tpl-action=edit]').click();self.assertIn('Synthetic Template',self.page.locator('#tplName').input_value())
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
  self.assertIn('200',self.out());self.assertIn('66.7',self.out());self.assertIn('133.3',self.out());self.assertFalse(self.page.locator('#copy').is_disabled());self.page.get_by_text('計算式・計算根拠を見る',exact=True).first.click();self.assertIn('採用した k = 200',self.out());self.fill('samples.1.minimum',201);self.assertIn('最低必要量 201',self.out());self.assertTrue(self.page.locator('#copy').is_disabled());self.fill('samples.1.minimum',0);self.page.locator('#distribution').select_option('weighted');self.fill('samples.1.weight',2);self.assertFalse(self.page.locator('#copy').is_disabled());self.page.locator('#distribution').select_option('stock');self.assertIn('400',self.out());self.page.locator('#allocation').select_option('manual');self.assertEqual(self.page.locator('[data-path="samples.0.v"]').input_value(),'400')
 def test_auto_engine(self):
  self.assertTrue(self.page.evaluate('''()=>{const near=(a,b)=>Math.abs(a-b)<1e-7;let s=initial();s.allocation='auto';s.distribution='equal';s.materials=[{name:'A',stock:'30',target:'10',available:'500',keep:'100'}];s.samples=[10,20,30].map((c,i)=>({name:String(i),basis:'0',v:'400',ratios:['1'],targets:[String(c)],pre:[],minimum:'0',weight:'1'}));let o=calculate(s);if(o.errors.length||!o.samples.every(t=>near(t.total,200))||!near(o.stocks[0].stock,400))return false;s.distribution='weighted';s.samples[1].weight='2';o=calculate(s);if(!near(o.samples[1].total,300)||!near(o.samples[0].total,150))return false;s.distribution='stock';o=calculate(s);if(!near(o.samples[0].total,400)||!near(o.samples[1].total,200)||!near(o.samples[2].total,400/3))return false;s.distribution='equal';s.samples[0].minimum='201';o=calculate(s);if(!o.errors.length)return false;s.samples[0].minimum='0';s.materials=[{name:'A',stock:'30',target:'10',available:'1000',keep:'0'},{name:'B',stock:'4',target:'4',available:'100',keep:'0'},{name:'C',stock:'4',target:'4',available:'100',keep:'0'}];s.samples=[10,20].map((c,i)=>({name:String(i),basis:'0',v:'400',ratios:['200','3','1'],targets:[String(c),'',''],pre:[1,2]}));s.preExtra='20';s.preExtraMode='volume';s.reserve='10';o=calculate(s);if(o.errors.length||o.groups.length!==1||!near(o.stocks[1].stock,100)||!near(o.groups[0].made-o.groups[0].need,20)||o.allocation.limiting[0]!=='B')return false;s.samples[0].rules=[blankRule(),{kind:'direct',rate:'5'},blankRule()];try{calculate(s);return false}catch(e){return e.message.includes('直接指定')}}'''))
 def test_detail_precision(self):
  self.assertEqual(self.page.evaluate("[detailFmt(1.234567),detailFmt(0.333333),detailFmt(0.000012345),detailFmt(200)]"),['1.23','0.33','1.23e-5','200'])
  self.fill('materials.0.stock',30);self.page.get_by_text('計算式・計算根拠を見る',exact=True).first.click()
  details=self.page.locator('#results details').first.inner_text();self.assertIn('133.33',details);self.assertIn('266.67',details);self.assertNotRegex(details,r'\d+\.\d{3,}');self.assertIn('丸め前',details)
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
 def test_cache_recovery(self):
  if self.inline:self.skipTest('Requires HTTP and real service worker')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('()=>!!navigator.serviceWorker.controller')
  self.fill('samples.0.v',321)
  cache=re.search(r"const CACHE='([^']+)'",(ROOT/'sw.js').read_text()).group(1)
  self.assertTrue(self.page.evaluate("async name=>(await caches.open(name)).delete(new URL('index.html',location.href).href)",cache))
  self.page.reload();expect(self.page.locator('[data-path="samples.0.v"]')).to_have_value('321')
  self.assertTrue(self.page.evaluate("async name=>!!(await (await caches.open(name)).match(new URL('index.html',location.href).href))",cache))
  self.ctx.set_offline(True);self.page.reload();expect(self.page.locator('[data-path="samples.0.v"]')).to_have_value('321')
 def test_navigation_query_offline(self):
  if self.inline:self.skipTest('Requires HTTP and real service worker')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('()=>!!navigator.serviceWorker.controller')
  self.ctx.set_offline(True);self.page.goto(self.url+'index.html?test=synthetic');self.assertIn('400',self.out())
 def test_update(self):
  if self.inline:self.skipTest('Service worker update requires HTTP')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('()=>!!navigator.serviceWorker.controller');self.fill('samples.0.v',321)
  sw=ROOT/'sw.js';original=sw.read_text();old_cache=re.search(r"const CACHE='([^']+)'",original).group(1);new_cache=old_cache+'-test'
  try:
   self.assertIn(old_cache,original);sw.write_text(original.replace(old_cache,new_cache,1))
   self.settings();self.page.locator('#checkUpdate').click();self.page.locator('#updateApp').wait_for(timeout=30000)
   with self.page.expect_navigation(wait_until='load',timeout=30000):
    self.page.locator('#updateApp').click()
   expect(self.page.locator('[data-path="samples.0.v"]')).to_have_value('321',timeout=30000)
   expect(self.page.locator('#updateApp')).to_have_count(0)
   self.assertIn('321',self.out())
   self.assertTrue(self.page.evaluate('(name)=>caches.has(name)',new_cache))
   self.assertFalse(self.page.evaluate('(name)=>caches.has(name)',old_cache))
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
  self.page.wait_for_function("() => violations.includes('connect-src') && violations.some(v=>v.startsWith('script-src'))")
  self.page.evaluate("()=>{const f=document.createElement('form');f.action='https://example.invalid/';document.body.append(f);f.submit()}")
  self.page.wait_for_function("() => violations.includes('form-action')")
 def test_template_ui(self):
  self.fill('materials.0.name','CANARY_TEMPLATE_A');self.fill('materials.0.available',800);self.fill('materials.0.keep',100);self.fill('samples.0.v',321)
  self.page.locator('#tplQuickSave').click();self.page.locator('#tplName').fill('Template A');self.page.locator('#tplNote').fill('Note A');self.page.locator('#tplFavorite').check();self.page.locator('#tplForm button[type="submit"]').click();self.assertIn('Template A',self.page.locator('#tplList').inner_text());self.page.locator('#tplSearch').fill('CANARY_TEMPLATE_A');self.assertIn('Template A',self.page.locator('#tplList').inner_text());self.page.locator('[data-tpl-action="edit"]').click();self.page.locator('#tplName').fill('Renamed');self.page.locator('#tplForm button[type="submit"]').click();self.assertIn('Renamed',self.page.locator('#tplList').inner_text());self.page.locator('[data-tpl-action="duplicate"]').click();self.assertEqual(self.page.evaluate('templates.length'),2);self.page.on('dialog',lambda d:d.accept());self.page.locator('[data-tpl-action="delete"]').last.click();self.assertEqual(self.page.evaluate('templates.length'),1);self.page.locator('[data-tpl-action="load"]').click();self.assertTrue(self.page.locator('#mixPage').is_visible());self.assertEqual(self.page.evaluate('[state.materials[0].available,state.materials[0].keep,state.samples[0].v]'),['','0','321']);self.assertTrue(self.page.locator('#copy').is_disabled())
 def test_template_persistence_and_network(self):
  if self.inline:self.skipTest('Requires HTTP and real browser storage')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('!!navigator.serviceWorker.controller');requests=[];self.ctx.on('request',lambda r:requests.append((r.method,r.url,r.post_data)))
  self.fill('materials.0.name','PRIVATE_TEMPLATE_CANARY');self.page.locator('#tplQuickSave').click();self.page.locator('#tplName').fill('PRIVATE_TEMPLATE_CANARY');self.page.locator('#tplForm button[type="submit"]').click();self.page.locator('#tplSearch').fill('PRIVATE_TEMPLATE_CANARY');self.page.on('dialog',lambda d:d.accept());self.page.locator('[data-tpl-action="load"]').click();self.page.wait_for_timeout(500);self.assertEqual(requests,[]);self.page.reload();self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="templates"]').click();self.assertIn('PRIVATE_TEMPLATE_CANARY',self.page.locator('#tplList').inner_text())
 def test_ui_folding_and_navigation(self):
  self.fill('materials.0.name','Material long name'); self.fill('samples.0.v',321)
  self.page.locator('[data-fold="materials:0"]').click();self.assertFalse(self.page.locator('[data-path="materials.0.stock"]').is_visible());self.assertIn('Material long name',self.page.locator('#materials .itemHead').inner_text())
  self.page.locator('[data-fold-all="materials"][data-open="1"]').click();self.assertTrue(self.page.locator('[data-path="materials.0.stock"]').is_visible());self.page.locator('[data-jump="samplesSection"]').click();self.assertEqual(self.page.locator('[data-path="samples.0.v"]').input_value(),'321');self.assertIn('321',self.out())
 def test_ui_portrait_and_cards(self):
  self.fill('materials.0.available',2000);self.fill('samples.0.name','Sample 200:3 - long name');self.page.locator('#addSample').click();self.fill('samples.1.name','Sample 80:3 - long name');self.page.locator('#toggle').click();self.page.locator('#viewCards').click()
  for w in (320,375,390,430):
   self.page.set_viewport_size({'width':w,'height':844});self.assertTrue(self.page.locator('.mixCards').is_visible());self.assertEqual(self.page.locator('.sampleResult h3').first.inner_text(),'Sample 200:3 - long name');self.assertEqual(self.page.locator('.sampleResult h3').first.evaluate('e=>getComputedStyle(e).whiteSpace'),'nowrap');self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),w+1)
   self.page.locator('#viewTable').click();self.assertTrue(self.page.locator('.mixTable').is_visible());self.assertTrue(self.page.locator('.mixTable th').nth(1).evaluate('e=>getComputedStyle(e).whiteSpace=== "nowrap"'));self.assertTrue(self.page.locator('.mixTable .scroll').evaluate('e=>e.scrollWidth>e.clientWidth'));self.assertEqual(self.page.locator('.mixTable th').first.evaluate('e=>getComputedStyle(e).position'),'sticky');self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),w+1);self.page.locator('#viewCards').click()
  self.page.locator('[data-done="0"]').check();self.assertIn('1 / 2',self.page.locator('#mixProgress').inner_text());self.page.locator('#toggle').click();self.fill('samples.0.v',300);self.page.locator('#toggle').click();self.assertFalse(self.page.locator('[data-done="0"]').is_checked())
 def test_theme_and_stage_details(self):
  self.fill('materials.0.stock',30);self.assertGreaterEqual(self.page.locator('#results section .calcDetail').count(),3);self.assertIn('希釈',self.page.locator('#results section').first.inner_text());self.page.locator('#results .calcDetail summary').first.click();self.assertIn('133.33',self.page.locator('#results .calcDetail').first.inner_text());self.settings();self.page.locator('#themeChoice').select_option('dark');self.assertEqual(self.page.locator('html').get_attribute('data-theme'),'dark');self.page.locator('#themeChoice').select_option('light');self.assertEqual(self.page.locator('html').get_attribute('data-theme'),'light');self.page.emulate_media(color_scheme='dark');self.page.locator('#themeChoice').select_option('auto');self.assertEqual(self.page.locator('html').get_attribute('data-theme'),'dark');self.page.locator('#minPipette').fill('200');self.page.locator('#minPipette').dispatch_event('change');self.assertTrue(self.page.evaluate('pipetteMin===200'));self.assertIn('最低採取量',self.out())
 def test_quality_rounding(self):
  self.assertTrue(self.page.evaluate("()=>{const o={samples:[{name:'TEST',pre:[],preTotal:0,volumes:[0.075]}],materials:[{name:'A'}]};return qualityWarnings(o,'混合').includes('33.33') && qualityWarnings(o,'混合').includes('最低採取量')}"))
 def test_sticky_header_and_learning(self):
  for w in (320,390,430,1100):
   self.page.set_viewport_size({'width':w,'height':600});self.page.evaluate('window.scrollTo(0,document.body.scrollHeight)');self.page.wait_for_timeout(100)
   self.assertGreater(self.page.evaluate('window.scrollY'),50);self.assertLess(self.page.locator('#topbar').bounding_box()['y'],20);self.assertTrue(self.page.locator('#toggle').is_visible());self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),w+1)
  self.page.set_viewport_size({'width':390,'height':844});self.page.locator('#toggle').click();self.page.evaluate('window.scrollTo(0,document.body.scrollHeight)');self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="learn"]').click();self.assertTrue(self.page.locator('#learnPage').is_visible());self.page.locator('#learnTheoryTab').click();self.page.locator('#learnTheory .learnTopic').nth(3).locator('summary').click();self.assertIn('添加後基準',self.page.locator('#learnPage').inner_text());self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="mix"]').click();self.page.locator('#toggle').click();self.fill('materials.0.stock',30);self.page.locator('#results .calcDetail summary').first.click();self.assertIn('溶質の質量は変わらない',self.page.locator('#results .calcDetail').first.inner_text());self.assertIn('今回の条件で計算・検算',self.page.locator('#results .calcDetail').first.inner_text())
 def test_material_color(self):
  self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="library"]').click();self.page.locator('#libNew').click();self.page.locator('#libName').fill('COLOR_TEST');self.page.locator('#libStock').fill('10');self.page.locator('#libColor').select_option('2');self.page.locator('#libForm button[type="submit"]').click();self.assertEqual(self.page.evaluate('library[0].color'),'2');self.page.locator('[data-lib-edit]').click();self.assertEqual(self.page.locator('#libColor').input_value(),'2');self.page.locator('#libCancel').click();self.page.locator('#menuToggle').click();self.page.locator('.navbtn[data-page="mix"]').click();self.page.locator('[data-lib-pick="0"]').select_option(self.page.evaluate('library[0].id'));self.fill('materials.0.available',1000);self.assertEqual(self.page.evaluate('state.materials[0].color'),'2');self.assertEqual(self.page.locator('#materials .item').first.evaluate("e=>e.style.getPropertyValue('--accent-dark')"),'#C29AF8');self.assertGreater(self.page.locator('#results .materialTint').count(),0);self.page.evaluate("appearance='dark';applyTheme()");self.assertEqual(self.page.locator('#materials .itemHead strong').first.evaluate('e=>getComputedStyle(e).color'),'rgb(194, 154, 248)')
 def test_undo_redo_090(self):
  self.assertTrue(self.page.locator('#undoInput').is_disabled());self.fill('samples.0.v',123);self.assertEqual(self.page.evaluate('state.samples[0].v'),'123');self.page.locator('#undoInput').click();self.assertEqual(self.page.evaluate('state.samples[0].v'),'400');self.page.locator('#redoInput').click();self.assertEqual(self.page.evaluate('state.samples[0].v'),'123');self.page.locator('#addSample').click();self.assertEqual(self.page.evaluate('state.samples.length'),2);self.page.locator('#undoInput').click();self.assertEqual(self.page.evaluate('state.samples.length'),1);self.fill('samples.0.v',200);self.assertTrue(self.page.locator('#redoInput').is_disabled())
  self.page.evaluate("()=>{for(let i=0;i<35;i++){undoResetGroup();state.samples[0].v=String(201+i);update();}}")
  self.assertEqual(self.page.evaluate('undoPast.length'),30)
 def test_history_090(self):
  self.fill('materials.0.name','SYNTHETIC_MATERIAL_A');self.fill('materials.0.available',800);self.fill('materials.0.keep',50);self.fill('samples.0.v',123);self.page.locator('#historyQuickSave').click();self.page.locator('#historyName').fill('Synthetic preparation');self.page.locator('#historyNote').fill('test note');self.page.locator('#historyCompletion').select_option('completed');self.page.locator('#historyForm button[type=submit]').click();self.assertIn('Synthetic preparation',self.page.locator('#historyList').inner_text());self.assertEqual(self.page.evaluate('historyRecords[0].snapshot.materials[0].available'),'800');self.assertEqual(self.page.evaluate('historyRecords[0].result.samples[0].v'), '123');self.page.locator('#historySearch').fill('test note');self.assertEqual(self.page.locator('[data-history-action=report]').count(),1);self.page.locator('[data-history-action=edit]').click();self.page.locator('#historyName').fill('Renamed synthetic');self.page.locator('#historyForm button[type=submit]').click();self.assertIn('Renamed synthetic',self.page.locator('#historyList').inner_text());self.page.on('dialog',lambda d:d.accept());self.page.locator('[data-history-action=restore]').click();self.assertEqual(self.page.evaluate('[state.materials[0].available,state.materials[0].keep,state.samples[0].v]'),['','0','123']);self.page.locator('#undoInput').click();self.assertEqual(self.page.evaluate('state.materials[0].available'),'800');self.page.locator('#menuToggle').click();self.page.locator('[data-page=history]').click();self.page.locator('[data-history-action=delete]').click();self.assertEqual(self.page.evaluate('historyRecords.length'),0)
 def test_report_090(self):
  self.fill('materials.0.name','=SYNTHETIC_CANARY');self.fill('samples.0.v',200);self.page.locator('#reportQuickOpen').click();self.page.locator('#reportName').fill('Synthetic report');self.page.locator('#reportNote').fill('Report only');self.assertIn('Synthetic report',self.page.locator('#reportPreview').inner_text());self.assertIn('Report only',self.page.locator('#reportPreview').inner_text());self.assertEqual(self.page.evaluate('historyRecords.length'),0);self.assertIn('=SYNTHETIC_CANARY',self.page.locator('#reportPreview').inner_text());self.assertIn('母液残量',self.page.locator('#reportPreview').inner_text());self.assertTrue(self.page.evaluate("()=>csvCell('=SYNTHETIC_CANARY').charCodeAt(1)===39"));self.page.locator('#reportChecks input[value=details]').check();self.assertIn('原理・計算・検算',self.page.locator('#reportPreview').inner_text());self.page.locator('#reportChecks input[value=stocks]').uncheck();self.assertNotIn('母液量の最終確認（体積',self.page.locator('#reportPreview').inner_text().split('原理・計算・検算')[0]);self.page.evaluate('()=>{window.print=()=>{window.printCalled=true}}');self.page.locator('#reportPDF').click();self.assertTrue(self.page.evaluate('window.printCalled'));self.assertIn('溶液調製レポート',self.page.locator('#printReport').text_content());self.page.emulate_media(media='print');self.assertTrue(self.page.locator('#printReport').is_visible());self.assertFalse(self.page.locator('#shell').is_visible());self.page.emulate_media(media='screen');self.assertFalse(self.page.locator('#printReport').is_visible());self.page.evaluate("window.dispatchEvent(new Event('afterprint'))");self.assertFalse(self.page.evaluate("document.body.classList.contains('reportPrinting')"));self.assertTrue(self.page.evaluate("()=>{const a=printTableChunks({key:'mix',title:'T',rows:[Array.from({length:30},(_,i)=>String(i)),Array.from({length:30},(_,i)=>String(i))]});return a.length===6&&a.every(x=>x.rows[0].length<=6&&x.rows[0][0]==='0')}"));
  for w in (320,375,390,430):
   self.page.set_viewport_size({'width':w,'height':844});self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),w+1)
 def test_black_and_explanations_090(self):
  self.page.evaluate("appearance='dark';applyTheme()");self.assertEqual(self.page.locator('body').evaluate('e=>getComputedStyle(e).backgroundColor'),'rgb(0, 0, 0)');self.page.locator('#results .calcDetail summary').first.click();self.assertTrue(self.page.locator('#results .learnBlock strong').first.evaluate("e=>e.nextElementSibling?.tagName==='BR'"));self.assertEqual(self.page.locator('#materials .itemHead strong').first.evaluate('e=>getComputedStyle(e).color'),'rgb(57, 214, 160)')
 def test_history_real_storage_and_network_090(self):
  if self.inline:self.skipTest('Requires HTTP and real browser storage')
  self.page.evaluate('navigator.serviceWorker.ready');self.page.wait_for_function('!!navigator.serviceWorker.controller');requests=[];self.ctx.on('request',lambda r:requests.append((r.method,r.url,r.post_data)))
  self.fill('materials.0.name','SYNTHETIC_HISTORY_CANARY');self.page.locator('#historyQuickSave').click();self.page.locator('#historyName').fill('Synthetic record');self.page.locator('#historyForm button[type=submit]').click();self.page.locator('[data-history-action=report]').click();self.page.locator('#reportChecks input[value=details]').check();self.page.wait_for_timeout(400);self.assertEqual(requests,[]);self.page.reload();self.page.locator('#menuToggle').click();self.page.locator('[data-page=history]').click();self.assertIn('SYNTHETIC_HISTORY_CANARY',self.page.locator('#historyList').inner_text())
 def test_report_download_090(self):
  self.fill('materials.0.name','=SYNTHETIC_DOWNLOAD');self.page.locator('#reportQuickOpen').click();self.page.locator('#reportName').fill('Synthetic export');
  with self.page.expect_download() as info:self.page.locator('#reportCSV').click()
  csv=info.value;self.assertTrue(csv.suggested_filename.endswith('.csv'));data=csv.path().read_bytes();self.assertTrue(data.startswith(bytes([239,187,191])));self.assertIn("'=SYNTHETIC_DOWNLOAD",data.decode('utf-8-sig'));self.assertIn('Synthetic export',data.decode('utf-8-sig'))
  with self.page.expect_download() as info:self.page.locator('#reportText').click()
  txt=info.value;self.assertTrue(txt.suggested_filename.endswith('.txt'));self.assertIn('Synthetic export',txt.path().read_text());self.assertIn('=SYNTHETIC_DOWNLOAD',txt.path().read_text())
 def test_zero_reference_and_tiny_stock(self):
  self.assertTrue(self.page.evaluate("""()=>{let s=initial();s.materials=[0,1,2].map(j=>({name:'M'+j,stock:'10',target:'10',available:'1000'}));s.samples=[{name:'S',basis:'0',v:'100',ratios:['1','0','0'],targets:['','',''],pre:[],rules:[blankRule(),blankRule(),{kind:'mass',rate:'10',basis:'before',refs:[1]}]}];try{calculate(s);return false}catch(e){if(!e.message.includes('基準材料の使用量が0'))return false} s.samples[0].rules[2].rate='0';if(calculate(s).errors.length)return false; s=initial();s.materials[0].available='0';s.samples[0].v='1e-10';return calculate(s).errors.length===1}"""))
 def test_csv_safety_093(self):
  for value in ['=1+1','＋1+1','＠SUM(A1)','－1+2','＝1+1','\x00=1+1','\u200b=1+1','\tplain','\nplain','  -1+2']:
   self.assertEqual(self.page.evaluate("v=>csvCell(v).charCodeAt(1)",value),39,value)
  for value in ['-12.5','+1e-3','normal','A,B','A"B']:
   self.assertNotEqual(self.page.evaluate("v=>csvCell(v).charCodeAt(1)",value),39,value)
  self.assertEqual(self.page.evaluate("v=>esc(v)","<&>\"'"),"&lt;&amp;&gt;&quot;&#39;")
 def test_learning_tabs_and_search_101(self):
  self.page.locator('#releaseDismiss').click();self.page.evaluate("showPage('learn')")
  self.assertTrue(self.page.locator('#learnGuide').is_visible());self.assertFalse(self.page.locator('#learnTheory').is_visible())
  self.page.locator('#learnTheoryTab').click();self.assertEqual(self.page.locator('#learnTheory .learnTopic').count(),8)
  self.page.locator('#learnSearch').fill('添加後基準');self.assertEqual(self.page.locator('#learnTheory .learnTopic:visible').count(),1)
  self.page.locator('#learnTheory .learnTopic:visible summary').click();self.assertIn('11.11',self.page.locator('#learnTheory .learnTopic:visible').inner_text())
  self.page.locator('#learnSearch').fill('no_such_topic');self.assertTrue(self.page.locator('#learnEmpty').is_visible())
  self.page.locator('#learnGuideTab').click();self.assertFalse(self.page.locator('#learnEmpty').is_visible());self.assertEqual(self.page.locator('#learnSearch').input_value(),'')
  for theme in ['light','dark']:
   self.page.evaluate('t=>{appearance=t;applyTheme()}',theme)
   for width in [320,375,390,430,1024]:
    self.page.set_viewport_size({'width':width,'height':844});self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'),width+1)
 def test_minimum_and_progress_101(self):
  self.page.locator('#releaseDismiss').click();self.assertEqual(self.page.evaluate('pipetteMin'),2);self.settings();self.assertEqual(self.page.locator('#minPipette').input_value(),'2')
  self.page.locator('#minPipette').fill('0.5');self.page.locator('#minPipette').dispatch_event('change');self.assertEqual(self.page.evaluate('pipetteMin'),0.5)
  self.page.locator('#resetMinimum').click();self.assertEqual(self.page.evaluate('pipetteMin'),2)
  self.page.locator('#minPipette').fill('');self.page.locator('#minPipette').dispatch_event('change');self.assertEqual(self.page.evaluate('pipetteMin'),0)
  self.page.evaluate("showPage('mix')");self.page.locator('#toggle').click();self.page.locator('#viewCards').click();self.page.locator('[data-done="0"]').check();self.assertTrue(self.page.locator('.sampleResult.prepared').is_visible());self.assertEqual(self.page.locator('#mixProgressBar').evaluate('e=>e.value'),1)
  self.page.locator('[data-done="0"]').uncheck();self.assertEqual(self.page.locator('.sampleResult.prepared').count(),0);self.assertEqual(self.page.locator('#mixProgressBar').evaluate('e=>e.value'),0)
if __name__=='__main__':
 subprocess.run([sys.executable, str(ROOT/'tests'/'independent_audit.py')], check=True)
 unittest.main(verbosity=2)
