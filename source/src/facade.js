// Shopfronts and towers with real depth: a ray is followed through the opening, so frames, balconies and interiors shift past each other as you drive.
import * as T from 'three';
// lit fascia signs, one row each; invented businesses
const ROWS={lax:[['#101114','#ffd9a0','','PALOMA COFFEE'],['#f3ead8','#a3281c','','SUNSET DINER'],['#7c1420','#ffe7c4','','EL ROSAL TACOS'],['#0e4f5c','#eafcff','','CORNER PHARMACY'],['#1c1530','#ff7ac0','','NEON LOUNGE'],['#e8a91c','#201400','','PIZZA BY THE SLICE'],['#f6f3ec','#1f4f8a','','VISTA SURF & SKATE'],['#23402a','#f3ecd8','','CANYON FLOWERS'],['#eceff1','#16202a','','OPTICAL'],['#c23a1c','#fff','','VINTAGE & RECORDS'],['#0f3a7a','#fff','','LIQUOR · MARKET'],['#2b2b2e','#e9e2d2','','BOOKS & MAPS']],tlv:[['#0f3d3a','#f6ead0','בית קפה הדקל','CAFE HADEKEL'],['#f4efe4','#1d1d1d','מאפיית הים','SEA BAKERY'],['#8c1d18','#fff','חומוס השכונה','HUMMUS'],['#113a7a','#fff','בית מרקחת','PHARMACY'],['#1b1b1d','#f2c14e','בר יין הגפן','WINE BAR'],['#e8b21c','#1c1402','פלאפל הזהב','FALAFEL'],['#f7f4ee','#a3243b','גלידה איטלקית','GELATO'],['#23402a','#f3ecd8','פרחים ועציצים','FLOWERS'],['#e9edf0','#16406e','אופטיקה','OPTICS'],['#2a2234','#f0d9ff','בגדים ונעליים','FASHION'],['#c9501a','#fff','מיצים טבעיים','FRESH JUICE'],['#24303c','#dfe9f2','ספרים','BOOKS']]};
export function signRows(k){const L=ROWS[k],c=document.createElement('canvas');c.width=1024;c.height=1632;const x=c.getContext('2d');L.forEach(([b,f,t,e],i)=>{const y=1632-(i+1)*136;x.fillStyle=b;x.fillRect(0,y,1024,136);const g=x.createLinearGradient(0,y,0,y+136);g.addColorStop(0,'rgba(255,255,255,.14)');g.addColorStop(.25,'rgba(255,255,255,0)');g.addColorStop(1,'rgba(0,0,0,.22)');x.fillStyle=g;x.fillRect(0,y,1024,136);x.fillStyle=f;x.textBaseline='middle';x.direction='rtl';x.textAlign='right';x.font='800 86px "Arial Hebrew","Noto Sans Hebrew",Arial,sans-serif';if(t)x.fillText(t,984,y+72,600);else{x.direction='ltr';x.textAlign='center';x.font=(i%3===0?'700 84px Georgia,serif':i%3===1?'900 80px "Arial Black",Arial,sans-serif':'700 92px "Barlow Condensed","Arial Narrow",sans-serif');x.fillText(e,512,y+72,930);return}x.direction='ltr';x.textAlign='left';x.font='700 44px "Barlow Condensed","Arial Narrow",sans-serif';x.fillText(e,40,y+74,300)});const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
// which photographed room goes with which sign, two choices each
const RT=['12.,1.,10.,3.,13.,8.,12.,5.,3.,2.,11.,0.','11.,1.,9.,4.,8.,10.,1.,7.,6.,2.,12.,6.'];
// r: metres to the viewer's right along the wall, y: metres above the pavement, rd: view ray (right, up, into the wall)
export const DEEP=k=>`
float gls;
const float ROOMA[12]=float[12](${k==='tyo'?'0.,10.,5.,3.,7.,8.,0.,9.,1.,7.,11.,9.':RT[0]});const float ROOMB[12]=float[12](${k==='tyo'?'8.,2.,4.,4.,12.,0.,12.,8.,6.,8.,10.,0.':RT[1]});
uniform highp sampler2DArray uShops;float pxm;
const float DRESS[14]=float[14](${k==='tyo'?'0.,2.,0.,1.,1.,2.,2.,0.,0.,0.,0.,0.,1.,0.':'2.,0.,1.,1.,1.,2.,2.,1.,0.,0.,0.,0.,0.,1.'});
vec3 rps(float layer,vec3 q,vec3 S,float eye,float flip){float k=4.4/(4.4+q.z);vec2 u=(vec2(S.x*.5,eye)+(q.xy-vec2(S.x*.5,eye))*k*1.05)/S.xy;if(flip>.5)u.x=1.-u.x;return textureLod(uShops,vec3(clamp(u,.003,.997),layer),max(0.,log2(pxm*k*1024./max(1.,S.x)*.95))).rgb;}
vec3 gcol(float h){return h<.12?vec3(.55,.05,.04):h<.24?vec3(.05,.13,.34):h<.36?vec3(.62,.52,.34):h<.48?vec3(.05,.20,.13):h<.6?vec3(.70,.67,.60):h<.72?vec3(.60,.30,.04):h<.84?vec3(.06,.06,.07):vec3(.42,.16,.24);}
// what stands in the window: plinth, goods on glass shelves, bottles and plants, or dressed figures. Drawn from formulas, so it stays sharp at any distance
vec4 dress(vec2 q,float W,float kr,float kd,float sd,float aa){
 float y=q.y-kr;if(q.x<.06||q.x>W-.06||y<0.)return vec4(0.);if(y<.09)return vec4(vec3(.62,.59,.54)*(.45+.5*smoothstep(0.,.09,y)),1.);y-=.09;
 if(kd>1.5){float cw=.98,ci=floor(q.x/cw),r=hash2(vec2(ci*3.1,sd)),r2=fract(r*37.7),r3=fract(r*91.3);if(r<.26||(ci+1.)*cw>W)return vec4(0.);
  float x=q.x-(ci+.5)*cw-(r3-.5)*.22,ax=abs(x+.015*sin(y*3.));vec3 c1=gcol(r2),c2=gcol(fract(r2*7.3)),c=vec3(.66,.64,.60);float hw=-1.,u=0.;bool dr=r3<.5;
  if(y<.90){float lx=abs(x)-.082;if(dr&&y>.42){hw=mix(.235,.145,smoothstep(.42,.90,y));u=x/hw;c=c1;}else{hw=dr?mix(.032,.052,smoothstep(0.,.35,y)):mix(.055,.082,smoothstep(0.,.85,y));u=lx/hw;ax=abs(lx);c=dr?c:c2;if(y<.05){c=vec3(.03);hw+=.012;}}}
  else if(y<1.44){hw=y<1.05?mix(.145,.125,smoothstep(.90,1.05,y)):y<1.34?mix(.125,.185,smoothstep(1.05,1.30,y)):mix(.185,.05,smoothstep(1.34,1.44,y));u=x/hw;c=c1;}
  else if(y<1.50){hw=.044;u=x/hw;}else if(y<1.74){float e=(y-1.615)/.118;hw=.078*sqrt(max(0.,1.-e*e));u=x/max(hw,.01);}
  float al=smoothstep(aa,-aa,ax-hw);float n=sqrt(max(0.,1.-u*u));vec3 o=c*(.35+.80*n)*(.82+.30*vnoise(vec2(x*46.,y*5.)+sd));
  if(y>.80&&y<1.36){float t=(1.36-y)/.56,cx=mix(.185,.245,t),aw=mix(.044,.028,t),d=abs(abs(x)-cx)-aw,al2=smoothstep(aa,-aa,d);if(al2>0.&&ax>hw-.02){float v=(abs(x)-cx)/aw;o=mix(o,(t>.82?vec3(.66,.64,.60):c1*.85)*(.35+.8*sqrt(max(0.,1.-v*v))),al2);al=max(al,al2);}}
  return vec4(o,al);}
 float sh=kd<.5?.52:.40,lv=floor(y/sh),top=kd<.5?1.:3.;float yy=y-lv*sh;float reg=vnoise(vec2(q.x*.55+sd*13.,lv*3.));if(lv>=top)return vec4(0.);
 if(reg<(kd<.5?.38:.42))return vec4(0.);float cw=kd<.5?.17:.24,ci=floor(q.x/cw),r=hash2(vec2(ci,lv*7.+sd)),r2=fract(r*31.3),r3=fract(r*77.1);
 if(lv>0.&&yy<.016)return vec4(vec3(.50,.62,.60)*.8,.9);if(lv>0.)yy-=.016;float x=q.x-(ci+.5)*cw;if(r<.16)return vec4(0.);vec3 c=gcol(r2);float hw,ht,n=1.;
 if(kd<.5){if(r<.62){ht=.30+.05*r3;float nk=smoothstep(.56,.72,yy/ht);hw=mix(.040,.014,nk);n=sqrt(max(0.,1.-x*x/hw/hw));c=r2<.4?vec3(.03,.075,.03):r2<.7?vec3(.16,.06,.015):vec3(.30,.36,.34);if(yy>.05&&yy<.05+ht*.34)c=vec3(.72,.67,.55)*(1.-.6*step(.3,r3)*step(abs(yy-.10),.012));if(yy>ht*.88)c=gcol(r3);}
  else{float pt=.12;if(yy<pt){hw=.055+.12*yy*.2;ht=pt;c=vec3(.42,.17,.08);n=sqrt(max(0.,1.-x*x/hw/hw));}else{ht=.46;float a=atan(x,yy-pt+.02),rr=length(vec2(x,yy-pt));float lf=abs(fract(a*2.6+r)-.5);float al=step(rr,.16+.16*fract(sin(floor(a*2.6+r)*12.9+r*9.)*43.))*smoothstep(.46*rr/.3,.2*rr/.3,lf*.9);return vec4(mix(vec3(.02,.05,.015),vec3(.12,.20,.05),r3*.5+.5*vnoise(q*60.)),al);}}
  float al=smoothstep(aa,-aa,max(abs(x)-hw,yy-ht));return vec4(c*(.30+.85*n)+.25*smoothstep(.12,.0,abs(x/hw+.45))*n,al);}
 hw=.055+.05*r3;ht=.13+.17*r2;float d=max(abs(x)-hw,yy-ht);vec2 b=vec2(x/hw,yy/ht);
 if(r<.40){c=c*(.80+.2*step(.5,fract(b.y*3.)));float ln=step(abs(b.x),.62);c=mix(c,vec3(.75,.72,.66),ln*step(.45,b.y)*step(b.y,.78));c=mix(c,vec3(.06),ln*step(.55,b.y)*step(b.y,.62)*step(b.x,.3));}
 else if(r<.62){float n2=5.;float bi=floor((x+hw)/(2.*hw)*n2);c=gcol(hash2(vec2(bi,r*9.)));d=max(abs(x)-hw,yy-ht*(.78+.22*hash2(vec2(bi,r))));c*=.6+.5*step(.12,fract((x+hw)/(2.*hw)*n2));}
 else if(r<.82){n=sqrt(max(0.,1.-b.x*b.x));c*=.3+.85*n;c=mix(c,vec3(.7,.66,.58)*(.3+.85*n),step(.28,b.y)*step(b.y,.6));}
 else{float hd=abs(length(vec2(x,yy-ht))-hw*.55)-.006;d=min(d,yy>ht?hd:1.);c*=1.-.25*smoothstep(.0,.8,abs(b.x));c=mix(c,vec3(.75),step(length(b-vec2(0.,.55)),.26));}
 return vec4(c*(.62+.5*b.y),smoothstep(aa,-aa,d));}
vec2 boxT(vec2 p,vec2 v,vec2 S){return mix(-p/v,(S-p)/v,step(vec2(0.),v));}
vec3 frameCol(float h){return h<.42?vec3(.035,.036,.04):h<.62?vec3(.50,.50,.48):h<.80?vec3(.17,.085,.04):h<.9?vec3(.03,.09,.07):vec3(.22,.05,.04);}
vec3 shopf(sampler2D sgn,float r,float y,float H,float seed,vec3 rd,float dist,vec3 wc,inout vec3 emi,inout float ro){
 float t=5.0+.7*floor(hash1(seed*1.7+.3)*4.);float s=r/t,id=floor(s),x=(s-id)*t;float h=hash2(vec2(id*1.37,seed*2.1)),h2=fract(h*17.3),h3=fract(h*41.7),h4=fract(h*97.1);
 vec2 dx=vec2(dFdx(r),dFdx(y)),dy=vec2(dFdy(r),dFdy(y));float aa=max(length(dx),length(dy));pxm=max(min(length(dx),length(dy)),aa*.3);vec3 v=vec3(rd.xy,max(rd.z,.08));
 float P=.24,Ht=H-1.02;vec3 pier=mix(wc,vec3(dot(wc,vec3(.33))),${k==='tyo'?'.55':'.1'})*(.86+.1*step(.5,fract(y/.6)))*(1.-.5*jn(y/.6,.02));ro=.75;emi=vec3(0.);
 if(x<P||x>t-P)return pier*(1.-.35*smoothstep(.35,.0,y));
 vec3 fcol=frameCol(h2);
 // sign box over the opening, with its own thickness and a shadow under it
 if(y>Ht+.08){float yy=(y-Ht-.14)/.76;float in1=step(P+.06,x)*step(x,t-P-.06)*step(.0,yy)*step(yy,1.);if(h4<.12||in1<.5)return wc*.8*(in1<.5&&yy<0.?.45:1.);
  float ux=(x-P-.1)/(t-2.*P-.2);if(ux<0.||ux>1.)return fcol;float row=floor(h3*11.999);vec2 u=vec2(ux,(row+clamp(yy,.03,.97))/12.);vec3 sc=textureGrad(sgn,u,dx/vec2(t,9.2),dy/vec2(t,9.2)).rgb;emi=(sc*sc*.95+sc*.06)*${k==='tyo'?'1.05':'(h4<.6?.8:.12)'};ro=.4;return sc*sc*${k==='tyo'?'.05':'.55'};}
 if(y>Ht)return fcol*.6;
 if(h<.17){float rb=fract(y/.09);vec3 c=mix(vec3(.36,.37,.37),vec3(.30,.34,.38),h3)*(.62+.38*smoothstep(0.,.6,rb))*mix(1.,.5,smoothstep(.15,.0,rb)*smoothstep(.05,.01,aa));c*=.75+.3*fbm(vec2(x,y)*1.3+seed);c*=1.-.6*smoothstep(Ht-.25,Ht,y);if(y<.1)c*=.4;ro=.5;return c;}
 // the glass sits back from the wall face
 vec2 g=vec2(x,y)+v.xy/v.z*.24;if(g.x<P||g.x>t-P)return wc*.42;if(g.y>Ht)return wc*.2;if(g.y<0.)return vec3(.22,.21,.20);
 float W=t-2.*P,gx=g.x-P;float dw=1.05,dX=h3<.35?.05:h3<.7?W-dw-.05:(W-dw)*.5;bool door=gx>dX&&gx<dX+dw;float kr=h4<.4?.42:h4<.7?.16:.62;
 if(!door&&g.y<kr){ro=.45;vec3 kc=h2<.4?vec3(.06,.06,.065):h2<.7?wc*.6:vec3(.24,.23,.21);if(h4>.7){vec2 q=g/vec2(.12,.12);kc*=1.-.5*max(jn(q.x,.03),jn(q.y,.03));}return kc*(.55+.45*smoothstep(0.,.2,g.y));}
 float n=max(2.,floor(W/1.45));float mx=abs(fract(gx/W*n+.5)-.5)*W/n;float w2=max(.032,aa*.6),fr=0.;if(door)fr=max(step(min(gx-dX,dX+dw-gx),.075),max(step(g.y,.11),step(abs(g.y-2.22),.05)));else fr=max(step(mx,w2),step(min(gx,W-gx),.05));
 fr=max(fr,max(step(Ht-.07,g.y),step(abs(g.y-(Ht-.52)),.028)*step(.45,h4)));if(!door)fr=max(fr,step(g.y,kr+.06));if(door&&abs(gx-dX-(h3<.35?dw-.16:.16))<.022&&abs(g.y-1.1)<.28)return vec3(.6);
 if(fr>.5){ro=.38;return fcol*(.8+.3*smoothstep(0.,Ht,g.y));}
 // the room: the photograph is hung on the walls of a box, so it opens up as the angle changes
 vec3 S=vec3(W,Ht,3.4),p=vec3(gx,g.y,0.);vec3 t3=mix(-p/v,(S-p)/v,step(vec3(0.),v));float tt=min(t3.x,min(t3.y,t3.z));vec3 q=p+v*tt;float d0=4.6,k1=d0/(d0+q.z);vec2 pv=vec2(W*.5,1.55)+(q.xy-vec2(W*.5,1.55))*k1*1.06;
 int rw=int(floor(h3*11.999));float idx=fract(h*5.3)<.6?ROOMA[rw]:ROOMB[rw];vec3 sh=rps(idx,q,vec3(W,Ht,3.4),1.55,step(.5,fract(h*9.1)));
 float open_=step(.10,fract(h*23.1));vec3 col=sh*(.22+sh)*${k==='tyo'?'1.5':'1.05'}*mix(.10,1.,open_)*mix(1.,.8,smoothstep(1.5,3.4,q.z));
 if(!door&&open_>.5&&dist<75.){vec2 gq=vec2(gx,g.y)+v.xy/v.z*.34;bool dz=gq.x>dX-.05&&gq.x<dX+dw+.05;if(!dz){vec4 gd=dress(gq,W,kr+.06,DRESS[int(idx)],h*91.,max(aa*.7,.002));col=mix(col,gd.rgb*${k==='tyo'?'1.15':'.62'},gd.a*smoothstep(75.,50.,dist));}}
 // posters taped inside the glass
 {float ph=fract(h*61.3);vec2 a=vec2(gx-W*(.12+.7*ph),g.y-1.25);if(!door&&ph<.75&&abs(a.x)<.21&&abs(a.y)<.3){vec3 pc=ph<.2?vec3(.75,.72,.64):ph<.4?vec3(.62,.12,.08):ph<.6?vec3(.07,.20,.38):vec3(.78,.55,.10);vec2 b=a/vec2(.21,.3);float inkk=step(abs(b.x),.78)*step(.35,fract(b.y*4.5))*step(b.y,.1)+step(length(b-vec2(0.,.5)),.32);pc=mix(pc,vec3(.9)-pc*.7,inkk*.75);emi=pc*${k==='tyo'?'.30':'.10'};ro=.5;return pc*.5;}}
 float F=pow(1.-clamp(rd.z,0.,1.),4.);gls=1.;emi=col*(1.-.5*F)+glz(normalize(vWN),vec2(id,floor(gx/1.45)),1.);ro=.07;return vec3(.012);}
// balcony, frame and curtain-wall towers
vec3 tow0(int kind,float bx,float y,float bw,float seed,vec3 rd,float dist,vec3 wc,inout vec3 emi,inout float ro){
 const float fh=3.2;vec3 v=vec3(rd.xy,max(rd.z,.10));vec2 id=vec2(floor(bx),floor(y/fh));vec2 p=vec2((bx-id.x)*bw,y-id.y*fh);float hs=hash1(seed*2.9+1.),h=hash2(id+seed*3.),h2=fract(h*19.7),h3=fract(h*53.3);ro=.8;emi=vec3(0.);
 float lit=step(.62,h);float farK=smoothstep(.12,.5,fwidth(y));vec3 day=vec3(.13,.11,.12);float F=pow(1.-clamp(rd.z,0.,1.),4.);vec3 sky=uFogA*(.10+.55*F);float aa=fwidth(y);vec3 c;
 if(kind==2){ // curtain wall
  float mu=bw/max(1.,floor(bw/1.4+.5));float ex=abs(fract(p.x/mu+.5)-.5)*mu;float w=max(.035,aa*.35);bool sp=p.y<.95;vec3 tint=hs<.35?vec3(.55,.75,.85):hs<.7?vec3(.75,.80,.80):vec3(.85,.72,.55);
  float ba=smoothstep(.9,2.4,aa);vec3 rm=room(vec3(p,0.),v,vec3(bw,fh,7.),h2,lit,day,1.);float bl=step(h3,.45)*step(fh-(fh-.95)*fract(h3*7.),p.y);rm=mix(rm,vec3(.5,.5,.47)*(.10+.42*lit)*mix(.72+.42*step(.4,fract(p.y/.075)),.9,smoothstep(.02,.06,aa)),bl*.85);if(sp)rm=tint*.05;
  rm*=mix(1.,.42,farK);emi=rm*mix(tint,vec3(1.,.86,.66),.35)*.8+glz(normalize(vWN),id*1.7+floor(p.x/mu),2.6)*tint+sky*tint*.35;gls=1.;c=vec3(.02);ro=.12;float m=max(step(ex,w),max(step(abs(p.y-.95),w),step(p.y,w*1.5)));if(m>.5){c=vec3(.30,.31,.32);emi=vec3(0.);ro=.4;}return c;}
 bool frame=kind==1;float D=frame?.62:1.55,sl=frame?.62:.30,fin=frame?.26:.11;vec3 white=mix(vec3(.80,.77,.71),wc,frame?.75:.35);white*=.86+.2*fbm(vec2(bx*bw*.5,y*.16)+seed);float st=smoothstep(.55,.85,fbm(vec2(bx*bw*1.7+seed,y*.12)));
 // some columns are plain wall with a punched window
 float per=2.+floor(hs*3.);float ct=hash2(vec2(mod(id.x,per),seed));bool solid=!frame&&ct<.34;
 if(solid){vec2 a=vec2(p.x-bw*.5,p.y-1.65),wh=vec2(min(.8,bw*.28),.72);if(abs(a.x)>wh.x||abs(a.y)>wh.y){float un=smoothstep(-.1,-1.2,a.y+wh.y)*0.;c=white*(1.-.2*st);if(abs(a.x)<wh.x+.1&&abs(a.y+wh.y+.05)<.05)c=vec3(.8,.78,.73);else if(abs(a.x)<wh.x&&a.y<-wh.y-.1)c*=1.-.25*fbm(vec2(bx*bw*7.,y*.5))*smoothstep(-1.65,-.8,a.y);return c;}
  vec2 b=a+v.xy/v.z*.2;if(abs(b.x)>wh.x||abs(b.y)>wh.y)return white*(b.y>wh.y?.3:.5);if(b.y>wh.y-1.44*step(.4,h2)*fract(h3*3.)){c=vec3(.62,.61,.57)*(.6+.4*step(.3,fract(b.y/.07)));return c;}if(min(wh.x-abs(b.x),wh.y-abs(b.y))<.05||abs(b.x)<.03)return vec3(.42);emi=room(vec3(b.x+1.7,b.y+1.6,0.),v,vec3(3.4,3.,4.),h2,lit,day,0.)*1.0+glz(normalize(vWN),id,1.2);ro=.07;return vec3(.012);}
 if(p.y<sl||p.x<fin||p.x>bw-fin){c=white*(1.-.22*st);if(p.y<sl)c*=mix(.72,1.,smoothstep(0.,.12,p.y))*1.04;return c;}
 vec3 S=vec3(bw-2.*fin,fh-sl,D),o=vec3(p.x-fin,p.y-sl,0.);vec3 t3=mix(-o/v,(S-o)/v,step(vec3(0.),v));float tt=min(t3.x,min(t3.y,t3.z));vec3 q=o+v*tt;float dep=q.z/D;
 if(tt==t3.z){ro=.6;float m=.28*(1.-float(frame)),top=frame?S.y-.12:2.28;if(q.x>m&&q.x<S.x-m&&q.y<top){float nn=max(2.,floor((S.x-2.*m)/1.1+.5));float ex=abs(fract((q.x-m)/(S.x-2.*m)*nn+.5)-.5)*(S.x-2.*m)/nn;if(ex<max(.035,aa*.3)||q.y<.06||q.y>top-.07)c=hs<.5?vec3(.06):vec3(.45);else{vec3 rm=room(vec3(q.xy,0.),v,vec3(S.x,S.y,4.4),h2,lit,day*.8,0.);float o1=.1+.5*fract(h3*5.);float cu=step(h3,.6)*step(o1,abs(q.x/S.x-.5)*2.);rm=mix(rm,mix(vec3(.62,.58,.5),vec3(.5,.42,.34),step(.6,h2))*(.75+.25*sin(q.x*46.))*(vec3(.16,.13,.13)+lit*vec3(.6,.42,.26)),cu*.9);emi=rm*1.1+glz(normalize(vWN),id+floor(q.x/1.1),1.1);c=vec3(.012);ro=.1;}}else c=white*.42;}
 else if(tt==t3.y)c=v.y>0.?white*mix(.62,.34,dep):vec3(.34,.31,.28)*mix(.8,.4,dep);
 else c=white*mix(.72,.36,dep);
 if(!frame){// planting, then the balustrade in front of everything
  float zz=.28;vec2 g=o.xy+v.xy/v.z*zz;if(h3>.70&&tt*v.z>zz){float gx=g.x/S.x;float top=.72+.55*vnoise(vec2(g.x*3.1+h*50.,1.))*smoothstep(.0,.12,gx-.08)*smoothstep(.0,.12,(.45+.5*h2)-gx)+.25*vnoise(vec2(g.x*13.,h*9.));if(g.y<top&&gx>.08&&gx<.45+.5*h2){float n=vnoise(g*22.+h*30.);if(g.y>.42){c=mix(vec3(.035,.06,.02),vec3(.13,.17,.055),n);if(h2>.6&&vnoise(g*9.+3.)>.66)c=vec3(.50,.07,.22);}else c=vec3(.38,.20,.12);emi=vec3(0.);ro=.9;}}
  if(o.y<1.08){if(hs<.45){c=c*vec3(.72,.80,.80);emi=emi*vec3(.72,.80,.80)+sky*.55*vec3(.85,.97,1.);ro=.12;if(o.y>1.02||abs(fract(o.x/S.x*3.+.5)-.5)*S.x/3.<.018){c=vec3(.42);emi=vec3(0.);ro=.35;}}
   else if(hs<.72){if(o.y<.98)c=mix(white,wc,.6)*(1.-.18*st)*(.92+.08*step(.5,fract(o.y/.5))),emi=vec3(0.),ro=.8;}
   else{float bar=step(abs(fract(o.x/.12)-.5)*.12,.011+aa*.12);bar=max(bar*smoothstep(.12,.03,aa)+.18*smoothstep(.03,.12,aa),step(1.03,o.y));c=mix(c,vec3(.035),bar);emi*=1.-bar;}}}
 return c;}
vec3 tow(int kind,float bx,float y,float bw,float seed,vec3 rd,float dist,vec3 wc,inout vec3 emi,inout float ro){vec3 c=tow0(kind,bx,y,bw,seed,rd,dist,wc,emi,ro);float k=smoothstep(.45,1.7,max(fwidth(y),fwidth(bx)*bw));
 // from far off glass is mostly sky, and the grid melts into the wall
 float dk=step(dot(c,vec3(.333)),.16);emi+=dk*uFogA*mix(.10,.34,smoothstep(120.,600.,dist))*(kind==2?.6:1.)*(.75+.5*hash1(floor(y/3.2)*1.7+floor(bx)*3.1+seed));
 vec3 w=mix(vec3(.80,.77,.71),wc,.5);if(kind!=2){c=mix(c,w*.52,k*.72);emi=mix(emi,uFogA*.10,k*.72);}else emi=mix(emi,uFogA*.28,k*.55);return c;}
`;
