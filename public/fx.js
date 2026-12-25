// 화면과 저장본에 똑같이 쓰는 필터. 한 장씩 GPU 셰이더로 처리합니다.
function FX(w,h){const cv=document.createElement('canvas');cv.width=w;cv.height=h;const g=cv.getContext('webgl',{preserveDrawingBuffer:true});if(!g)return null;
const V='attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0,1);}';
const B='precision mediump float;varying vec2 u;uniform sampler2D t;uniform vec2 d;void main(){vec3 c=texture2D(t,u).rgb*.2;for(int i=1;i<5;i++){float f=float(i),k=.2*exp(-f*f/9.)*.82;c+=(texture2D(t,u+d*f).rgb+texture2D(t,u-d*f).rgb)*k;}gl_FragColor=vec4(c/1.12,1);}';
const F=`precision highp float;varying vec2 u;uniform sampler2D t,b;uniform vec2 px;uniform float smooth_,glow,sat,con,lift,vig,grain,mono,bright,seed;uniform vec3 hi,lo;
float L(vec3 c){return dot(c,vec3(.299,.587,.114));}float H(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+seed)*43758.5453);}
void main(){vec3 o=texture2D(t,u).rgb,c=o;
if(smooth_>0.){float cb=(o.b-L(o))*.564,cr=(o.r-L(o))*.713;float skin=smoothstep(.01,.05,cr)*(1.-smoothstep(.17,.23,cr))*smoothstep(.02,-.02,cb);vec3 s=o;float n=1.;
for(int i=0;i<20;i++){float f=float(i),r=sqrt((f+.5)/20.)*7.,a=f*2.39996;vec3 q=texture2D(t,u+vec2(cos(a),sin(a))*r*px).rgb;float k=exp(-dot(q-o,q-o)*90.);s+=q*k;n+=k;}c=mix(o,s/n,smooth_*skin);}
c=pow(c,vec3(1./bright));vec3 bl=texture2D(b,u).rgb;vec3 hl=max(bl-.45,0.)*1.8*vec3(1.,.62,.36);c=1.-(1.-c)*(1.-hl*glow);c=mix(c,1.-(1.-c)*(1.-bl*.45),glow*.35);
float l=L(c);c=mix(vec3(l),c,sat);c=(c-.5)*con+.5;l=clamp(L(c),0.,1.);c*=mix(lo,hi,l);c=mix(c,vec3(L(c))*vec3(1.03,1.,.95),mono);c=c*(1.-lift)+lift*vec3(1.,.82,.72);
vec2 v=u-.5;c*=1.-vig*smoothstep(.12,.62,dot(v,v)*1.5);float n=H(floor(u/px/1.6))+H(floor(u/px/1.6)+7.)-1.;c+=n*grain*(1.-.6*l);gl_FragColor=vec4(c,1);}`;
const P=(f)=>{const p=g.createProgram();for(const[k,s]of[[g.VERTEX_SHADER,V],[g.FRAGMENT_SHADER,f]]){const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));g.attachShader(p,o);}g.bindAttribLocation(p,0,'p');g.linkProgram(p);return p;};
const pb=P(B),pf=P(F);g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),g.STATIC_DRAW);g.enableVertexAttribArray(0);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);
const T=(W,H2)=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);for(const[k,v]of[[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR],[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE]])g.texParameteri(g.TEXTURE_2D,k,v);if(W)g.texImage2D(g.TEXTURE_2D,0,g.RGBA,W,H2,0,g.RGBA,g.UNSIGNED_BYTE,null);return t;};
const sw=w>>3,sh=h>>3,src=T(),a=T(sw,sh),b=T(sw,sh),fa=g.createFramebuffer(),fb=g.createFramebuffer();for(const[f,t]of[[fa,a],[fb,b]]){g.bindFramebuffer(g.FRAMEBUFFER,f);g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,t,0);}g.pixelStorei(g.UNPACK_FLIP_Y_WEBGL,true);
return{cv,draw(im,o){g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,src);g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,im);g.useProgram(pb);g.viewport(0,0,sw,sh);const d=g.getUniformLocation(pb,'d');
for(let i=0;i<2;i++){g.bindTexture(g.TEXTURE_2D,i?b:src);g.bindFramebuffer(g.FRAMEBUFFER,fa);g.uniform2f(d,1.4/sw,0);g.drawArrays(4,0,3);g.bindTexture(g.TEXTURE_2D,a);g.bindFramebuffer(g.FRAMEBUFFER,fb);g.uniform2f(d,0,1.4/sh);g.drawArrays(4,0,3);}
g.bindFramebuffer(g.FRAMEBUFFER,null);g.viewport(0,0,w,h);g.useProgram(pf);const U=n=>g.getUniformLocation(pf,n);g.uniform1i(U('t'),0);g.uniform1i(U('b'),1);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,b);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,src);g.uniform2f(U('px'),1/w,1/h);
const q={smooth_:0,glow:0,sat:1,con:1,lift:0,vig:0,grain:0,mono:0,bright:1,seed:1,hi:[1,1,1],lo:[1,1,1],...o};for(const k in q)Array.isArray(q[k])?g.uniform3fv(U(k),q[k]):g.uniform1f(U(k),q[k]);g.drawArrays(4,0,3);g.finish();return cv;}};}

// smooth_ 피부 결, glow 빛 번짐, sat 채도, con 대비, lift 바랜 검정, vig 가장자리 어둡게, grain 입자, bright 밝기, hi/lo 밝은 곳·어두운 곳 색
const LOOKS = {
  none: { name: '원본' },
  soft: { name: '뽀얀', o: { smooth_: .85, glow: .45, bright: 1.16, sat: .94, con: .95, lift: .03, hi: [1.03, 1, .97], lo: [1.03, 1, 1] } },
  hearth: { name: '난롯불', o: { smooth_: .4, glow: .7, sat: .98, con: 1.05, lift: .05, vig: .36, grain: .06, bright: 1.1, hi: [1.07, .99, .84], lo: [1.06, .95, .86] } },
  old: { name: '앨범', o: { smooth_: .3, glow: .5, sat: .62, con: .88, lift: .12, vig: .3, grain: .09, bright: 1.1, hi: [1.04, .99, .84], lo: [.98, 1, .95] } },
  mono: { name: '흑백', o: { smooth_: .3, glow: .4, sat: 0, mono: 1, con: 1.16, lift: .03, vig: .36, grain: .11, bright: 1.08 } },
};
