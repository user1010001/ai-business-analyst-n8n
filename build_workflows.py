import json,uuid,pathlib
root=pathlib.Path(__file__).parent
src=root/'src'
def ident(name):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ai-ba/'+name))
def node(name,typ,version,position,params,**extra):return dict(parameters=params,id=ident(name),name=name,type=typ,typeVersion=version,position=position,**extra)
def code(name,file,pos):
    s=(src/file).read_text(); s=s.replace('__KNOWLEDGE_JSON__',json.dumps(json.loads((src/'knowledge.json').read_text()),ensure_ascii=False))
    return node(name,'n8n-nodes-base.code',2,pos,{'jsCode':s})
def decision(name,pos):return node(name,'n8n-nodes-base.if',2.2,pos,{'conditions':{'options':{'caseSensitive':True,'leftValue':'','typeValidation':'strict','version':2},'conditions':[{'id':ident(name+'-cond'),'leftValue':'={{ $json.valid }}','rightValue':'','operator':{'type':'boolean','operation':'true','singleValue':True}}],'combinator':'and'},'options':{}})
def llm(name,pos):return node(name,'n8n-nodes-base.httpRequest',4.2,pos,{'method':'POST','url':'={{ $json.config.endpoint }}','sendBody':True,'specifyBody':'json','jsonBody':'={{ JSON.stringify($json.llm_request) }}','options':{'timeout':60000}},onError='continueRegularOutput')
workflow={'name':'AI Business Analyst | Draft specification','nodes':[
 node('Client brief webhook','n8n-nodes-base.webhook',2,[0,0],{'httpMethod':'POST','path':'brief-agent','responseMode':'responseNode','options':{}},webhookId=ident('webhook')),
 code('Input and config','input.js',[240,0]),decision('Valid brief?',[480,0]),
 llm('LLM chooses search',[720,-120]),code('Search knowledge tool','retrieve.js',[960,-120]),decision('Valid tool response?',[1200,-120]),
 llm('LLM drafts specification',[1440,-240]),code('Validate draft','validate.js',[1680,-240]),
 node('Return JSON','n8n-nodes-base.respondToWebhook',1.4,[1920,20],{'respondWith':'json','responseBody':'={{ $json.response }}','options':{'responseCode':'={{ $json.status_code }}'}})
 ],'connections':{},'settings':{'executionOrder':'v1'},'active':False,'pinData':{}}
def connect(a,b):return {'node':b,'type':'main','index':0}
for a,b in [('Client brief webhook','Input and config'),('Input and config','Valid brief?'),('LLM chooses search','Search knowledge tool'),('Search knowledge tool','Valid tool response?'),('LLM drafts specification','Validate draft'),('Validate draft','Return JSON')]:workflow['connections'][a]={'main':[[connect(a,b)]]}
workflow['connections']['Valid brief?']={'main':[[connect('','LLM chooses search')],[connect('','Return JSON')]]}
workflow['connections']['Valid tool response?']={'main':[[connect('','LLM drafts specification')],[connect('','Return JSON')]]}
(root/'workflows'/'brief_agent.json').write_text(json.dumps(workflow,ensure_ascii=False,indent=2)+'\n')
