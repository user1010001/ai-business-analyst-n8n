// Unit tests for Code nodes. Integration tests run against n8n separately.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const wf = JSON.parse(fs.readFileSync('workflows/brief_agent.json','utf8'));
const run = (name,json,prior={}) => {
  const node=wf.nodes.find(n=>n.name===name);
  return vm.runInNewContext(`(function(){ ${node.parameters.jsCode}\n})()`,{$input:{first:()=>({json})},$:name=>({first:()=>({json:prior[name]})})})[0].json;
};
const makeCall=(query,name='search_knowledge')=>({choices:[{message:{tool_calls:[{id:'one',type:'function',function:{name,arguments:JSON.stringify({query,limit:4})}}]}}]});
const init=run('Input and config',{body:{brief:'Сайт интернет-магазина, каталог товара, корзина и оплата',request_id:'ut1'}});
assert.equal(init.valid,true);assert.equal(init.llm_request.tools[0].function.name,'search_knowledge');
assert.equal(run('Input and config',{body:{brief:'нет'}}).status_code,400);
const pri={'Input and config':init};
const retrieve=run('Search knowledge tool',makeCall('магазин каталог корзина оплата'),pri);
assert.equal(retrieve.valid,true);assert(retrieve.sources.some(x=>x.id==='KB-02'));
assert.equal(run('Search knowledge tool',makeCall('тест','run_shell'),pri).status_code,502);
const final={summary:'Магазин',confirmed_requirements:['Каталог'],proposed_requirements:[{text:'Предлагается проверка оплаты',source_ids:['KB-02']}],questions:['Какой способ доставки?'],risks:[],acceptance_criteria:['Оформляется заказ']};
const resp=d=>({choices:[{message:{content:JSON.stringify(d)}}]});
const r=run('Validate draft',resp(final),{'Search knowledge tool':retrieve});
assert.equal(r.status_code,200);assert.equal(r.response.status,'draft_needs_review');
final.proposed_requirements[0].source_ids=['KB-FAKE'];
assert.equal(run('Validate draft',resp(final),{'Search knowledge tool':retrieve}).status_code,502);
console.log('PASS: input validation, retrieval, tool allowlist, schema, source validation');
