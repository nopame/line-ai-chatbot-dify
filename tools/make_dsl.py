"""สร้างไฟล์ DSL ของ Chatflow "Jong Stit LINE Bot" สำหรับนำเข้า Dify (สตูดิโอ → นำเข้าแอป)
ใช้: python3 tools/make_dsl.py <KB_สินค้า_ID> <KB_เอกสาร_ID> [ไฟล์ผลลัพธ์]
    ยังไม่มีคลังความรู้ (นำเข้าแอปก่อน แล้วค่อยนำเข้าทับเมื่อมีคลัง): python3 tools/make_dsl.py - -
อ่าน BOT_NAME / BOT_GENDER จาก .env (เว้นว่างใช้ค่าเริ่มต้น) · รวม Docs/ตั้งค่าบอท.md + Docs/system-prompt.txt เป็น SYSTEM
ต้องมี: pip install pyyaml
"""
import yaml, sys, os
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
bot=open(docs+'ตั้งค่าบอท.md',encoding='utf-8').read().splitlines()
# ตัดบรรทัดคำอธิบายสำหรับคน (บรรทัด 2-3 และย่อหน้าในวงเล็บที่อธิบาย .env)
bot=[l for i,l in enumerate(bot) if i not in (1,2) and not l.startswith('(ตั้งค่าที่ไฟล์ `.env`')]
bot='\n'.join(bot).replace('{{BOT_NAME}}',BOT_NAME).replace('{{BOT_GENDER}}',BOT_GENDER)
while '\n\n\n' in bot: bot=bot.replace('\n\n\n','\n\n')
sp=open(docs+'system-prompt.txt',encoding='utf-8').read()
system=bot.rstrip()+'\n\n'+sp.rstrip()+'\n\n<context>\n{{#context#}}\n</context>'
assert '{{BOT' not in system
KB=[x for x in (sys.argv[1],sys.argv[2]) if x and x!='-']
S,K,L,A='1764000000001','1764000000002','1764000000003','1764000000004'
def edge(a,b,ta,tb): return {'id':f'{a}-source-{b}-target','source':a,'sourceHandle':'source','target':b,'targetHandle':'target','type':'custom','zIndex':0,'data':{'sourceType':ta,'targetType':tb,'isInIteration':False,'isInLoop':False}}
def node(i,x,data): return {'id':i,'type':'custom','position':{'x':x,'y':280},'positionAbsolute':{'x':x,'y':280},'width':244,'height':100,'selected':False,'sourcePosition':'right','targetPosition':'left','data':data}
dsl={
 'app':{'name':'Jong Stit LINE Bot','mode':'advanced-chat','icon':'🧵','icon_background':'#E0F2FE','description':'LINE AI chatbot ของ Jong Stit (ตอบจากคลังสินค้าและเอกสาร)','use_icon_as_answer_icon':False},
 'kind':'app','version':'0.3.0',
 'workflow':{
  'conversation_variables':[],'environment_variables':[],
  'features':{'file_upload':{'enabled':False},'opening_statement':'','retriever_resource':{'enabled':False},'sensitive_word_avoidance':{'enabled':False},'speech_to_text':{'enabled':False},'suggested_questions':[],'suggested_questions_after_answer':{'enabled':False},'text_to_speech':{'enabled':False,'language':'','voice':''}},
  'graph':{
   'edges':[edge(S,K,'start','knowledge-retrieval'),edge(K,L,'knowledge-retrieval','llm'),edge(L,A,'llm','answer')],
   'nodes':[
    node(S,80,{'type':'start','title':'Start','desc':'','selected':False,'variables':[
      {'variable':'displayName','label':'displayName','type':'text-input','required':False,'max_length':256,'options':[]},
      {'variable':'image','label':'image','type':'file','required':False,'allowed_file_types':['image'],'allowed_file_upload_methods':['local_file','remote_url'],'allowed_file_extensions':[],'options':[]}]}),
    node(K,380,{'type':'knowledge-retrieval','title':'Knowledge Retrieval','desc':'','selected':False,
      'query_variable_selector':[S,'sys.query'],'dataset_ids':KB,'retrieval_mode':'multiple',
      'multiple_retrieval_config':{'top_k':10,'score_threshold':None,'reranking_enable':False,'reranking_mode':'weighted_score',
        'weights':{'weight_type':'customized','vector_setting':{'vector_weight':0.7,'embedding_provider_name':'langgenius/openai/openai','embedding_model_name':'text-embedding-3-small'},'keyword_setting':{'keyword_weight':0.3}}}}),
    node(L,680,{'type':'llm','title':'LLM','desc':'','selected':False,
      'model':{'provider':'langgenius/openai/openai','name':'gpt-4.1-mini','mode':'chat','completion_params':{'temperature':0.3}},
      'prompt_template':[{'id':'sys-1','role':'system','text':system}],
      'context':{'enabled':True,'variable_selector':[K,'result']},
      'memory':{'window':{'enabled':True,'size':10},'query_prompt_template':'{{#sys.query#}}','role_prefix':{'user':'','assistant':''}},
      'vision':{'enabled':False},'variables':[]}),
    node(A,980,{'type':'answer','title':'Answer','desc':'','selected':False,'answer':'{{#'+L+'.text#}}','variables':[]}),
   ],
   'viewport':{'x':0,'y':0,'zoom':1}}}}
class D(yaml.SafeDumper): pass
def sp_(d,s):
    return d.represent_scalar('tag:yaml.org,2002:str',s,style='|' if '\n' in s else None)
D.add_representer(str,sp_)
out=sys.argv[3] if len(sys.argv)>3 else os.path.join(ROOT,'jong-stit-line-bot.yml')
yaml.dump(dsl,open(out,'w',encoding='utf-8'),Dumper=D,allow_unicode=True,sort_keys=False,width=10000)
print(out,len(system))
