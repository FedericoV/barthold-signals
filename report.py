from pathlib import Path
from html import escape
import csv,json,subprocess,tempfile,base64,hashlib,zipfile
note=json.load(open('note.json'))
res=json.load(open('results.json'))
assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()==open('PLAN.sha256').read().split()[0]
def table(rows):
 return '<section><table>'+''.join('<tr>'+''.join(f'<{tag}>{escape(str(v))}</{tag}>' for v in row)+'</tr>' for i,row in enumerate(rows) for tag in ['th' if i==0 else 'td'])+'</table></section>'
def data(path):return base64.b64encode(Path(path).read_bytes()).decode()
def ff(args):
 subprocess.run(['ffmpeg','-y','-loglevel','error','-i','Film.mp4']+args,check=True)
with tempfile.TemporaryDirectory() as tmp:
 path=tmp+'/film.mp4'
 ff(['-ss','16','-frames:v','1','-vf','scale=1280:720','-q:v','2','poster.jpg'])
 ff(['-vf','scale=1280:720','-c:v','libx264','-preset','fast','-crf','23','-c:a','aac','-b:a','128k','-movflags','+faststart',path])
 movie=data(path)
style="""body{background:#f7f7f1;color:#152b39;max-width:830px;margin:60px auto;padding:0 5%;font:17px/1.65 system-ui;font-variant-numeric:tabular-nums}small,summary,a{color:#067466}small{font:bold 13px monospace;letter-spacing:2px}h1,h2{font:normal clamp(40px,6vw,66px)/1.04 Georgia;margin:28px 0}h2{font-size:34px;margin-top:48px}header{font:23px/1.45 Georgia}video{display:block;width:100%;margin:32px 0 8px;border-radius:12px}aside,footer{font-size:14px;color:#466173;margin-bottom:28px}article{background:#072235;color:white;padding:5%;border-radius:15px;margin:28px 0}input{width:100%;accent-color:#67e3cb;margin:24px 0}output{float:right;color:#70f3de}article p{margin:0;color:#cfdee6;font-size:14px}b{font:32px Georgia;color:#77e5cf;display:block}div{display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:14px;margin-bottom:20px}figure{margin:12px 0;display:grid;grid-template-columns:min(38%,185px) 1fr 62px;gap:10px;align-items:center;font-size:14px}i{background:#dce7e3;border-radius:5px}em{display:block;height:14px;background:#00816f;border-radius:5px}figure:nth-child(even) em{background:#466883}table{width:100%;border-collapse:collapse;font-size:14px;text-align:right}td,th{padding:8px;border-bottom:1px solid #d2dcdd}td:first-child,th:first-child{text-align:left}summary{cursor:pointer;padding:13px 0}section{overflow:auto;max-height:440px}th{position:sticky;top:0;background:#e5eee9}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:14px}hr{border:0;border-top:1px solid #cad8d6;margin:38px 0}"""
h='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>{name} · Barthold research notes</title><style>'''+style+'''</style>
<small>RESEARCH NOTES &nbsp; / &nbsp; {name}</small><h1>{headline}</h1><header>{lead}</header>
<video controls playsinline preload="none" poster="data:image/jpeg;base64,POSTER" src="data:video/mp4;base64,MOVIE"></video>
<aside>34 seconds &nbsp; / &nbsp; Stereo &nbsp; / &nbsp; Based on <a href="{url}">{paper}</a></aside>
<p>{context}</p><h2>{chart}</h2><aside>{axis}</aside>'''
h=h.replace(style,'STYLE').format(**note).replace('STYLE',style)
for k,v in note['bars']:
 h+=f'<figure><span>{k}</span><i><em style="width:{100*v/max(a[1] for a in note["bars"])}%"></em></i>{v}</figure>'
h+='''<h2>Change one assumption</h2><article><label for=s>{slider}</label><output id=val></output><input id=s type=range min=0 max="{max}" value="{default}"><div id=readout aria-live=polite></div><p>{extra}</p></article><h2>Model</h2><p>{model}</p><h2>What changes the result?</h2><p>{checks}</p>'''.format(max=len(res['curve'])-1,**note)
h+='<script>const curve='+json.dumps(res['curve'])+', labels='+json.dumps(note['labels'])+''',s=document.querySelector('#s');
function refresh(){
 const [x,...ys]=curve[+s.value];
 document.querySelector('#val').textContent=x;
 document.querySelector('#readout').innerHTML=ys.map((y,i)=>'<span><b>'+y.toLocaleString('en-US')+'</b>'+labels[i]+'</span>').join('');
}
s.oninput=refresh;refresh()</script>'''
for i,(name,rows) in enumerate(res['tables'].items()):
 h+='<details'+(' open' if not i else '')+'><summary>'+name+'</summary>'+table(rows)+'</details>'
h+='''<h2>Interpretation</h2><p>{limit}</p><hr><small>DATA &amp; PROVENANCE</small><p><a href="{url}">{paper}</a><br><a href="{second}">{other}</a></p>'''.format(**note)
for f in sorted(Path('.').glob('*.csv')):
 h+='<details><summary>'+f.name+'</summary>'+table(list(csv.reader(f.open())))+'</details>'
h+='<details><summary>Local analysis plan and checksum</summary><pre>'+escape(open('PLAN.md').read()+open('PLAN.sha256').read())+'</pre></details><footer>Independent AI analysis · December 2026 · Public aggregate data only. No endorsement by the authors implied.</footer></html>'
Path('Report.html').write_text(h.replace('POSTER',data('poster.jpg')).replace('MOVIE',movie))
with zipfile.ZipFile('Reproduction.zip','w',8) as z:
 for ext in ['*.md','*.sha256','*.csv','*.py','*.cpp','*.json']:
  for path in Path('.').glob(ext):z.write(path)
