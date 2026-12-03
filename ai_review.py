"""Optional external review of synthetic results only; no brokerage data."""
import json, urllib.request, urllib.error
PROVIDERS={'openai':('https://api.openai.com/v1/chat/completions','gpt-4.1-mini'),'gemini':('https://generativelanguage.googleapis.com/v1beta/openai/chat/completions','gemini-2.5-flash'),'deepseek':('https://api.deepseek.com/chat/completions','deepseek-chat')}
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def review(provider,key,summary):
    if provider not in PROVIDERS or not isinstance(key,str) or not 8<=len(key)<=512 or any(ord(c)<33 or ord(c)>126 for c in key): raise ValueError('Select provider and enter its API key.')
    url,model=PROVIDERS[provider]
    body={'model':model,'messages':[{'role':'system','content':'Review this synthetic paper trading experiment. Explain limitations, failure modes and further tests. No investment recommendations or orders.'},{'role':'user','content':json.dumps(summary)}],'max_tokens':600}
    req=urllib.request.Request(url,data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(NoRedirect()).open(req,timeout=20) as r: result=json.loads(r.read(200000))
        return {'provider':provider,'review':str(result['choices'][0]['message']['content'])[:12000],'note':'External AI output may be incorrect. No order authority.'}
    except Exception: raise ValueError('AI review failed. Check provider key, model availability, billing and internet.') from None