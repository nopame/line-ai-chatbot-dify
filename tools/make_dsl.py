"""สร้างไฟล์ DSL ของ Chatflow "Jong Stit LINE Bot" สำหรับนำเข้า Dify (สตูดิโอ → นำเข้าแอป)
ใช้: python3 tools/make_dsl.py <KB_สินค้า_ID> <KB_เอกสาร_ID> [ไฟล์ผลลัพธ์]
    ยังไม่มีคลังความรู้ (นำเข้าแอปก่อน แล้วค่อยนำเข้าทับเมื่อมีคลัง): python3 tools/make_dsl.py - -
อ่าน BOT_NAME / BOT_GENDER / AI_MODEL / EMBEDDING_MODEL จาก .env (เว้นว่างใช้ค่าเริ่มต้น) · รวม Docs/ตั้งค่าบอท.md + Docs/system-prompt.txt เป็น SYSTEM
ต้องมี: pip install pyyaml
"""
import yaml, sys, os, json, re
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
docs=os.path.join(ROOT,'Docs')+'/'
env={}
if os.path.exists(os.path.join(ROOT,'.env')):
    for line in open(os.path.join(ROOT,'.env'),encoding='utf-8'):
        if '=' in line and not line.lstrip().startswith('#'):
            k,v=line.split('=',1); env[k.strip()]=v.strip()
BOT_NAME=env.get('BOT_NAME') or 'ผู้ช่วย AI ของ Jong Stit'
BOT_GENDER=env.get('BOT_GENDER') or 'ชาย'
if len(sys.argv)<3: sys.exit(__doc__)
# โมเดล: .env (AI_MODEL / EMBEDDING_MODEL) → Docs/ค่าตั้งและชุดทดสอบ.md → ค่าในไฟล์นี้ · ผู้ให้บริการ: Docs (ค่าเริ่มต้น OpenRouter)
CFG={}
for line in open(docs+'ค่าตั้งและชุดทดสอบ.md',encoding='utf-8'):
    m=re.match(r'\|\s*(ai_provider|ai_model|embedding_model)\s*\|\s*([^|]+?)\s*\|',line)
    if m: CFG[m.group(1)]=m.group(2)
PROVIDERS={'openrouter':'langgenius/openrouter/openrouter','openai':'langgenius/openai/openai'}
PROVIDER=PROVIDERS.get(CFG.get('ai_provider','OpenRouter').strip().lower(),'langgenius/openrouter/openrouter')
AI_MODEL=env.get('AI_MODEL') or CFG.get('ai_model') or 'openai/gpt-6-luna'
EMB_MODEL=env.get('EMBEDDING_MODEL') or CFG.get('embedding_model') or 'openai/text-embedding-3-small'
# รุ่นแบบคิดก่อนตอบ: ลดการคิดให้ต่ำสุดและซ่อนความคิด ไม่งั้นบล็อก <think> หลุดถึงลูกค้า (CHANGELOG 15 ธ.ค. 2569)
# ใส่เฉพาะรุ่นที่ตรวจกับปลั๊กอิน OpenRouter แล้ว (แต่ละรุ่นรับค่าไม่เท่ากัน เช่น haiku ไม่มี none · gpt-4.1-mini ไม่มีช่องนี้)
REASONING={'openai/gpt-6-luna':'none','anthropic/claude-haiku-5.5':'low'}
PARAMS={'temperature':0.3}
if AI_MODEL in REASONING: PARAMS.update({'reasoning_effort':REASONING[AI_MODEL],'exclude_reasoning_tokens':True})

