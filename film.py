import ctypes as ct, tempfile,subprocess as sp,functools,math,sys,concurrent.futures as futures
from PIL import Image,ImageDraw,ImageFont
import json,csv
m=json.load(open("movie.json"))
res=json.load(open("results.json"))
rows=list(csv.reader(open("inputs.csv")))[1:]
import numpy as np
folder=tempfile.TemporaryDirectory()
base=folder.name
sp.run(['g++','-O3','-ffast-math','-march=native','-fopenmp','-shared','-fPIC','render.cpp','-o',base+'/r.so'],check=True)
lib=ct.CDLL(base+'/r.so')
with open(base+'/points','w') as f:
 for i,row in enumerate(rows):
  for j,v in enumerate(row[1:]):
   for k in range(int(v)*2):
    print(j,(i%3-1)*1.3+(.29 if i<3 else -.29),k/150,int(i<3),file=f)
lib.start((base+'/points').encode())
def raw(i):
 b=ct.create_string_buffer(1920*1080*3)
 lib.draw(i,b)
 return Image.frombytes('RGB',(1920,1080),b.raw)
@functools.lru_cache(None)
def font(n,style):
 return ImageFont.truetype('DejaVuSans'+style+'.ttf',n)
aqua='#69ffdf';amber='#ffb36f';white='#f2fbff';blue='#a3cbe7'
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def frame(i):
 t=i/24
 im=raw(i);d=ImageDraw.Draw(im,'RGBA')
 def txt(x,y,s,n,c=white,style='',anchor='lm'):
  d.text((x,y),s,font=font(n,style),fill=c,anchor=anchor,stroke_width=1,stroke_fill='#081522b0')
 def mid(y,s,n,c=white,style=''):txt(960,y,s,n,c,style,'mm')
 def panel(y,label,body):
  txt(102,y,label,24,aqua,'Mono')
  for j,s in enumerate(body):txt(100,y+72+j*53,s,38)
 if t<6 or t>=30:
  d.rounded_rectangle((385,389,1535,691),20,'#03101cea',outline='#8ae9ff50',width=2)
  mid(441,m[1] if t<6 else 'RESEARCH NOTE    /    02',24,aqua,'Mono')
  mid(535,m[0].upper() if t<6 else m[7],85 if t<6 else 64,white,'-Bold')
  mid(638,m[2] if t<6 else m[8],35)
  if t>=30:mid(900,m[3],26)
 else:
  d.rounded_rectangle((66,184,720,894),24,'#020c19d9',outline='#9aceff40',width=2)
  n=0 if t<14 else 1 if t<20 else 2
  num,topic,*lines=m[4+n]
  txt(96,340,num,126 if len(num)<6 else 113,white if n!=1 else aqua,'-Bold')
  panel(477,'0'+str(1+n)+'    /    '+topic,lines[:3])
  txt(102,775,lines[3],32,blue)
  txt(75,102,m[0].upper()+'    /    '+m[1],24,blue,'Mono')
  txt(78,968,m[3],23,blue,'Mono')
  txt(1840,968,f'T + {t:05.2f}',24,blue,'Mono','rm')
 d.rectangle((0,0,1920,42),'#01040b');d.rectangle((0,1038,1920,1080),'#01040b')
 d.rectangle((0,1037,int(1920*t/34),1039),aqua)
 fade=min(ease(t/.8),ease((34-t)/.75),*[ease(abs(t-k)/.23) for k in (6,20,30)])
 if fade<1:d.rectangle((0,0,1920,1080),(0,0,0,int(255*(1-fade))))
 return im
def score():
 sr=48000
 mix=np.zeros((sr*34,2))
 rng=np.random.default_rng(8)
 def sound(start,length,f,vol,kind,pan=.5):
  k=int(start*sr);z=mix[k:k+int(sr*length)]
  t=np.arange(len(z))/sr;u=t/length;p=2*np.pi*t*f
  if kind=='pad':
   y=(np.sin(p)+.5*np.sin(p*1.003)+.2*np.sin(p*2.001))*np.sin(np.pi*u)**1.3
  elif kind=='pulse':
   y=np.sin(p+1.3*np.sin(2*p)*np.exp(-12*t))*np.exp(-5*u)*np.minimum(1,t*200)
  elif kind=='boom':
   y=np.sin(p+24*(1-np.exp(-25*t)))*np.exp(-4*u)*np.minimum(1,t*80)
  else:
   y=np.cumsum(rng.normal(size=len(z)));y=(y-np.roll(y,150))/13*np.sin(np.pi*u)**3
  z+=y[:,None]*vol*np.array([1-pan,pan])
 for k,chord in zip([0,6,14,20,26,30],[[38,45,52,53,69],[34,41,50,57,65],[36,43,50,55,64],[33,40,52,58,64],[34,41,53,60,65],[38,45,50,53,64]]):
  sound(k,2.7,36,.56,'boom')
  if k:sound(k-1.3,2.25,0,.105,'wash')
  for j,n in enumerate(chord):sound(k,8 if k in (6,14) else 6,440*2**((n-67)/12),.19/(1+.32*j),'pad',.25+.5*(j%2))
 for i in range(96):
  n=[62,69,74,76,77,74,69,65][i%8]
  sound(6+i*.25,1.4,440*2**((n-67)/12),(.095 if i%4==0 else .04)*(1 if i<80 else .42),'pulse',.5+.35*math.sin(i))
  if i%4==0:sound(6+i*.25,.6,48,.22,'boom')
 for j in range(3):sound(26+.12*j,3,440*2**(j*5/12),.16,'pulse',.3+j*.2)
 mix[-96000:]*=np.linspace(1,0,96000)[:,None]
 (np.tanh(mix*1.7)*30000).astype('<i2').tofile(base+'/audio')
if __name__=='__main__':
 if 'preview' in sys.argv:
  im=Image.new('RGB',(1440,1080))
  for j,t in enumerate([2,9,16,21,24,26,29,32]):
   im.paste(frame(t*24).resize((480,270)),(j%3*480,j//3*270))
  im.save('/tmp/check.jpg',quality=95)
 else:
  score()
  p=sp.Popen(('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 24 -i - -f s16le -ar 48000 -ac 2 -i '+base+'/audio -c:a aac -b:a 192k -c:v libx264 -preset veryfast -threads 10 -crf 19 -pix_fmt yuv420p -movflags +faststart Film.mp4').split(),stdin=sp.PIPE)
  with futures.ThreadPoolExecutor(9) as pool:
   for i in range(0,816,24):
    for im in pool.map(frame,range(i,i+24)):p.stdin.write(im.tobytes())
    if i%120==0:print(i,flush=True)
  p.stdin.close()
  assert p.wait()==0
