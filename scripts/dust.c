// Brand dust: white sand on a sounding plate (like the hero of smallest.ai). It stays dust, never a drawn line.
// Every grain rests at its own distance from the quiet lines of a figure; the voice widens those distances, a kick throws the grains
// and they settle again. Do not run this by hand: dust.py plans it from the voice and compiles it.
// in: one row per 60 fps frame: n m A B C k kick voice force bright      out: raw 1920x1080 gray frames (every Nth)
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define N 36000
#define W 1920
#define H 1080
#define M 90
#define PW (W+2*M)
#define PH (H+2*M)
static float JX[N],JY[N],X[N],Y[N],U[N],V[N],S[N],Q[N],E[N],L[W*H];static unsigned char o[W*H];static unsigned long long s=88172645463325252ULL;
static inline float r01(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>40)/16777216.f;}
static float gs(){return sqrtf(-2*logf(r01()+1e-7f))*cosf(6.2831853f*r01());}
int main(int c,char**v){FILE*f=fopen(v[1],"r");int every=c>2?atoi(v[2]):1;const float R=540;float P[6]={0},g[10],vo=0;int fr=0;
 for(int i=0;i<N;i++){X[i]=r01()*PW-M;Y[i]=r01()*PH-M;float z=r01();S[i]=.26f+.78f*z*z*z;U[i]=V[i]=0;Q[i]=r01()<.80f?gs()*.13f:9;E[i]=.4f+.6f*r01();}
 while(fscanf(f,"%f%f%f%f%f%f%f%f%f%f",g,g+1,g+2,g+3,g+4,g+5,g+6,g+7,g+8,g+9)==10){
  if(!fr)memcpy(P,g,24);for(int j=0;j<6;j++)P[j]+=(g[j]-P[j])*.055f;vo+=(g[7]-vo)*(g[7]>vo?.30f:.09f);
  float a=P[2],b=P[3],C=P[4],k=P[5],u=P[0]*M_PI*.5f,m=P[1]*M_PI*.5f,q=fabsf(a)+fabsf(b)+C,A,A0=.55f*R/(q*q*(u*u+m*m+C*k*k))*g[8],sp=1+1.5f*vo,still=g[8]<=0;
  if(!still)for(int i=0;i<N;i++){float x=(X[i]-W/2)/R,y=(Y[i]-H/2)/R,e=cosf(u*x),es=sinf(u*x),n=cosf(m*y),ns=sinf(m*y),l=cosf(m*x),ls=sinf(m*x),d=cosf(u*y),ds=sinf(u*y),D=sqrtf(x*x+y*y)+1e-6f;
   float I=a*e*n+b*l*d+C*cosf(k*D)-(Q[i]>8?0:Q[i]*q*sp),p=-C*k*sinf(k*D)/D,Gx=-a*u*es*n-b*m*ls*d+p*x,Gy=-a*m*e*ns-b*u*l*ds+p*y;
   if(g[6]<0){float z=-g[6]*(16+34*E[i]*r01())/(D+.25f);U[i]+=x*z;V[i]+=y*z;}   // everything is pushed out of the room
   if(g[6]>0){float t=6.2831853f*r01(),z=g[6]*34*(.25f+r01()*r01()*1.2f);U[i]+=cosf(t)*z;V[i]+=sinf(t)*z;}
   U[i]*=.90f;V[i]*=.90f;float res=fabsf(I)/q,j=.10f+(1.6f+4*res)*vo*E[i]+3.2f*res*g[8];if(Q[i]>8){A=0;j=.35f+1.6f*vo*E[i];}else A=A0;JX[i]=.90f*JX[i]+(r01()-.5f)*j*.42f;JY[i]=.90f*JY[i]+(r01()-.5f)*j*.42f;
   X[i]+=U[i]-I*Gx*A*E[i]+JX[i];Y[i]+=V[i]-I*Gy*A*E[i]+JY[i];
   if(X[i]<-M)X[i]+=PW;if(X[i]>=W+M)X[i]-=PW;if(Y[i]<-M)Y[i]+=PH;if(Y[i]>=H+M)Y[i]-=PH;}
  for(int i=0;i<N;i++){float x=X[i]-.5f,y=Y[i]-.5f;int x0=(int)x,y0=(int)y;if(x<0||y<0||x0>W-3||y0>H-3)continue;float fx=x-x0,fy=y-y0,w=S[i],wx[3]={1-fx,.75f,fx*.75f},wy[3]={1-fy,.75f,fy*.75f};int nn=S[i]>.45f?3:2;if(nn==2){wx[1]=fx;wy[1]=fy;w*=1.5f;}
   for(int r=0;r<nn;r++)for(int t=0;t<nn;t++)L[(y0+r)*W+x0+t]+=w*wx[t]*wy[r];}
  if(fr%every==0){for(int i=0;i<W*H;i++){float B=L[i]/(1+.35f*L[i])*g[9];if(B>1)B=1;o[i]=(unsigned char)(8+230*B+.5f);}fwrite(o,1,W*H,stdout);}
  for(int i=0;i<W*H;i++)L[i]*=.30f;fr++;}
 return 0;}