bot=open(docs+'ตั้งค่าบอท.md',encoding='utf-8').read().splitlines()
# ตัดบรรทัดคำอธิบายสำหรับคน (บรรทัด 2-3 และย่อหน้าในวงเล็บที่อธิบาย .env)
bot=[l for i,l in enumerate(bot) if i not in (1,2) and not l.startswith('(ตั้งค่าที่ไฟล์ `.env`')]
bot='\n'.join(bot).replace('{{BOT_NAME}}',BOT_NAME).replace('{{BOT_GENDER}}',BOT_GENDER)
while '\n\n\n' in bot: bot=bot.replace('\n\n\n','\n\n')
sp=open(docs+'system-prompt.txt',encoding='utf-8').read()
system=bot.rstrip()+'\n\n'+sp.rstrip()+'\n\n<context>\n{{#context#}}\n</context>'
assert '{{BOT' not in system
KB=[x for x in (sys.argv[1],sys.argv[2]) if x and x!='-']
S,Q,K,F,L,B,C,V,A='1764000000001','1764000000009','1764000000002','1764000000005','1764000000003','1764000000008','1764000000006','1764000000007','1764000000004'
def edge(a,b,ta,tb): return {'id':f'{a}-source-{b}-target','source':a,'sourceHandle':'source','target':b,'targetHandle':'target','type':'custom','zIndex':0,'data':{'sourceType':ta,'targetType':tb,'isInIteration':False,'isInLoop':False}}
def node(i,x,data): return {'id':i,'type':'custom','position':{'x':x,'y':280},'positionAbsolute':{'x':x,'y':280},'width':244,'height':100,'selected':False,'sourcePosition':'right','targetPosition':'left','data':data}
# ปุ่ม "ดูเพิ่ม" ส่งข้อความ "ดูเพิ่ม: <หัวข้อ>" → ตัดสินค้าที่เคยแสดงแล้วออกจาก context (กันซ้ำแบบแน่นอน ไม่พึ่งโมเดล)
FILTER_CODE = """import re

def main(result: list, shown: str, query: str) -> dict:
    items = result or []
    if (query or '').strip().startswith(('ดูเพิ่ม', 'More')):
        seen = set(c for c in (shown or '').split(',') if c)
        out = []
        for it in items:
            m = re.search(r'รหัสสินค้า:\\s*(\\S+)', str(it.get('content', '')))
            if m and m.group(1) in seen:
                continue
            out.append(it)
        items = out
    return {'result': items}
"""
COLLECT_CODE = """import re

def main(text: str, shown: str) -> dict:
    codes = []  # คำถามใหม่ = หัวข้อใหม่: เริ่มนับสินค้าที่แสดงใหม่ (ดูเพิ่มจะต่อจากชุดนี้)
    for c in re.findall(r'"code"\\s*:\\s*"([^"]+)"', text or ''):
        if c not in codes:
            codes.append(c)
    return {'shown': ','.join(codes[-200:])}
"""
BUILD_CODE = """import json
import re

FIELD = {'code': 'รหัสสินค้า', 'name': 'ชื่อสินค้า', 'url_th': 'ลิงก์ (ไทย)', 'url_en': 'ลิงก์ (English)', 'image': 'รูปสินค้า', 'weight': 'น้ำหนักผ้า'}
BLOCK = re.compile(r'```\\s*cards\\s*\\n?(.*?)(?:```|$)', re.S | re.I)


def parse(content):
    p = {}
    for line in str(content or '').splitlines():
        for k, label in FIELD.items():
            if line.startswith(label + ':'):
                p[k] = line.split(':', 1)[1].strip()
    return p if p.get('code') else None


def main(text: str, result: list, shown: str, query: str) -> dict:
    text = re.sub(r'<think>.*?</think>', '', text or '', flags=re.S).strip()
    m = BLOCK.search(text)
    if not m:
        return {'text': text}
    rest = (text[:m.start()] + text[m.end():]).strip()
    try:
        data = json.loads(m.group(1).strip())
    except Exception:
        data = {}
    if isinstance(data, list):
        data = {'items': data}
    want = [str(c).strip() for c in (data.get('codes') or [])]
    want += [str(i.get('code', '')).strip() for i in (data.get('items') or []) if isinstance(i, dict)]
    more = str(data.get('more') or '').strip()
    products = {}
    order = []
    for r in result or []:
        p = parse(r.get('content') if isinstance(r, dict) else '')
        if p and p['code'] not in products:
            products[p['code']] = p
            order.append(p['code'])
    is_more = (query or '').strip().startswith(('ดูเพิ่ม', 'More'))
    skip = set(c for c in (shown or '').split(',') if c) if is_more else set()
    thai = bool(re.search(r'[\\u0E00-\\u0E7F]', (query or '') + rest))
    picked = []
    for c in want + order:  # รหัสที่โมเดลเลือกก่อน แล้วเติมจากผลค้นจนครบ 5 · ใช้เฉพาะรหัสที่มีจริงในผลค้น
        if c in products and c not in picked and c not in skip:
            picked.append(c)
        if len(picked) == 5:
            break
    if not picked:
        return {'text': rest}
    items = []
    for c in picked:
        p = products[c]
        name = p.get('name', c)
        if not thai and ' / ' in name:
            name = name.split(' / ', 1)[1]
        url = p.get('url_th') if thai else p.get('url_en')
        gsm = p.get('weight', '').split('·')[0].strip()
        items.append({'name': name, 'code': c, 'url': url or p.get('url_th') or p.get('url_en') or '',
                      'image': p.get('image', ''), 'gsm': gsm})
    left = [c for c in order if c not in picked and c not in skip]
    block = {'items': items}
    if more and left:  # ไม่มีสินค้าเหลือในผลค้น → ไม่แสดงการ์ดดูเพิ่ม
        block['more'] = more
    return {'text': rest + '\\n```cards\\n' + json.dumps(block, ensure_ascii=False) + '\\n```'}
"""
QUERY_CODE = """def main(query: str) -> dict:
    q = (query or '').strip()
    for p in ('ดูเพิ่ม:', 'ดูเพิ่ม', 'More:', 'More'):
        if q.startswith(p):
            q = q[len(p):].strip()
            break
    return {'q': q or (query or '')}
"""

