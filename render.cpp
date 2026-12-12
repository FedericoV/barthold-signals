#include <cmath>
#include <algorithm>
#include <cstdio>
#include <random>
#include <vector>
using namespace std;
constexpr int W=1920,H=1080,N=W*H;
constexpr float pi=3.14159265f;
struct V{
 float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return{x*s,y*s,z*s};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1/sqrtf(dot(*this)+1e-12f));}
};
V ice{.065,.77,1},mint{.04,1,.68},gold{1,.34,.055},white{1,1,1},steel{.16,.26,.38};
float smooth(float f){f=clamp(f,0.f,1.f);return f*f*(3-2*f);}
V rot(V a,float r,float s){
 float y=a.y*cosf(r)-a.z*sinf(r),z=a.z*cosf(r)+a.y*sinf(r);
 return {a.x*cosf(s)+z*sinf(s),y,z*cosf(s)-a.x*sinf(s)};
}
struct Dot{V v;int k;};
vector<Dot> dataPts;
float hash2(int x,int y){unsigned a=x*1597334677u+y*3812015801u;a=(a^(a>>16))*2246822519u;return (a^(a>>13))*(1.f/4294967296.f);}
float noise(float x,float y){
 int i=floorf(x),j=floorf(y);float s=smooth(x-i),t=smooth(y-j);
 return (1-t)*((1-s)*hash2(i,j)+s*hash2(i+1,j))+t*((1-s)*hash2(i,j+1)+s*hash2(i+1,j+1));
}
V sky[H+100][W+400];
void init(){
 #pragma omp parallel for
 for(int y=0;y<H+100;y++)for(int x=0;x<W+400;x++){
 float u=x*.002,v=y*.002,f=0,a=.55;
 for(int i=0;i<8;i++){f+=a*noise(u,v);float k=u;u=1.67*u-1.23*v+13;v=1.23*k+1.67*v;a*=.57;}
 float b=(y-720+.25*(x-1000))/260.f+f*2-1;
 sky[y][x]=V{.001,.003,.011}+(V{.028,.158,.26}*(1-x/2400.f)+V{.14,.04,.28}*(x/2400.f))*(f*f*f*expf(-b*b)*1.4);
 }
}
constexpr int L=W/4,J=H/4;
struct Scene{
 V buf[N],glow[L*J],tmp[L*J];float depth[N];unsigned char rgb[N*3];
 float cx,cy,dist,t;
 V proj(V a){float q=1600/(a.z+dist);return {cx+a.x*q,cy-a.y*q,q};}
 void ball(V p,float r,V c,bool lit=false){
 if(p.z+dist<.2)return;
 V a=proj(p);r*=a.z;
 if(r<.6){c=c*(r/.6);r=.6;}
 for(int y=max(0,int(a.y-r));y<=min(H-1,int(a.y+r));y++)
 for(int x=max(0,int(a.x-r));x<=min(W-1,int(a.x+r));x++){
 int i=y*W+x;if(depth[i]>a.z+r*a.z/1600)continue;
 float u=(x-a.x)/r,v=(y-a.y)/r,h=1-u*u-v*v;
 if(h<0)continue;
 float z=sqrtf(h),d=a.z*(1+r*z/1600);if(depth[i]>d)continue;depth[i]=d;
 float spec=max(0.f,z*.79f-.42f*u-.44f*v);spec*=spec;spec*=spec;spec*=spec;spec*=spec;
 buf[i]=lit?c*(.06+.4*h+3*powf(1-z,2)+.6*spec)+white*(spec*2):c;
 }}
 void line(V p,V q,float r,V col){
 if(min(p.z,q.z)+dist<.25)return;
 V a=proj(p),b=proj(q),d=b-a;
 int n=1+int(max(abs(d.x),abs(d.y))*1.25);
 for(int i=0;i<=n;i++)ball(p+(q-p)*(float(i)/n),r,col);
 }
 void tri(V a,V b,V c,V col){
 if(min({a.z,b.z,c.z})+dist<.2)return;
 a=proj(a);b=proj(b);c=proj(c);
 V u=b-a,v=c-a;float det=u.x*v.y-v.x*u.y;
 if(abs(det)<.01)return;
 for(int y=max(0,int(min({a.y,b.y,c.y})));y<=min(H-1,int(max({a.y,b.y,c.y})));y++)
 for(int x=max(0,int(min({a.x,b.x,c.x})));x<=min(W-1,int(max({a.x,b.x,c.x})));x++){
 float s=((x-a.x)*v.y-(y-a.y)*v.x)/det,h=((y-a.y)*u.x-(x-a.x)*u.y)/det;
 if(s<0||h<0||s+h>1)continue;
 float z=a.z+u.z*s+v.z*h;int i=y*W+x;if(z>depth[i]){depth[i]=z;buf[i]=col;}
 }}
 void ring(float R,float pitch,float yaw,float spin,float offset,V hue,int n,float width){
 auto pt=[&](float a,float r,float z){return rot({r*cosf(a),r*sinf(a),z},pitch,yaw)+V{0,0,offset};};
 for(int i=0;i<n;i++){
 float a=spin+2*pi*i/n,b=a+1.9*pi/n;
 float w=width*(i%6==0?1.35:1);
 V P[4],Q[4];
 for(int j=0;j<4;j++){
 float r=R+(j==1||j==2?w:0),z=j<2?-w*.55:w*.55;
 P[j]=pt(a,r,z);Q[j]=pt(b,r,z);}
 for(int j=0;j<4;j++){
 int k=(j+1)%4;
 V normal=(P[k]-P[j]).cross(Q[j]-P[j]).unit();
 float spec=powf(abs(normal.dot(V{-.52,.38,-.764})),22);
 V col=steel*(.04+.44*abs(normal.y)+spec*2+hash2(i,j)*.13)+hue*(j==3?.28:.01);
 tri(P[j],P[k],Q[j],col);tri(P[k],Q[k],Q[j],col);
 }
 if(i%6!=5)line(P[0],Q[0],.004,hue*(i%6==0?4.f:.72f));
 line(P[0],P[1],.003,steel*.9);
 if(i%3==0)line(pt(a,R+w*.73,-w*.56),pt(b,R+w*.73,-w*.56),.007,hue*2);
 }}
 void render(int frame){
 t=frame/24.f;
 fill(depth,depth+N,0);
 bool race=false;
 cx=t<6||t>=30?960:1260;cy=540;
 dist=t<6?13-9*smooth(t/6):race?6:t>=30?6+3*smooth((t-30)/4):8.3+.54*cosf((t-6)*.48);
 for(int y=0;y<H;y++)copy_n(&sky[y+int(45+40*sin(.2*t))][int(10*t)],W,buf+y*W);
 mt19937 gen(32);
 auto rnd=[&](){return gen()/4294967296.f;};
 for(int i=0;i<5600;i++){
 V p{(rnd()-.5f)*27,(rnd()-.5f)*16,fmodf(rnd()*25+50-t*.55f,25.f)-4.5f};
 ball(p,.0015+.005*rnd(),(i%4?ice:gold)*(.1+1.6*rnd()));}
 if(t<6||t>=30){
 for(int j=0;j<8;j++)ring(2.55+j*.09,.11*sinf(t+j),.14*cosf(.6*t+j),(j%2?1:-1)*t*.11,j*1.85-3.15,j%3?ice:gold,96,.25);
 }else if(!race){
 float yaw=.38*t,pitch=.24+.32*sinf(t*.58);
 ring(2.57,1.22+.23*sinf(t*.6),.32,t*.19,0,ice,132,.12);
 ring(2.84,1.37,-.45,-t*.1,0,gold,144,.075);
 ring(3.06,1.08,.18,-t*.14,0,ice,180,.035);

 float f=smooth((t-6)*.65f),g=smooth((t-20)*.55f);
 for(auto d:dataPts){
 V a=d.v;float radius=.033, intensity=1;
 V hue=d.k?mint:gold;
 
 float phase=a.x*pi/3+.17*t;
 float angle=phase+.24*a.y+.08*a.z;
 float l=.25f+2.25f*a.z;
 a=V{l*cosf(angle),a.y*.43f,l*sinf(angle)};
 if(d.v.x==0)intensity=1-.985*g;
 radius=.019;
 a=rot(a,1.06+.23*sinf(t*.4),0);
 
 V scatter={rnd()-.5f,rnd()-.5f,rnd()-.5f};
 a=a+scatter*(6*(1-f));
 ball(a,radius,hue*intensity*(1.45+.25*sin(3*t+a.y*5)),true);
 }
 }
  fill(glow,glow+L*J,V{});
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 V c=buf[y*W+x];int i=y/4*L+x/4;
 glow[i]=glow[i]+c*(.0625f*min(1.f,max({c.x,c.y,c.z})*2));}
 for(int r:{2,3,9,17}){
 for(int y=0;y<J;y++){
 V s{};for(int x=-r;x<L;x++){
 if(x+r<L)s=s+glow[y*L+x+r];if(x>r)s=s-glow[y*L+x-r-1];
 if(x>=0)tmp[y*L+x]=s*(1.f/(2*r+1));}}
 for(int x=0;x<L;x++){
 V s{};for(int y=-r;y<J;y++){
 if(y+r<J)s=s+tmp[(y+r)*L+x];if(y>r)s=s-tmp[(y-r-1)*L+x];
 if(y>=0)glow[y*L+x]=s*(1.f/(2*r+1));}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 int i=y*W+x;buf[i]=buf[i]+glow[y/4*L+x/4]*(r<5?.32:.57);}
 }
 for(int i=0;i<N;i++){
 float u=(i%W-960)/960.f,v=(i/W-540)/540.f;
 float k=(1-.26*u*u-.23*v*v)*(cx>1000?.14+.86*smooth((u+.63)/.62):1);
 float grain=3*(hash2(i,frame)-.5);
 for(int j=0;j<3;j++){
 float c=max(0.f,(&buf[i].x)[j]*k);
 rgb[i*3+j]=clamp(255*sqrtf(c/(1+c))+grain,0.f,255.f);}
 }
 }
};
extern "C" void start(const char* filename){init();FILE* file=fopen(filename,"r");float x,y,z;int k;while(fscanf(file,"%f %f %f %d",&x,&y,&z,&k)==4)dataPts.push_back({{x,y,z},k});}
extern "C" void draw(int f,unsigned char* out){
 static thread_local Scene* s=new Scene;
 s->render(f);copy_n(s->rgb,3*N,out);}
