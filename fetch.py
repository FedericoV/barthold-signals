"""Optional online retrieval of the article, linked supplements and comparison page."""
import json,urllib.request,urllib.parse,re,html
from pathlib import Path
note=json.load(open('note.json'))
out=Path('sources');out.mkdir(exist_ok=True)
def get(url,path):
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'ResearchNotes/1.0'})
  with urllib.request.urlopen(req,timeout=30) as r:body=r.read()
  if b'Checking your browser' in body or b'recaptcha' in body[:2500].lower():raise ValueError('browser verification requested')
  if path.endswith('.pdf') and not body.startswith(b'%PDF'):raise ValueError('invalid PDF')
  (out/path).write_bytes(body)
  return body.decode(errors='ignore')
 except Exception as e:print(url,e);return ''
base='https://pmc.ncbi.nlm.nih.gov/articles/PMC'+note['pmc']+'/'
page=get(base,'paper.html')
links=set(html.unescape(s) for s in re.findall(r'href=["\x27]([^"\x27]+)["\x27]',page))
for s in sorted(links):
 if '/bin/' in s or s.startswith('bin/') or '/pdf/' in s or s.startswith('pdf/'):
  url=urllib.parse.urljoin(base,s)
  name=Path(urllib.parse.urlsplit(url).path).name
  if name.lower().endswith(('.pdf','.xlsx','.docx','.zip','.csv','.doc','.xls')):get(url,name)
get(note['second'],'comparison.html')