def build_catalog():
    rows = []
    for d in open(docs + '1-สินค้า.md', encoding='utf-8').read().split('[[สินค้า]]')[1:]:
        f = {}
        for l in d.strip().splitlines():
            if ':' in l:
                k, v = l.split(':', 1); f[k.strip()] = v.strip()
        if not f.get('รหัสสินค้า'):
            continue
        pid = f.get('ลิงก์ (ไทย)', '').rsplit('/', 1)[-1]
        img = f.get('รูปสินค้า', '').rsplit('/', 1)[-1].replace('og-' + pid + '-', '').replace('.jpg', '')
        rows.append([f['รหัสสินค้า'], f.get('ชื่อสินค้า', ''), f.get('ประเภทผ้า', ''), pid, img,
                     f.get('น้ำหนักผ้า', '').split('·')[0].strip().replace(' gsm', ''),
                     f.get('คำค้นที่เกี่ยวข้อง', '')[:80]])
    return json.dumps(rows, ensure_ascii=False, separators=(',', ':'))
END_TH = 'ค่ะ' if BOT_GENDER.strip() == 'หญิง' else 'ครับ'
PAGE_CODE = """import json
import re

FIELD = {'code': 'รหัสสินค้า', 'name': 'ชื่อสินค้า', 'url_th': 'ลิงก์ (ไทย)', 'url_en': 'ลิงก์ (English)', 'image': 'รูปสินค้า', 'weight': 'น้ำหนักผ้า', 'type': 'ประเภทผ้า'}
END = '__END__'
CATALOG = json.loads(__CATALOG__)


def parse(content):
    p = {}
    for line in str(content or '').splitlines():
        for k, label in FIELD.items():
            if line.startswith(label + ':'):
                p[k] = line.split(':', 1)[1].strip()
    return p if p.get('code') else None


def main(result: list, shown: str, query: str) -> dict:
    q = (query or '').strip()
    english = q.startswith('More')
    topic = re.sub(r'^(ดูเพิ่ม|More)\\s*:?\\s*', '', q).strip()
    seen = [c for c in (shown or '').split(',') if c]
    fresh = []
    for r in result or []:
        p = parse(r.get('content') if isinstance(r, dict) else '')
        if p and p['code'] not in seen and all(p['code'] != f['code'] for f in fresh):
            fresh.append(p)
    # ผลค้นหมด (Dify ค้นได้สูงสุด 10 ชิ้นต่อครั้ง) → ไล่ต่อจากแคตตาล็อก: ชนิดผ้าเดียวกับผลค้น หรือคำค้นตรงหัวข้อ
    types = set()
    for r in result or []:
        m = re.search(r'ประเภทผ้า:\\s*(.+)', str(r.get('content', '')) if isinstance(r, dict) else '')
        if m:
            types.add(m.group(1).strip())
    by_code = {row[0]: row for row in CATALOG}
    first = [by_code[c][2] for c in seen[:3] if c in by_code]  # ชนิดผ้าของ 3 รายการแรกของหัวข้อนี้ (ตรงที่สุด)
    key = topic.replace('ผ้า', '').replace('ทำ', '').strip().lower()
    have = set(seen) | set(f['code'] for f in fresh)
    extra = []
    for c, name, typ, pid, img, gsm, kw in CATALOG:
        if c in have:
            continue
        score = (4 if typ in first else 0) + (1 if typ in types else 0) + (3 if key and (key in name.lower() or key in kw.lower()) else 0)
        if score:
            extra.append((-score, len(extra), {'code': c, 'name': name, 'url_th': 'https://www.jongstit.com/th/product/' + pid,
                          'url_en': 'https://www.jongstit.com/en/product/' + pid,
                          'image': ('https://www.jongstit.com/en/images/og-' + pid + '-' + img + '.jpg') if img else '',
                          'weight': (gsm + ' gsm') if gsm else ''}))
    # รวมผลค้นกับแคตตาล็อกแล้วเรียง: ชนิดผ้าเดียวกับ 5 รายการแรกของหัวข้อมาก่อน
    ranked = [(-(10 if f.get('type') in first else 2), i, f) for i, f in enumerate(fresh)] + \
             [(s, 100 + i, f) for s, i, f in extra]
    fresh = [x[2] for x in sorted(ranked, key=lambda x: (x[0], x[1]))]
    page, left = fresh[:5], fresh[5:]
    if not page:
        if english:
            text = 'That is everything we have for ' + topic + '. Tell me the weight, color or use you need, or I can ask our sales team to contact you.'
        else:
            text = 'แสดง' + topic + 'ครบแล้ว' + END + ' ถ้าต้องการสเปกเฉพาะ เช่น น้ำหนัก สี หรือการใช้งาน บอกได้เลย' + END + ' หรือให้ฝ่ายขายติดต่อกลับก็ได้' + END
        return {'text': text, 'shown': ','.join(seen)}
    items = []
    for p in page:
        name = p.get('name', p['code'])
        if english and ' / ' in name:
            name = name.split(' / ', 1)[1]
        url = (p.get('url_en') if english else p.get('url_th')) or p.get('url_th') or p.get('url_en') or ''
        items.append({'name': name, 'code': p['code'], 'url': url, 'image': p.get('image', ''),
                      'gsm': p.get('weight', '').split('·')[0].strip()})
    block = {'items': items}
    if left:
        block['more'] = topic
    head = ('More fabrics for ' + topic) if english else ('ผ้าเพิ่มเติม · ' + topic)
    codes = seen + [i['code'] for i in items]
    return {'text': head + '\\n```cards\\n' + json.dumps(block, ensure_ascii=False) + '\\n```',
            'shown': ','.join(codes[-300:])}
""".replace('__END__', END_TH).replace('__CATALOG__', repr(build_catalog()))
CONV_ID='3f1c2a9e-7b4d-4e6a-9c1f-5a2b8d7e6f01'
I,Q,K2,P,V2,A2='1764000000010','1764000000009','1764000000011','1764000000012','1764000000013','1764000000014'
def edge2(a,b,ta,tb,h): e=edge(a,b,ta,tb); e['sourceHandle']=h; e['id']=f'{a}-{h}-{b}-target'; return e
def nodey(i,x,y,data): n=node(i,x,data); n['position']={'x':x,'y':y}; n['positionAbsolute']={'x':x,'y':y}; return n
KR_WEIGHTS={'weight_type':'customized','vector_setting':{'vector_weight':0.7,'embedding_provider_name':PROVIDER,'embedding_model_name':EMB_MODEL},'keyword_setting':{'keyword_weight':0.3}}
dsl={
 'app':{'name':'Jong Stit LINE Bot','mode':'advanced-chat','icon':'🧵','icon_background':'#E0F2FE','description':'LINE AI chatbot ของ Jong Stit (ตอบจากคลังสินค้าและเอกสาร พร้อมการ์ดสินค้า)','use_icon_as_answer_icon':False},
 'kind':'app','version':'0.3.0',
 'workflow':{
  'conversation_variables':[{'id':CONV_ID,'name':'shown_codes','value_type':'string','value':'','description':'รหัสสินค้าที่แสดงเป็นการ์ดไปแล้วในบทสนทนานี้ (ใช้แบ่งหน้าตอนกดดูเพิ่ม)','selector':['conversation','shown_codes']}],
  'environment_variables':[],
  'features':{'file_upload':{'enabled':False},'opening_statement':'','retriever_resource':{'enabled':False},'sensitive_word_avoidance':{'enabled':False},'speech_to_text':{'enabled':False},'suggested_questions':[],'suggested_questions_after_answer':{'enabled':False},'text_to_speech':{'enabled':False,'language':'','voice':''}},
  'graph':{
   'edges':[edge(S,I,'start','if-else'),
            edge2(I,Q,'if-else','code','true'),edge(Q,K2,'code','knowledge-retrieval'),edge(K2,P,'knowledge-retrieval','code'),edge(P,V2,'code','assigner'),edge(V2,A2,'assigner','answer'),
            edge2(I,K,'if-else','knowledge-retrieval','false'),edge(K,L,'knowledge-retrieval','llm'),edge(L,B,'llm','code'),edge(B,C,'code','code'),edge(C,V,'code','assigner'),edge(V,A,'assigner','answer')],
   'nodes':[
    node(S,80,{'type':'start','title':'Start','desc':'','selected':False,'variables':[
      {'variable':'displayName','label':'displayName','type':'text-input','required':False,'max_length':256,'options':[]}]}),  # ยังไม่รองรับรูปจากลูกค้า
    node(I,380,{'type':'if-else','title':'ดูเพิ่ม?','desc':'ข้อความจากปุ่มดูเพิ่ม → แบ่งหน้าโดยไม่ใช้ AI','selected':False,
      'cases':[{'case_id':'true','logical_operator':'or','conditions':[
        {'id':'c1','varType':'string','variable_selector':['sys','query'],'comparison_operator':'start with','value':'ดูเพิ่ม'},
        {'id':'c2','varType':'string','variable_selector':['sys','query'],'comparison_operator':'start with','value':'More:'}]}]}),
    nodey(Q,680,80,{'type':'code','title':'Clean Query','desc':'ตัดคำว่า ดูเพิ่ม: ก่อนค้น','selected':False,'code_language':'python3','code':QUERY_CODE,
      'variables':[{'variable':'query','value_selector':['sys','query']}],'outputs':{'q':{'type':'string','children':None}}}),
    nodey(K2,980,80,{'type':'knowledge-retrieval','title':'Retrieve More','desc':'ค้นลึก 50 ชิ้นสำหรับหน้าถัดไป','selected':False,
      'query_variable_selector':[Q,'q'],'dataset_ids':KB[:1],'retrieval_mode':'multiple',
      'multiple_retrieval_config':{'top_k':50,'score_threshold':None,'reranking_enable':False,'reranking_mode':'weighted_score','weights':KR_WEIGHTS}}),
    nodey(P,1280,80,{'type':'code','title':'Next Page','desc':'5 รายการถัดไปที่ยังไม่เคยแสดง','selected':False,'code_language':'python3','code':PAGE_CODE,
      'variables':[{'variable':'result','value_selector':[K2,'result']},{'variable':'shown','value_selector':['conversation','shown_codes']},{'variable':'query','value_selector':['sys','query']}],
      'outputs':{'text':{'type':'string','children':None},'shown':{'type':'string','children':None}}}),
    nodey(V2,1580,80,{'type':'assigner','title':'Save Shown (More)','desc':'','selected':False,'version':'2',
      'items':[{'variable_selector':['conversation','shown_codes'],'input_type':'variable','operation':'over-write','value':[P,'shown']}]}),
    nodey(A2,1880,80,{'type':'answer','title':'Answer (More)','desc':'','selected':False,'answer':'{{#'+P+'.text#}}','variables':[]}),
    nodey(K,680,420,{'type':'knowledge-retrieval','title':'Knowledge Retrieval','desc':'','selected':False,
      'query_variable_selector':[S,'sys.query'],'dataset_ids':KB,'retrieval_mode':'multiple',
      'multiple_retrieval_config':{'top_k':12,'score_threshold':None,'reranking_enable':False,'reranking_mode':'weighted_score','weights':KR_WEIGHTS}}),
    nodey(L,980,420,{'type':'llm','title':'LLM','desc':'','selected':False,
      'model':{'provider':PROVIDER,'name':AI_MODEL,'mode':'chat','completion_params':PARAMS},
      'prompt_template':[{'id':'sys-1','role':'system','text':system}],
      'context':{'enabled':True,'variable_selector':[K,'result']},
      'memory':{'window':{'enabled':True,'size':10},'query_prompt_template':'{{#sys.query#}}','role_prefix':{'user':'','assistant':''}},
      'vision':{'enabled':False},'variables':[]}),  # ยังไม่รองรับรูปจากลูกค้า (ตัดออกเพื่อให้ติดตั้งเร็ว)
    nodey(B,1280,420,{'type':'code','title':'Build Cards','desc':'สร้างการ์ดจากข้อมูลจริงตามรหัสที่โมเดลเลือก','selected':False,'code_language':'python3','code':BUILD_CODE,
      'variables':[{'variable':'text','value_selector':[L,'text']},{'variable':'result','value_selector':[K,'result']},{'variable':'shown','value_selector':['conversation','shown_codes']},{'variable':'query','value_selector':['sys','query']}],
      'outputs':{'text':{'type':'string','children':None}}}),
    nodey(C,1580,420,{'type':'code','title':'Collect Codes','desc':'จดรหัสที่แสดงเป็นการ์ด','selected':False,'code_language':'python3','code':COLLECT_CODE,
      'variables':[{'variable':'text','value_selector':[B,'text']},{'variable':'shown','value_selector':['conversation','shown_codes']}],
      'outputs':{'shown':{'type':'string','children':None}}}),
    nodey(V,1880,420,{'type':'assigner','title':'Save Shown','desc':'','selected':False,'version':'2',
      'items':[{'variable_selector':['conversation','shown_codes'],'input_type':'variable','operation':'over-write','value':[C,'shown']}]}),
    nodey(A,2180,420,{'type':'answer','title':'Answer','desc':'','selected':False,'answer':'{{#'+B+'.text#}}','variables':[]}),
   ],
   'viewport':{'x':0,'y':0,'zoom':0.6}}}}
class D(yaml.SafeDumper): pass
def sp_(d,s):
    return d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None)
D.add_representer(str,sp_)
out=sys.argv[3] if len(sys.argv)>3 else os.path.join(ROOT,'jong-stit-line-bot.yml')
yaml.dump(dsl,open(out,'w',encoding='utf-8'),Dumper=D,allow_unicode=True,sort_keys=False,width=10000)
print(out,len(system),AI_MODEL,PARAMS)
