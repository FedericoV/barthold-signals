from pathlib import Path
import json,csv,html,hashlib,zipfile
esc=html.escape
assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()==Path('PLAN.sha256').read_text().split()[0]
D=json.load(open('results.json'))
def read(f):return list(csv.reader(open(f+'.csv')))
def val(x,n):
 if type(x)==float:return f'{x:,.{n}f}'
 return esc(str(x))
def table(header,rows,n=2):
 return '<section><table><thead><tr>'+''.join('<th>'+esc(k)+'</th>' for k in header.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+val(c,n)+'</td>' for c in row)+'</tr>' for row in rows)+'</tbody></table></section>'
def detail(title,body):return '<details><summary>'+title+'</summary>'+body+'</details>'
def plot(rows,axis,ref=0):
 vals=[v for _,x,l,h in rows for v in (l,h,x)]+[ref]
 lo,hi=min(vals),max(vals)
 def px(v):return 6+88*(v-lo)/(hi-lo)
 out='<figure><aside>'+axis+'</aside>'
 for name,x,l,h in rows:
  out+=f'<div class="row"><span>{esc(name)}</span><div class="track"><i style="left:{px(ref)}%"></i><em style="left:{px(l)}%;width:{px(h)-px(l)}%"></em><strong style="left:{px(x)}%"></strong></div><span>{x:.2f}</span></div>'
 return out+f'<div class="row"><span></span><div class="axis"><span>{lo:.2f}</span><span>{hi:.2f}</span></div></div></figure>'
def slider(title,rows,labels,index,caption):
 return f'''<article><label for="w">{title}</label><output id="num"></output><input id="w" type="range" min="0" max="{len(rows)-1}" value="{index}"><div id="result" aria-live="polite"></div><p>{caption}</p></article><script>
const rows={json.dumps(rows)},labels={json.dumps(labels)},w=document.querySelector('#w');
function update(){{let [x,...y]=rows[w.value];document.querySelector('#num').textContent=x;document.querySelector('#result').innerHTML=y.map((v,i)=>'<span>'+labels[i]+'<b>'+v+'</b></span>').join('')}}
w.oninput=update;update()</script>'''
def finish(number,name,title,lead,content,links,color='#006e64'):
 h='''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>'''+name+''' · Research extension</title>
<style>
:root{--a:COLOR}body{background:#faf9f5;color:#142e3b;max-width:860px;margin:5vw auto;padding:0 5%;font:17px/1.62 system-ui;font-variant-numeric:tabular-nums}small,a,summary,b{color:var(--a)}small{font:bold 13px monospace;letter-spacing:2px}h1,h2,header{font:normal clamp(40px,6vw,66px)/1.05 Georgia;margin:26px 0}h2{font-size:34px;margin-top:46px}header{font:24px/1.45 Georgia}p{max-width:765px}aside,footer{font-size:14px;color:#506470;margin:15px 0}section{max-height:460px;overflow:auto}table{border-collapse:collapse;width:100%;text-align:right;font-size:14px}td,th{border-bottom:1px solid #ccd6d8;padding:9px}tr>*:first-child{text-align:left}tr:hover{background:#edf3ef}th{position:sticky;top:0;background:#e6edea}summary{padding:14px 0;cursor:pointer}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}figure{margin:30px 0;background:white;padding:2% 4%;border:1px solid #e5e6de;border-radius:13px}.row{display:grid;grid-template-columns:min(39%,175px) 1fr 58px;align-items:center;gap:9px;font-size:15px;margin:10px 0}.row>span:last-child{text-align:right}.axis{display:flex;justify-content:space-between;font:12px monospace;padding:0 3%}.track{height:2px;background:#dae3e4;position:relative}.track *{position:absolute}.track i{top:-12px;height:26px;border-left:1px dashed #c47548}.track em{height:4px;top:-1px;background:var(--a)}.track strong{background:var(--a);height:12px;width:12px;border-radius:50%;top:-5px;transform:translateX(-50%)}article{background:#102e3d;color:white;padding:5%;border-radius:14px;margin:32px 0}input{width:100%;margin:22px 0;accent-color:#64ebca}output{float:right;color:#64ebca}#result{display:flex;gap:20px;flex-wrap:wrap;font-size:14px}#result span{flex:1;min-width:110px}article b{display:block;font:32px Georgia;color:#7cedcd;margin-top:8px}article p{font-size:14px;color:#d4e2e9;margin-bottom:0}hr{border:none;border-top:1px solid #c9d6d6;margin:35px 0}
</style>'''.replace('COLOR',color)
 h+=f'<small>EXTENSION &nbsp; {number} &nbsp; / &nbsp; {name.upper()}</small><h1>{title}</h1><header>{lead}</header>'+content+'<hr><small>METHODS &amp; SOURCES</small>'
 h+='<ol>'+''.join('<li><a href="'+u+'">'+esc(t)+'</a></li>' for t,u in links)+'</ol>'
 for p in sorted(Path('.').glob('*.csv')):
  head,*rows=read(p.stem)
  h+=detail(p.name,table('|'.join(head),rows))
 h+=detail('Local protocol and checksum','<pre>'+esc(Path('PLAN.md').read_text()+Path('PLAN.sha256').read_text())+'</pre>')
 h+='<footer>Independent AI research extension · December 2026. The plan was recorded locally after source inspection. No external registration, peer review or author endorsement.</footer></html>'
 Path('Report.html').write_text(h)
 with zipfile.ZipFile('Reproduction.zip','w',8) as z:
  for p in Path('.').iterdir():
   if p.suffix in ['.py','.csv','.json','.md','.sha256','.html']:z.write(p)
