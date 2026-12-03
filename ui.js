'use strict';
const el=id=>document.getElementById(id), out=el('out');
function budgetPreview(){const b=Number(el('budget').value),p=Number(el('pct').value);el('budget_preview').textContent=el('budget').checkValidity()&&el('pct').checkValidity()&&b*p/100>=1?`Practice budget: $${b.toFixed(2)} | Maximum allocation: $${(Math.floor(b*p+1e-7)/100).toFixed(2)}`:'Enter a valid budget and allocation of at least $1.';}
for(const id of ['budget','pct'])el(id).addEventListener('input',budgetPreview);
document.querySelectorAll('[data-budget]').forEach(b=>b.addEventListener('click',()=>{el('budget').value=b.dataset.budget;budgetPreview();}));budgetPreview();
el('clear').addEventListener('click',()=>{el('key').value='';el('secret').value='';el('interface_status').textContent='Credentials cleared. Your last report is preserved.'});
const freeActions=['demo','guardian_demo','protector_demo','discovery_demo','valve_demo','evolution_demo','loss_demo','masters_demo','ensemble_demo','all_results_demo','reverse_demo','universal_demo','quantum_fibonacci_demo','quantum_calculus_demo','quantum_forecast_demo','tesla_demo','directional_demo','knowledge_demo','ai_review'];
function keyProblem(){const k=el('key').value.trim(),s=el('secret').value.trim();if(!k)return 'Paste your Paper API Key ID in box 1.';if(!k.startsWith('PK'))return 'Box 1 must start with PK. Select Paper Trading in Alpaca.';if(!/^[A-Za-z0-9]{8,128}$/.test(k))return 'Box 1 contains an incomplete or invalid key.';if(!s)return 'Paste the matching Secret Key in box 2.';if(!/^[A-Za-z0-9]{8,128}$/.test(s))return 'Box 2 contains an incomplete or invalid secret.';return '';}
function updateKeys(){el('key_check').textContent=keyProblem()||'Both keys look correctly formatted. Press Test my Alpaca connection to verify.';el('connection_state').textContent='Not verified for these keys.';}
for(const id of ['key','secret'])el(id).addEventListener('input',updateKeys);el('clear').addEventListener('click',updateKeys);updateKeys();
let uncertain=false, busy=false;
function processSummary(action,status,detail){return '\n\n--- SIMPLE PROCESS SUMMARY ---\nProcess: '+action+'\nStatus: '+status+'\n'+detail+'\nNext: '+(status==='COMPLETED'?'Read the results above; save them if useful.':'Follow the guidance above before trying again.');}
function simulatedDollars(action,j,budget){
 const m=n=>Math.abs(n)>0&&Math.abs(n)<.005?'$'+Math.abs(n).toFixed(6):Math.abs(n).toLocaleString('en-US',{style:'currency',currency:'USD'});
 const pair=(label,w,l)=>label+'\nSimulated wins: '+m(w)+'\nSimulated losses: '+m(l)+'\nNet: '+(w-l<0?'-':'')+m(w-l);
 const valid=(...x)=>x.every(v=>typeof v==='number'&&Number.isFinite(v));
 if(!j)return '';
 if(action==='knowledge_demo'||action==='knowledge_history'||action==='historical_v34'){
 const rows=j.rows||[j];return rows.map(r=>{const f=r.final;return pair((r.market||'Historical test')+' — daily equity changes, fees included',f.gross_gains,f.gross_losses)+'\nExperimental ending: '+m(f.ending)+'\nSelected practice balance: '+m(r.selected_ending);}).join('\n\n');}
 if(action==='reverse_demo')return pair('Average per independent market',j.final.gross_gains/j.cases,j.final.gross_losses/j.cases);
 if(action==='all_results_demo')return pair('Total across independent experiments (not one account)',j.gross_wins,j.gross_losses);
 if(action==='universal_demo'&&j.combined&&valid(j.combined.gross_gains,j.combined.gross_losses))return pair('Combined independent market outcomes',j.combined.gross_gains,j.combined.gross_losses);
 if(valid(j.ending_equity)) {const n=j.ending_equity-budget;return pair('Net outcome only (not gross trade totals)',Math.max(0,n),Math.max(0,-n));}
 const f=j.final||j.combined||j.fibonacci||j.calculus||j.protected;
 if(f){const pct=f.mean_return_pct??f.mean;if(valid(pct)){const n=budget*pct/100;return pair('Average net outcome only (gross wins/losses unavailable)',Math.max(0,n),Math.max(0,-n));}}
 return 'Separate simulated dollar wins and losses are not available for this operation.';
}
async function run(action,button){
 if(busy){el("interface_status").textContent="A test is already running. Please wait.";return;}
 const local=document.createElement("pre"); document.querySelectorAll(".local-result").forEach(x=>x.remove()); local.className="local-result";local.setAttribute("role","status");button.insertAdjacentElement("afterend",local);local.textContent="Working…";
 let outcome="NOT COMPLETED", dollarSummary="";
 const trade=['buy','sell'].includes(action), budget=Number(el('budget').value), pct=Number(el('pct').value), symbol=el('symbol').value.trim().toUpperCase();
 if(action!=='account'&&(!el('budget').checkValidity()||!el('pct').checkValidity()||budget*pct/100<1)){local.textContent='Choose a valid starting amount and allocation of at least $1 in the budget section.'+processSummary(action,'BLOCKED','No test started.');el('budget').focus();return;}
 if(!freeActions.includes(action)&&keyProblem()){local.textContent=keyProblem()+processSummary(action,"BLOCKED","No request sent.");el('connection_state').textContent=keyProblem();el('connect').scrollIntoView();el(keyProblem().includes('box 2')||keyProblem().includes('Box 2')?'secret':'key').focus();return;}
 if(trade&&uncertain){local.textContent=out.textContent='Check broker order history before reloading or submitting another order.'+processSummary(action,"BLOCKED","Previous order outcome uncertain.");return;}
 if(trade&&!confirm(`${action.toUpperCase()} ${symbol} (paper only). Buy allocation $${(budget*pct/100).toFixed(2)}. Sell uses eligible full position. Continue?`)){local.textContent="Cancelled."+processSummary(action,"CANCELLED","No order sent.");return;}
 busy=true;button.disabled=true;button.setAttribute('aria-busy','true');el('interface_status').textContent='Running: '+button.textContent;out.textContent='Working…';
 const controller=new AbortController(); const timer=setTimeout(()=>controller.abort(),300000);
 try{const d={action,budget:action==='account'?5:budget,pct:action==='account'?100:pct,symbol,confirmed:trade};if(action==='masters_demo'&&button.dataset.strategy!==undefined)d.strategy=Number(button.dataset.strategy);if(action==='ai_review'){d.provider=el('provider').value;d.ai_key=el('ai_key').value.trim();d.consent=el('ai_consent').checked;}if(!['demo','guardian_demo','protector_demo','discovery_demo','valve_demo','evolution_demo','loss_demo','masters_demo','ensemble_demo','all_results_demo','reverse_demo','universal_demo','quantum_fibonacci_demo','quantum_calculus_demo','quantum_forecast_demo','tesla_demo','directional_demo','knowledge_demo','ai_review'].includes(action)){d.key=el('key').value.trim();d.secret=el('secret').value.trim();}if(trade)d.order_token=crypto.randomUUID();
 const r=await fetch('/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d),cache:'no-store',signal:controller.signal});const j=await r.json(); outcome="FAILED";el("raw").textContent=JSON.stringify(j,null,2);out.textContent=r.ok?friendly(action,j.result,budget,symbol):friendlyError(j.error||String(r.status));outcome=r.ok?'COMPLETED':'FAILED';if(r.ok&&(action.endsWith("_demo")||action==="demo"||action==="knowledge_history"||action==="historical_v34"))dollarSummary=simulatedDollars(action,j.result,budget);if(action==='account')el('connection_state').textContent=r.ok?'CONNECTED — paper account verified. No order placed.':'NOT CONNECTED — '+out.textContent;if(trade&&!r.ok)uncertain=true;
 }catch(e){out.textContent='Request failed: '+(e.name==='AbortError'?'Server timed out.': 'Cannot read server response. Keep START.bat open.')+(trade?' Check broker order history before retrying.':'');if(action==='account')el('connection_state').textContent=out.textContent;if(trade)uncertain=true;}finally{clearTimeout(timer);out.textContent+=processSummary(button.textContent.trim(),outcome,freeActions.includes(action)?'No brokerage order was placed. Practice results are not real earnings.':'Broker operation: review the response above; submission does not mean execution.');if(dollarSummary)out.textContent+="\n\n--- SIMULATED DOLLAR RESULTS ---\n"+dollarSummary+"\nReal money used: NO";local.textContent=out.textContent;local.tabIndex=-1;local.focus();const help=document.createElement("p");help.className="local-result";help.innerHTML='Next: <a href="#results">Read or save results</a> · <a href="#help_center">Fix errors / get help</a> · <a href="#keys">Get paper keys</a> · <a href="https://status.alpaca.markets/" target="_blank" rel="noopener noreferrer">Broker status</a> · <a href="https://alpaca.markets/support" target="_blank" rel="noopener noreferrer">Alpaca support</a>';local.insertAdjacentElement("afterend",help);busy=false;button.disabled=false;button.removeAttribute("aria-busy");el("interface_status").textContent=outcome+". Read the process summary.";document.dispatchEvent(new CustomEvent("hunter-result",{detail:{action,text:out.textContent,budget,pct}}));}
}
document.querySelectorAll('[data-op]').forEach(b=>b.addEventListener('click',()=>run(b.dataset.op,b)));

el('show').addEventListener('click',()=>{for(const id of ['key','secret'])el(id).type=el(id).type==='password'?'text':'password';});
const reportHistory=[];
const reportStatus=el('report_status');
document.addEventListener('hunter-result',e=>{
 const {action,text,budget,pct}=e.detail;
 // AI responses can contain arbitrary sensitive content; omit them from exports.
 const safe=action==='ai_review'?'Optional AI review omitted for privacy.':text;
 let cleaned=safe;
 for(const id of ['key','secret','ai_key']){const v=el(id).value.trim();if(v)cleaned=cleaned.split(v).join('[REDACTED]');}
 reportHistory.push(new Date().toLocaleString()+' | '+action+'\nPractice budget: $'+Number(budget).toFixed(2)+' | Allocation: '+pct+'%\n'+cleaned);
 reportStatus.textContent=reportHistory.length+' result(s) ready to save.';
});
function reportText(all){return 'QUANTUM STOCK HUNTER V38 — PAPER TRADING REPORT\n'+(all?reportHistory:reportHistory.slice(-1)).join('\n\n--------------------\n\n')+'\n';}
async function saveReport(all){
 if(!reportHistory.length){reportStatus.textContent='Run a practice test first. No report has been created.';return;}
 const content=reportText(all), name='Quantum_Hunter_'+(all?'History':'Report')+'_'+new Date().toISOString().replace(/[:.]/g,'-')+'.txt';
 if(window.showSaveFilePicker){try{const handle=await window.showSaveFilePicker({suggestedName:name,types:[{description:'Text file',accept:{'text/plain':['.txt']}}]});const writer=await handle.createWritable();await writer.write(content);await writer.close();reportStatus.textContent='Saved successfully: '+handle.name;return;}catch(e){if(e.name==='AbortError'){reportStatus.textContent='Save cancelled. Your results are still available.';return;}}}
 const a=document.createElement('a'),url=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));a.href=url;a.download=name;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);reportStatus.textContent='Download requested. Check your browser Downloads (Ctrl+J).';
}
el('save').addEventListener('click',()=>saveReport(false));
el('save_all').addEventListener('click',()=>saveReport(true));


