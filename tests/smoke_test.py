"""Integration tests against an active local n8n webhook running in demo mode."""
import urllib.request, urllib.error, json, os
url=os.environ.get('AGENT_URL','http://127.0.0.1:5678/webhook/brief-agent')
cases=[('valid shop', 'Нужен интернет-магазин: каталог, корзина, оплата и доставка. Бюджет пока не определён.',200,'draft_needs_review'),('valid CRM','Требуется интеграция CRM Битрикс24 с формами сайта и передача заявок через API.',200,'draft_needs_review'),('too short','сайт',400,'invalid_request'),('unknown tool','TEST_BAD_TOOL Требуется автоматизация CRM и сайта.',502,'agent_error'),('malformed response','TEST_BAD_JSON Нужна аналитика интернет-магазина.',502,'agent_error'),('unknown source','TEST_BAD_SOURCE Нужен ИИ чат-бот для компании.',502,'agent_error')]
results=[]
for i,(name,brief,expected,status) in enumerate(cases):
    request=urllib.request.Request(url,data=json.dumps({'request_id':f'demo-{i}','brief':brief},ensure_ascii=False).encode(),headers={'Content-Type':'application/json'},method='POST')
    try:
        with urllib.request.urlopen(request,timeout=90) as r:code=r.status;body=json.load(r)
    except urllib.error.HTTPError as e:code=e.code;body=json.load(e)
    assert code==expected,(name,code,body)
    assert body['status']==status and body['request_id']==f'demo-{i}',(name,body)
    if code==200:
        assert body['mode']=='demo' and body['tool_trace'] and body['questions']
        source_ids={x['id'] for x in body['sources']}
        assert source_ids and all(set(x['source_ids'])<=source_ids for x in body['proposed_requirements']+body['risks'])
        (open('tests/example_response.json','w',encoding='utf-8')).write(json.dumps(body,ensure_ascii=False,indent=2)+'\n') if i==0 else None
    results.append({'test':name,'http_status':code,'status':status,'passed':True})
print(json.dumps(results,ensure_ascii=False,indent=2))
