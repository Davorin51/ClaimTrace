"""Build a self-contained, two-stage review exercise from the holdout."""
import csv
import json
from pathlib import Path

root = Path(__file__).parent / 'reports'


def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))


claims, runs, trials = map(read, ['holdout.csv','runs.csv','trials.csv'])
samples = []
for k in ['selection','clean','universal','peak','budget','missing','split']:
    c = next(r for r in claims if r['injected']==k and
             (k!='universal' or r['study']=='1943'))
    study = c['study']
    samples.append([c, [r for r in runs if r['study']==study],
                    [r for r in trials if r['study']==study]])

html = """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ClaimTrace | Review lab</title>
<style>
body{font:16px/1.5 system-ui;background:#f3f5f4;color:#142e38;margin:0}
main{max-width:780px;margin:auto;padding:24px}header{font-weight:750;color:#006e65;letter-spacing:2px}
h1{font-size:clamp(22px,4vw,32px);line-height:1.2}
section{background:white;border:1px solid #d5dfde;border-radius:12px;padding:16px;margin:16px 0;overflow:auto}
button{background:#075e58;color:white;border:0;padding:12px 16px;border-radius:7px;cursor:pointer;font-weight:bold;margin:4px}
button:disabled{opacity:.5}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
td,th{padding:5px;border-bottom:1px solid #dde6e4;text-align:left}small{color:#416068}
#feedback{border-left:5px solid #c17e39;padding-left:14px}
</style><main><header>CLAIMTRACE / REVIEW LAB</header><p id="progress"></p>
<h1 id="claim"></h1><small>Synthetic study · Match seeds, split IDs and epochs. Check the mean to two decimals. Only validation data may guide selection.</small>
<section id="evidence"></section><button id="inspect">Inspect selection log</button>
<section id="log" hidden></section>
<p>Would you accept the claim as documented?</p>
<button id="accept">Accept</button><button id="revise">Request changes</button>
<p id="feedback" aria-live="polite"></p><button id="next" hidden>Next study →</button>
</main><script>
const data=DATASET, el=id=>document.getElementById(id);
let index=0, score=0, seen=false;
const reasons={selection:'The highest of six test-set gains was selected. Request an untouched evaluation.',
clean:'The paired mean, scope and validation-based selection agree with the record.',
universal:'One negative paired difference refutes improvement on every seed.',
peak:'The reported gain subtracts a baseline mean from a candidate maximum. Use paired means.',
budget:'Training epochs differ within a pair. Match the budget or narrow the comparison.',
missing:'A candidate run is missing. Request the missing result and the exclusion policy.',
split:'A pair uses different split IDs. Re-evaluate on matching partitions.'};
function table(head,rows){return '<table><tr>'+head.map(x=>'<th>'+x+'</th>').join('')+'</tr>'+
rows.map(r=>'<tr>'+r.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</table>'}
function show(){
let [c,r,t]=data[index];seen=false;
el('progress').textContent='Case '+(index+1)+' / 7  ·  Study '+c.study+'  ·  Correct '+score;
el('claim').textContent=c.claim;
let fmt=a=>a?Number(a.accuracy).toFixed(5)+' / '+a.split_hash+' / '+a.epochs:'Missing';
el('evidence').innerHTML=table(['Seed','Base % / split / epochs','New % / split / epochs'],
r.filter(a=>a.arm=='base').map(a=>[a.seed,fmt(a),fmt(r.find(b=>b.arm=='new'&&a.seed==b.seed))]));
el('log').innerHTML=table(['Variant','Source','Gain (pp)','Selected'],t.map(a=>[a.variant,a.metric_source,Number(a.gain).toFixed(4),a.selected]));
el('next').hidden=el('log').hidden=true;el('feedback').textContent='';
for(let b of ['accept','revise','inspect'])el(b).disabled=false;
}
el('inspect').onclick=()=>{seen=true;el('log').hidden=false};
function answer(yes){
if(!seen){el('feedback').textContent='Inspect the selection log before deciding.';return}
let k=data[index][0].injected, ok=yes==(k=='clean');score+=Number(ok);
el('feedback').textContent=(ok?'Correct. ':'Review again. ')+reasons[k]+' Score '+score+'/'+(index+1);
for(let b of ['accept','revise','inspect'])el(b).disabled=true;
el('next').hidden=false;el('next').textContent=index==6?'Restart':'Next study →'}
el('accept').onclick=()=>answer(true);el('revise').onclick=()=>answer(false);
el('next').onclick=()=>{index=(index+1)%7;if(!index)score=0;show()};show()
</script></html>"""
(root/'ReviewLab.html').write_text(html.replace('DATASET',json.dumps(samples)))