el("interface_status").textContent="Ready! Start with either free practice button.";

// Guided help: never reads or transmits credentials.
const guide=el('guide_dialog');
const keySteps=[
 ['1. Sign in to Alpaca','Open the dashboard below. Sign in to your existing account, or create one if necessary. Keep this program open.','https://app.alpaca.markets/account/login'],
 ['2. Select Paper Trading','In Alpaca select Paper Trading, not Live Trading. Find the API Keys panel.','https://app.alpaca.markets/account/login'],
 ['3. Generate or view keys','If you do not have a matching pair, select Generate New Keys or Regenerate if offered. Regenerating may invalidate old keys. Copy both privately.','https://docs.alpaca.markets/us/docs/getting-started-with-trading-api'],
 ['4. Paste your keys','Return to this tab. Paste the Paper Key ID (PK...) in box 1 and its matching Secret Key in box 2. Never share either key. Then press Test my Alpaca connection.','']
];
let guideSteps=[],guideIndex=0,guideFinish=null;
function renderGuide(){const [title,body,url]=guideSteps[guideIndex];el('guide_title').textContent=title;el('guide_text').textContent=body;const a=el('guide_link');a.hidden=!url;if(url)a.href=url;else a.removeAttribute('href');el('guide_back').disabled=guideIndex===0;el('guide_next').textContent=guideIndex+1<guideSteps.length?'Next step':'Done';}
function openGuide(steps,finish=null){guideSteps=steps;guideIndex=0;guideFinish=finish;renderGuide();if(!guide.open)guide.showModal();}
el('guide_next').addEventListener('click',()=>{if(++guideIndex<guideSteps.length)renderGuide();else{guide.close();if(guideFinish)guideFinish();}});
el('guide_close').addEventListener('click',()=>guide.close());
function keyGuide(){openGuide(keySteps,()=>{el('connect').scrollIntoView();el('key').focus();});}
el('get_keys_now').addEventListener('click',keyGuide);
document.querySelectorAll('a[href="#keys"]').forEach(a=>a.addEventListener('click',e=>{e.preventDefault();el('keys').scrollIntoView();keyGuide();}));
// External links retain their original destination, with an optional guided launch.
// External links use native browser navigation, without popup interception.
// Offer help before broker actions with missing keys, without changing order confirmation.
document.addEventListener('click',e=>{const b=e.target.closest('[data-op]');if(!b||freeActions.includes(b.dataset.op)||!keyProblem())return;e.preventDefault();e.stopImmediatePropagation();el("interface_status").textContent="BLOCKED: Paper keys needed. No request sent.";out.textContent=keyProblem()+processSummary(b.textContent.trim(),"BLOCKED","No request sent.");keyGuide();},true);
// Add contextual help beside every existing action button.
document.querySelectorAll('[data-op]').forEach(b=>{const h=document.createElement('button');h.type='button';h.className='guide-help';h.textContent='? How to use this';h.addEventListener('click',()=>{const next=b.nextElementSibling;const detail=next&&next.classList.contains('stephelp')?next.textContent.trim():'';openGuide([[b.textContent.trim(),detail||(freeActions.includes(b.dataset.op)?'Choose your practice budget, run the test, wait for results, then read or save the report. No Alpaca keys are needed.':'Connect your Alpaca paper account first. Review the action and results carefully. Paper orders require confirmation.'),'']]);});b.insertAdjacentElement('beforebegin',h);});

