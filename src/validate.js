const input = $('Search knowledge tool').first().json;
const api = $input.first().json;
const fail = reason => [{json:{status_code:502,response:{status:'agent_error',request_id:input.request_id,error:reason}}}];
let content=api.choices?.[0]?.message?.content;
if(typeof content!=='string') return fail('Provider returned no draft');
let d; try {d=JSON.parse(content.replace(/^\s*```(?:json)?\s*/i,'').replace(/\s*```\s*$/,''));}catch{return fail('Draft is not valid JSON');}
const stringOK=x=>typeof x==='string' && x.trim().length>0 && x.length<=2000;
const arrOK=(x,min=0)=>Array.isArray(x)&&x.length>=min&&x.length<=30&&x.every(stringOK);
const allowed=new Set(input.sources.map(s=>s.id));
const citedOK=x=>Array.isArray(x)&&x.length<=30&&x.every(r=>r && stringOK(r.text) && Array.isArray(r.source_ids)&&r.source_ids.length>0&&r.source_ids.length<=5&&r.source_ids.every(id=>allowed.has(id)));
if(!d || !stringOK(d.summary) || !arrOK(d.confirmed_requirements) || !citedOK(d.proposed_requirements) || !arrOK(d.questions,1) || !citedOK(d.risks) || !arrOK(d.acceptance_criteria)) return fail('Draft failed required schema/source validation');
return [{json:{status_code:200,response:{status:'draft_needs_review', request_id:input.request_id, mode:input.config.mode, summary:d.summary, confirmed_requirements:d.confirmed_requirements,proposed_requirements:d.proposed_requirements,questions:d.questions,risks:d.risks,acceptance_criteria:d.acceptance_criteria,sources:input.sources.map(({id,title})=>({id,title})),tool_trace:input.trace,disclaimer:'Черновик. Требует проверки и согласования человеком. Не отправлен клиенту.'}}}];
