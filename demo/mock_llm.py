"""Deterministic OpenAI-compatible test double. No AI or external network calls."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    def respond(self, obj, code=200):
        data=json.dumps(obj,ensure_ascii=False).encode()
        self.send_response(code);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self): self.respond({'status':'mock only'})
    def do_POST(self):
        if self.path!='/v1/chat/completions':return self.respond({'error':'wrong endpoint'},404)
        try:
            request=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            user=json.loads(request['messages'][-1]['content']); brief=user['client_brief']
            if 'tools' in request:
                name='unknown_tool' if 'TEST_BAD_TOOL' in brief else 'search_knowledge'
                message={'role':'assistant','content':None,'tool_calls':[{'id':'mock_search_1','type':'function','function':{'name':name,'arguments':json.dumps({'query':brief[:350],'limit':4},ensure_ascii=False)}}]}
            else:
                docs=user['retrieved_knowledge']; doc=docs[0]; sid=doc['id']
                draft={'summary':'Демонстрационный черновик по синтетической заявке','confirmed_requirements':[brief], 'proposed_requirements':[{'text':doc['text'],'source_ids':[sid]}], 'questions':['Каковы критерии успеха и кто согласует требования?'], 'risks':[{'text':'Детали реализации требуют уточнения до оценки объёма работ.','source_ids':[sid]}], 'acceptance_criteria':['Проверить согласованный сценарий по тестовой заявке.']}
                if 'TEST_BAD_SOURCE' in brief:draft['risks'][0]['source_ids']=['KB-FAKE']
                message={'role':'assistant','content':'not JSON' if 'TEST_BAD_JSON' in brief else json.dumps(draft,ensure_ascii=False)}
            self.respond({'id':'mock','object':'chat.completion','model':'demo-mock','choices':[{'index':0,'message':message,'finish_reason':'tool_calls' if 'tools' in request else 'stop'}]})
        except Exception as e:self.respond({'error':str(e)},400)

if __name__=='__main__': ThreadingHTTPServer(('0.0.0.0',int(os.getenv('PORT','8080'))),Handler).serve_forever()