el('live_open').addEventListener('click',()=>{if(!el('live_ack').checked){el('live_status').textContent='Read and acknowledge the warning first.';return;}if(!confirm('REAL MONEY: You may lose your entire investment. Open Alpaca for manual trading?'))return;window.open('https://app.alpaca.markets/','_blank','noopener,noreferrer');el('live_ack').checked=false;el('live_status').textContent='Dashboard requested. No order was sent.';});

el('guide_back').addEventListener('click',()=>{if(guideIndex>0){guideIndex--;renderGuide();}});
el('start_guide').addEventListener('click',()=>openGuide([
 ['Welcome','Start with free practice. Your starting amount is simulated, not a deposit. No keys are needed.',''],
 ['Choose money','Enter $5 or another amount in the budget section. Allocation must equal at least $1.',''],
 ['Run a test','Choose Find and Combine the Best Strategies Automatically. Wait for the results. No profits are guaranteed.',''],
 ['Save your results','Use Save all results to keep a single text report. Check Downloads if needed.',''],
 ['Optional paper account','To connect Alpaca, sign in and select Paper Trading. Never share your keys.','https://app.alpaca.markets/account/login']
],()=>el('budget').focus()));
el('link_check').addEventListener('click',()=>{const links=[...document.querySelectorAll('a[href]')];const internal=links.filter(a=>a.getAttribute('href').startsWith('#'));const missing=internal.filter(a=>!el(a.getAttribute('href').slice(1)));const external=new Set(links.filter(a=>a.protocol==='https:').map(a=>a.href));el('link_results').textContent=`Internal links: ${internal.length}; missing: ${missing.length}\nExternal HTTPS destinations: ${external.size}. Browser security prevents reliable remote status checks here. Open each link directly or run CHECK_LINKS.bat.\n${missing.map(a=>a.getAttribute('href')).join('\n')}`;});
for(const id of ['key','secret','budget','pct','symbol']){const field=el(id);const b=document.createElement('button');b.type='button';b.className='guide-help';b.textContent='? Help';b.addEventListener('click',()=>{if(id==='key'||id==='secret')keyGuide();else openGuide([[id==='symbol'?'Stock symbol':'Practice money',id==='symbol'?'Enter a ticker such as SPY. Synthetic tests may not use this ticker.':'Enter a number without currency signs. Allocation must equal at least $1. This does not deposit money.','']]);});field.insertAdjacentElement('afterend',b);}
document.addEventListener('hunter-result',e=>{if(/^(Request failed|Error|NOT CONNECTED)/i.test(e.detail.text)){openGuide([['Troubleshooting','Keep START.bat open. Check your internet connection and paper credentials. If an order may have been submitted, check broker order history before retrying.','https://status.alpaca.markets/']]);}});

