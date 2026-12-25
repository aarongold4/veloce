// Light bloom in one small chain: soft-threshold at quarter size, five halvings down, tent-filtered back up. The final grade adds it, so there is no full-size pass.
import * as T from 'three';import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const VS='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
export class Glow extends Pass{
  constructor(thr){super();this.needsSwap=false;const o={type:T.HalfFloatType,depthBuffer:false,minFilter:T.LinearFilter,magFilter:T.LinearFilter};this.d=Array.from({length:6},()=>new T.WebGLRenderTarget(4,4,o));this.u=Array.from({length:5},()=>new T.WebGLRenderTarget(4,4,o));
    const m=(u,f)=>new T.ShaderMaterial({uniforms:u,vertexShader:VS,fragmentShader:'varying vec2 v;uniform sampler2D t;uniform vec2 px;'+f,depthTest:false,depthWrite:false,blending:T.NoBlending});
    this.pre=m({t:{value:null},px:{value:new T.Vector2()},thr:{value:thr}},'uniform float thr;vec3 s(vec2 o){vec3 c=min(texture2D(t,v+o*px).rgb,vec3(60.));float l=max(c.r,max(c.g,c.b));return c*smoothstep(thr*.75,thr*1.35,l)/(1.+l*.12);}void main(){vec3 c=s(vec2(-1.,-1.))+s(vec2(1.,-1.))+s(vec2(-1.,1.))+s(vec2(1.,1.));gl_FragColor=vec4(max(c*.25,0.),1.);}');
    this.dn=m({t:{value:null},px:{value:new T.Vector2()}},'void main(){vec3 c=texture2D(t,v).rgb*4.;for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,i%2==0?-1.:1.);c+=texture2D(t,v+o*px).rgb;}gl_FragColor=vec4(c/8.,1.);}');
    this.up=m({t:{value:null},b:{value:null},px:{value:new T.Vector2()},k:{value:.7}},'uniform sampler2D b;uniform float k;void main(){vec3 c=texture2D(t,v).rgb*4.;for(int i=0;i<4;i++){vec2 o=i==0?vec2(1.,0.):i==1?vec2(-1.,0.):i==2?vec2(0.,1.):vec2(0.,-1.);c+=texture2D(t,v+o*px).rgb*2.;}for(int i=0;i<4;i++){vec2 o=vec2(i<2?-1.:1.,i%2==0?-1.:1.);c+=texture2D(t,v+o*px).rgb;}gl_FragColor=vec4(texture2D(b,v).rgb+c/16.*k,1.);}');this.q=new FullScreenQuad()}
  get texture(){return this.u[0].texture}
  setSize(w,h){this.w=w;this.h=h;for(let i=0;i<6;i++){const s=4<<i,a=Math.max(2,Math.round(w/s)),b=Math.max(2,Math.round(h/s));this.d[i].setSize(a,b);this.u[i]?.setSize(a,b)}}
  render(r,_,rb){const q=this.q,go=(m,rt)=>{q.material=m;r.setRenderTarget(rt);q.render(r)};this.pre.uniforms.t.value=rb.texture;this.pre.uniforms.px.value.set(1/this.w,1/this.h);go(this.pre,this.d[0]);
    for(let i=1;i<6;i++){const s=this.d[i-1];this.dn.uniforms.t.value=s.texture;this.dn.uniforms.px.value.set(1/s.width,1/s.height);go(this.dn,this.d[i])}
    let t=this.d[5];for(let i=4;i>=0;i--){const u=this.up.uniforms;u.t.value=t.texture;u.b.value=this.d[i].texture;u.px.value.set(1/t.width,1/t.height);go(this.up,this.u[i]);t=this.u[i]}}
  dispose(){for(const t of [...this.d,...this.u])t.dispose();for(const m of [this.pre,this.dn,this.up])m.dispose();this.q.dispose()}}
