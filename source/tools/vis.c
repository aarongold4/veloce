// which triangles can be seen from outside, which way round they face, and how open to the sky each corner is
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int n;fread(&n,4,1,f);float*P=malloc(n*36),*N=malloc(n*36);unsigned char*K=malloc(n);fread(P,36,n,f);fread(N,36,n,f);fread(K,1,n,f);fclose(f);
int R=1100;float*Z=malloc(R*R*4);int*F=calloc(n,4),*B=calloc(n,4);float*A=calloc(n*3,4),*W=calloc(n*3,4);float s=R/6.4f,eps=.007f;
float el[]={-6,4,14,28,46,68,88};int na[]={20,20,20,18,14,8,1};
for(int e=0;e<7;e++)for(int a=0;a<na[e];a++){float E=el[e]*M_PI/180,H=(a+.37f*e)*2*M_PI/na[e];float d[3]={cosf(E)*sinf(H),sinf(E),cosf(E)*cosf(H)},r[3]={cosf(H),0,-sinf(H)},u[3]={d[1]*r[2]-d[2]*r[1],d[2]*r[0]-d[0]*r[2],d[0]*r[1]-d[1]*r[0]};
#define PX(p) ((p[0]*r[0]+p[1]*r[1]+p[2]*r[2])*s+R/2.f)
#define PY(p) (((p[0])*u[0]+(p[1]-.8f)*u[1]+p[2]*u[2])*s+R/2.f)
#define PZ(p) (p[0]*d[0]+p[1]*d[1]+p[2]*d[2])
 for(int i=0;i<R*R;i++)Z[i]=-99;
 for(int i=0;i<n;i++){if(K[i]==2)continue;float*p=P+i*9;float x0=PX(p),y0=PY(p),z0=PZ(p),x1=PX((p+3)),y1=PY((p+3)),z1=PZ((p+3)),x2=PX((p+6)),y2=PY((p+6)),z2=PZ((p+6));float D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);if(fabsf(D)<1e-6f)continue;
  int ax=fmaxf(0,floorf(fminf(x0,fminf(x1,x2)))),bx=fminf(R-1,ceilf(fmaxf(x0,fmaxf(x1,x2)))),ay=fmaxf(0,floorf(fminf(y0,fminf(y1,y2)))),by=fminf(R-1,ceilf(fmaxf(y0,fmaxf(y1,y2))));
  for(int y=ay;y<=by;y++)for(int x=ax;x<=bx;x++){float X=x+.5f,Y=y+.5f;float b=((X-x0)*(y2-y0)-(x2-x0)*(Y-y0))/D,g=((x1-x0)*(Y-y0)-(X-x0)*(y1-y0))/D;if(b<0||g<0||b+g>1)continue;float z=z0+b*(z1-z0)+g*(z2-z0);if(z>Z[y*R+x])Z[y*R+x]=z;}}
 #define VIS(q) ({int X=PX(q),Y=PY(q);float z=PZ(q);X<1||Y<1||X>=R-1||Y>=R-1?1:z>=Z[Y*R+X]-eps||z>=Z[Y*R+X+1]-eps||z>=Z[Y*R+X-1]-eps;})
 #define VS(q) ({int X=PX(q),Y=PY(q);float z=PZ(q);X<0||Y<0||X>=R||Y>=R?1:z>=Z[Y*R+X]-.012f;})
 for(int i=0;i<n;i++){float*p=P+i*9,g[3];float ex=p[3]-p[0],ey=p[4]-p[1],ez=p[5]-p[2],fx=p[6]-p[0],fy=p[7]-p[1],fz=p[8]-p[2];float nx=ey*fz-ez*fy,ny=ez*fx-ex*fz,nz=ex*fy-ey*fx,nl=sqrtf(nx*nx+ny*ny+nz*nz)+1e-12f,nd=(nx*d[0]+ny*d[1]+nz*d[2])/nl;
  for(int k=0;k<3;k++)g[k]=(p[k]+p[3+k]+p[6+k])/3;int vis=VIS(g);for(int k=0;k<3&&!vis;k++){float q[3];for(int j=0;j<3;j++)q[j]=p[k*3+j]*.8f+g[j]*.2f;vis=VIS(q);}
  if(vis&&fabsf(nd)>.08f){if(nd>0)F[i]++;else B[i]++;}
  for(int k=0;k<3;k++){float*m=N+i*9+k*3;float w=m[0]*d[0]+m[1]*d[1]+m[2]*d[2];if(w<0)w=-w*0;if(w>.02f&&E>-.05f){float q[3];for(int j=0;j<3;j++)q[j]=p[k*3+j]+m[j]*.02f;W[i*3+k]+=w;if(VS(q))A[i*3+k]+=w;}}}}
f=fopen(v[2],"wb");fwrite(F,4,n,f);fwrite(B,4,n,f);for(int i=0;i<n*3;i++)A[i]=W[i]>0?A[i]/W[i]:.3f;fwrite(A,4,n*3,f);fclose(f);return 0;}