el("history_help_v34").addEventListener("click",()=>alert("1. Choose a stock and practice money. 2. Connect Alpaca paper keys. 3. Run historical testing. 4. Read the final decision and save your report. No orders are placed."));
// V38 isolated read-only controls. No live credentials enter legacy order code.
for(const action of ['risk_demo','risk_market','live_snapshot'])el(action+'38').addEventListener('click',async()=>{
 if(busy){el('interface_status').textContent='Another process is running.';return;}
 const b=el(action+'38'),budget=Number(el('budget').value),pct=Number(el('pct').value);let status='FAILED',message='';busy=true;b.disabled=true;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),45000);
 try{
 const d={action,budget:action==='live_snapshot'?5:budget,pct:action==='live_snapshot'?100:pct,symbol:el('symbol').value.trim().toUpperCase(),spread:Number(el('spread38').value),slippage:Number(el('slippage38').value),fee:Number(el('fee38').value)};
 if(action==='risk_market'){if(keyProblem())throw Error(keyProblem());d.key=el('key').value.trim();d.secret=el('secret').value.trim();}
 if(action==='live_snapshot'){if(!el('consent38').checked)throw Error('Check the consent box first.');d.consent=true;d.live_key=el('live_key38').value.trim();d.live_secret=el('live_secret38').value.trim();}
 const r=await fetch('/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d),cache:'no-store',signal:controller.signal});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');const x=j.result,m=n=>'$'+Number(n).toFixed(4);
 message=action==='live_snapshot'?`ACTUAL ACCOUNT — READ ONLY\nCash: ${m(x.cash)}\nEquity: ${m(x.equity)}\nUnrealized wins: ${m(x.unrealized_wins)}\nUnrealized losses: ${m(x.unrealized_losses)}\nOpen positions: ${x.positions}\nBroker blocked: ${x.blocked}`:`${x.mode}\nStarting money: ${m(x.start)}\nHypothetical exposure: ${m(x.exposure)}\nEstimated expenses: ${m(x.estimated_round_trip_cost)}\nSimulated wins (+5% scenario): ${m(x.simulated_wins)}\nSimulated losses (-5% scenario): ${m(x.simulated_losses)}\nNet upside: ${m(x.up_net)}\nEnding if up: ${m(x.up_ending)}\nEnding if down: ${m(x.down_ending)}\nRisk warning: ${x.blocked?'YES':'No threshold triggered'}`;message+='\n'+x.note;status='COMPLETED';
 }catch(e){message=e.message;}finally{clearTimeout(timer);busy=false;b.disabled=false;out.textContent=message+processSummary(b.textContent,status,'No orders sent. No real money spent.');el('raw').textContent='';el('interface_status').textContent=status;document.dispatchEvent(new CustomEvent('hunter-result',{detail:{action,text:action==='live_snapshot'?'Live account snapshot omitted from saved reports for privacy. '+status:out.textContent,budget,pct}}));el('results').scrollIntoView();}
});
el('clear38').addEventListener('click',()=>{el('live_key38').value='';el('live_secret38').value='';el('consent38').checked=false;out.textContent='Live credentials cleared. No orders sent.';});
el('help38').addEventListener('click',()=>openGuide([['Choose a mode','Free simulation requires no keys. Real market practice uses paper keys and historical daily prices. Live awareness uses separate live credentials and reads balances only.',''],['Read the results','Dollar scenarios are hypothetical, not forecasts. Live wins and losses are unrealized open-position values. No live orders are supported.','']]));
// V39 research only; shares the existing busy guard and report history.
for(const action of ['galactic_demo','galactic_history'])el(action+'39').addEventListener('click',async()=>{
 if(busy){el('interface_status').textContent='Another process is running.';return;}
 const b=el(action+'39'),budget=Number(el('budget').value),pct=Number(el('pct').value);let status='FAILED',message='';busy=true;b.disabled=true;
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),120000);
 try{
 if(!el('donation39').checkValidity())throw Error('Enter a contribution percentage from 0 to 100.');
 const d={action,budget,pct,symbol:el('symbol').value.trim().toUpperCase(),donation:Number(el('donation39').value),spread:Number(el('spread38').value),slippage:Number(el('slippage38').value),fee:Number(el('fee38').value)};
 if(action==='galactic_history'){if(keyProblem())throw Error(keyProblem());d.key=el('key').value.trim();d.secret=el('secret').value.trim();}
 const r=await fetch('/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d),cache:'no-store',signal:controller.signal});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');const x=j.result,m=n=>'$'+Number(n).toFixed(4);
 message=(x.rows||[x]).map(y=>`${y.market||'Historical test'}\nStarting money: ${m(y.start)}\nSimulated wins: ${m(y.final.gross_gains)}\nSimulated losses: ${m(y.final.gross_losses)}\nNet: ${m(y.final.net)}\nExpenses included: ${m(y.final.fees)}\nExperimental ending: ${m(y.final.ending)}\nSelected practice balance: ${m(y.selected_ending)}\nCandidate: ${y.candidate}\nConfigurations tested: ${y.configurations}\nPassed selection: ${y.eligible}\nDecision: ${y.decision}\nHypothetical contribution: ${m(y.contribution)}\nAfter contribution: ${m(y.after_contribution)}\n${y.note}`).join('\n\n');status='COMPLETED';el('raw').textContent=JSON.stringify(x,null,2);
 }catch(e){message=e.message;el('raw').textContent='';}finally{clearTimeout(timer);busy=false;b.disabled=false;out.textContent=message+processSummary(b.textContent,status,'No orders or donations sent. No real money spent.');el('interface_status').textContent=status;document.dispatchEvent(new CustomEvent('hunter-result',{detail:{action,text:out.textContent,budget,pct}}));el('results').scrollIntoView();}
});
el('help39').addEventListener('click',()=>openGuide([['Choose practice money','Set your budget and charity percentage. Free tests use invented prices; historical tests need paper keys.',''],['Read the summary','Experimental wins and losses include costs. Rejected strategies retain practice cash. Contributions are hypothetical only.','']]));
for(const action of ['micro_demo','micro_history'])el(action+'40').addEventListener('click',async()=>{
 if(busy){el('interface_status').textContent='Another process is running.';return;}
 busy=true;const b=el(action+'40');b.disabled=true;let status='FAILED',message='';const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),120000);
 try{const d={action,budget:5,pct:100,spread:Number(el('spread38').value),slippage:Number(el('slippage38').value),fee:Number(el('fee38').value),symbol:el('symbol').value.trim().toUpperCase()};if(action==='micro_history'){if(keyProblem())throw Error(keyProblem());d.key=el('key').value.trim();d.secret=el('secret').value.trim();}const r=await fetch('/action',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(d),signal:controller.signal});const j=await r.json();if(!r.ok)throw Error(j.error||'Request failed');const x=j.result,m=n=>'$'+Number(n).toFixed(6);message=(x.retained===undefined?'':`Strategies retained: ${x.retained}\nStrategies removed: ${x.removed}\n\n`)+(x.rows||[x]).map(y=>`${y.market||'Historical test'}\nStarted: ${m(y.start)}\nSimulated wins: ${m(y.wins)}\nSimulated losses: ${m(y.losses)}\nNet: ${m(y.net)}\nExpenses included: ${m(y.costs)}\nExperimental ending: ${m(y.ending)}\nSelected practice balance: ${m(y.selected)}\n${y.decision}`).join('\n\n');status='COMPLETED';el('raw').textContent=JSON.stringify(x,null,2);}catch(e){message=e.message;el('raw').textContent='';}finally{clearTimeout(timer);busy=false;b.disabled=false;out.textContent=message+processSummary(b.textContent,status,'No real money spent. No orders sent.');el('interface_status').textContent=status;document.dispatchEvent(new CustomEvent('hunter-result',{detail:{action,text:out.textContent,budget:5,pct:100}}));el('results').scrollIntoView();}
});

// V41: remove retired strategy controls, including their generated help buttons.
for(const b of document.querySelectorAll('[data-op]')){if(!['account','positions','sell'].includes(b.dataset.op)){const h=b.previousElementSibling;if(h&&h.classList.contains('guide-help'))h.remove();b.remove();}}
for(const id of ['galactic_demo39','galactic_history39','help39']){const b=el(id);if(b)b.remove();}