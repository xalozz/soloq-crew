// Piezas comunes de la infografía: colores, muelles, bolas, cartones, sellos…
const C={noche:'#1b1a40',tinta:'#14122e',crema:'#fff1d6',rojo:'#e63946',vino:'#b3202f',verde:'#0e8a68',pino:'#0a6650',oro:'#ffc531',mostaza:'#f0a800',cielo:'#6fd0f5',rosa:'#ff8fa8',azul:'#2f3fa8',arena:'#f3b562'};
const J=[['ArNOOBal','#19c08f','Ar'],['xALOzZ','#ff7a1a','xA'],['El Desgracias','#8b5cf6','De'],['MoReGank','#1fa8ee','Mo'],['xPeris','#ff5d8f','xP'],['FesAo 11','#d9e021','Fe'],['xPATQ','#4560ff','Pa']];
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),L=(t,a,b)=>cl((t-a)/(b-a)),mix=(a,b,x)=>a+(b-a)*x;
const eo=x=>1-(1-x)**4,ei=x=>x**3,io=x=>x<.5?4*x**3:1-(-2*x+2)**3/2;
const mu=(t,a,d=.5)=>{const u=(t-a)/d;return u<=0?0:u>=2.5?1:1-Math.exp(-5.2*u)*Math.cos(9.5*u)};           // muelle
const golpe=(t,a,n=26)=>t<a?0:n*Math.exp(-(t-a)*11)*Math.sin((t-a)*75);                                      // temblor
const H=(i,s=1)=>{const x=Math.sin(i*127.1+s*311.7)*43758.5;return x-Math.floor(x)};
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),col=(a,b,u)=>{const A=hex(a),B=hex(b);return`rgb(${A.map((v,i)=>Math.round(mix(v,B[i],cl(u))))})`};
const G=(x,y,s,r,c,o=1)=>s<=.001||o<=.001?'':`<g transform="translate(${x.toFixed(2)} ${y.toFixed(2)}) rotate(${r.toFixed(2)}) scale(${s.toFixed(4)})"${o<1?` opacity="${o.toFixed(3)}"`:''}>${c}</g>`;
const R=(x,y,w,h,f,r=0,m='')=>`<rect x="${x}" y="${y}" width="${Math.max(0,w)}" height="${Math.max(0,h)}" rx="${r}" fill="${f}" ${m}/>`;
const O=(x,y,r,f,m='')=>`<circle cx="${x}" cy="${y}" r="${Math.max(0,r)}" fill="${f}" ${m}/>`;
const P=(d,f,m='')=>`<path d="${d}" fill="${f}" ${m}/>`;
const T=(s,x,y,z,f,k='b',an='middle',m='')=>`<text x="${x}" y="${y}" font-size="${z}" fill="${f}" class="${k}" text-anchor="${an}" ${m}>${s}</text>`;
const cv=document.createElement('canvas').getContext('2d'),AN={};
const ancho=(s,z)=>{const k=s+z;if(!AN[k]){cv.font=`${z}px "Bowlby One"`;AN[k]=cv.measureText(s).width}return AN[k]};
// palabra letra a letra: entra a muelle, bota y se va hacia abajo
const pal=(s,x,y,z,f,t,a,b=99,o={})=>{let X=x-(o.izq?0:ancho(s,z)/2),r='';[...s].forEach((c,i)=>{const w=ancho(c,z),e=mu(t,a+i*(o.paso??.025),.42),q=ei(L(t,b+i*.015,b+.28+i*.015));
 if(c!=' '&&e>0&&q<1)r+=G(X+w/2,y-z*.36+(1-e)*(o.de??z*.9)+q*900,Math.max(.01,e),(1-e)*(i%2?25:-25)+q*(i%2?60:-60)+Math.sin(t*5+i*.8)*1.2,(o.som?T(c,z*.05,z*.36+z*.06,z,o.som):'')+T(c,0,z*.36,z,f));X+=w});return r};
const sello=(s,x,y,z,f,t,a,rot=-8,tf='#fff')=>{if(t<a)return'';const u=L(t,a,a+.13),w=ancho(s,z)+z*.9;return G(x,y,mix(2.6,1,eo(u))*(1+.03*Math.sin((t-a)*6)*Math.exp(-(t-a)*2)),rot,R(-w/2,-z*.78,w,z*1.56,f,z*.22)+R(-w/2+z*.12,-z*.66,w-z*.24,z*1.32,'none',z*.14,`stroke="${tf}" stroke-width="${z*.05}"`)+T(s,0,z*.37,z,tf),L(t,a,a+.05))};
// cada jugador es su icono del LoL (out/iconos, los pone info.html en <defs>) con un aro de su color; ['5g','#777'] = icono suelto
const bola=(j,x,y,r,g=0,m={})=>{const[n,c,i]=typeof j=='number'?[j,J[j][1]]:j,q=i?O(0,0,r*.9,'#fff')+T(i,0,r*.3,r*.84,C.tinta):`<use href="#ico${n}" transform="scale(${r*.9})"/>`;return`<g transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) scale(${m.sx??1} ${m.sy??1})">`+
 (m.b?O(0,0,r*1.09,'#fff'):'')+O(0,0,r,c)+`<g transform="rotate(${g})">${q}</g></g>`};
const nombre=(j,x,y,z=34,o=1)=>{const n=J[j][0],w=n.length*z*.66+z*1.1;return G(x,y,1,0,R(-w/2,-z*.8,w,z*1.55,C.tinta,z*.78)+T(n,0,z*.33,z,'#fff','r'),o)};
const fondo=(t,c,c2,tipo=0)=>{let r=R(0,0,1920,1080,c);const d=t*46;if(tipo==0)for(let i=-2;i<16;i++)r+=P(`M${i*170+d%170*2-340} 0h85l-420 1080h-85Z`,c2,'opacity=".5"');
 if(tipo==1)for(let y=0;y<9;y++)for(let x=-1;x<15;x++)r+=O(x*150+(y%2)*75+d%150,y*150-20-d%0.001,26+8*Math.sin(t*4+x+y),c2,'opacity=".5"');
 if(tipo==2){r+='<g transform="translate(960 560) rotate('+t*14+')">';for(let i=0;i<12;i++)r+=`<path d="M0 0L1300 -170V170Z" fill="${c2}" opacity=".55" transform="rotate(${i*30})"/>`;r+='</g>'}return r};
const nieve=(t,n=70,c='#fff')=>{let r='';for(let i=0;i<n;i++){const v=90+H(i)*170,z=4+H(i,2)*10;r+=O((H(i,3)*2100+Math.sin(t*1.3+i)*40+t*30)%2000-40,(H(i,4)*1200+t*v)%1160-40,z,c,`opacity="${.35+H(i,5)*.6}"`)}return r};
const confeti=(t,a,x,y,n=70,f=1)=>{const u=t-a;if(u<0||u>2.6)return'';let r='';for(let i=0;i<n;i++){const g=H(i)*6.283,v=(500+H(i,2)*1100)*f;r+=G(x+Math.cos(g)*v*(1-Math.exp(-2.4*u))/2,y+Math.sin(g)*v*(1-Math.exp(-2.4*u))/2+520*u*u,1,u*(300+H(i,3)*600),R(-14,-8,28,16*Math.abs(Math.cos(u*9+i)),[C.oro,C.rosa,C.cielo,'#fff',C.rojo,'#19c08f'][i%6],3),1-L(u,1.7,2.6))}return r};
const anillo=(t,a,x,y,c='#fff',m=500)=>{const u=L(t,a,a+.45);return u<=0||u>=1?'':O(x,y,eo(u)*m,'none',`stroke="${c}" stroke-width="${(1-u)*Math.min(46,m*.16)}"`)};
let K;const ORDEN={ArNOOBal:[7,20,2,11,19,18,21,0,3,8,24,22,4,10,17,15,9,14,5,1,6],xALOzZ:[9,20,24,19,22,2,10,18,14,13,6,15,4,16,11,17,0,1,5,23,3,7,8,21]};
// cartón de verdad: st = segundo en que cae cada sello, en el orden real
const carton=(q,x,y,lado,t,a,st,rot=0,c='#19c08f')=>{const e=mu(t,a,.5);if(e<=0)return'';const h=lado/5,p=h*.06;let r=R(-lado/2-h*.2,-lado/2-h*.85,lado+h*.4,lado+h*1.05,C.tinta,h*.22,'opacity=".25" transform="translate(14 18)"')+R(-lado/2-h*.2,-lado/2-h*.85,lado+h*.4,lado+h*1.05,C.crema,h*.22)+P(`M${-lado/2-h*.2} ${-lado/2-h*.08}V${-lado/2-h*.63}q0 ${-h*.22} ${h*.22} ${-h*.22}H${lado/2-h*.02}q${h*.22} 0 ${h*.22} ${h*.22}V${-lado/2-h*.08}Z`,c)+T(q,0,-lado/2-h*.27,h*.42,'#fff');
 let en='';for(let i=0;i<25;i++){const X=-lado/2+(i%5+.5)*h,Y=-lado/2+((i/5|0)+.5)*h,k=i==12?-9:(st[ORDEN[q].indexOf(i)]??1e9),w=mu(t,a+.12+(i%5+(i/5|0))*.03,.35),on=t>=k;
  let g=R(-h/2+p,-h/2+p,h-2*p,h-2*p,on?c:'#ead9b8',h*.14)+T(K[q][i].ico,0,h*.17,h*.46,'#000','e','middle',on?'':'opacity=".45"');
  if(on&&t-k<.5){const s=1+.55*Math.exp(-(t-k)*13)*Math.cos((t-k)*18);en+=G(X,Y,s,0,g+R(-h/2+p,-h/2+p,h-2*p,h-2*p,'#fff',h*.14,`opacity="${Math.exp(-(t-k)*10)}"`))+anillo(t,k,X,Y,'#fff',h*.85)}else r+=G(X,Y,w,0,g)}
 return G(x,y,e,rot+(1-e)*-30,r+en)};
const reloj=(x,y,r,min,rot=0)=>{let g=O(r*.05,r*.07,r*1.1,'#0003')+O(0,0,r*1.1,C.rojo)+O(0,0,r*.94,C.crema);for(let i=0;i<12;i++)g+=`<rect x="${-r*.025}" y="${-r*.86}" width="${r*.05}" height="${i%3?r*.08:r*.17}" rx="${r*.02}" fill="${C.tinta}" transform="rotate(${i*30})"/>`;
 return G(x,y,1,rot,P(`M${-r*.75} ${-r*.95}a${r*.32} ${r*.32} 0 0 1 ${r*.5} ${-r*.32}Z`,C.oro)+P(`M${r*.75} ${-r*.95}a${r*.32} ${r*.32} 0 0 0 ${-r*.5} ${-r*.32}Z`,C.oro)+g+`<rect x="${-r*.05}" y="${-r*.52}" width="${r*.1}" height="${r*.6}" rx="${r*.05}" fill="${C.tinta}" transform="rotate(${min/2})"/><rect x="${-r*.035}" y="${-r*.78}" width="${r*.07}" height="${r*.88}" rx="${r*.035}" fill="${C.rojo}" transform="rotate(${min*6})"/>`+O(0,0,r*.09,C.tinta))};
const hoja=(x,y,s,rot,n,c=C.rojo)=>G(x,y,s,rot,R(-206,-226,440,500,'#0003',36)+R(-220,-250,440,500,'#fff',36)+P('M-220 -110V-214q0 -36 36 -36H184q36 0 36 36V-110Z',c)+T('DICIEMBRE',0,-155,58,'#fff')+T(n,0,n>9?170:185,n>9?250:300,C.tinta)+O(-110,-250,20,C.tinta)+O(110,-250,20,C.tinta)+R(-120,-292,20,60,'#cfcfe0',10)+R(100,-292,20,60,'#cfcfe0',10));
const trofeo=(x,y,s,r)=>G(x,y,s,r,P('M-120 -150H-190Q-200 -20 -90 0M120 -150H190Q200 -20 90 0','none',`stroke="${C.mostaza}" stroke-width="30"`)+P('M-130 -190H130Q130 40 0 60Q-130 40 -130 -190Z',C.oro)+P('M30 -190H130Q130 40 0 60Q60 0 30 -190Z',C.mostaza)+R(-150,-210,300,40,'#ffe08a',14)+R(-22,50,44,70,C.mostaza)+R(-90,115,180,36,C.oro,8)+R(-120,150,240,60,C.tinta,10)+T('1',0,-40,120,'#fff'));
const luna=(x,y,r)=>O(x,y,r,'#ffe9a8')+O(x-r*.3,y-r*.2,r*.18,'#f1d27c')+O(x+r*.3,y+r*.25,r*.24,'#f1d27c')+O(x+r*.15,y-r*.45,r*.11,'#f1d27c');
const estrellas=t=>{let r='';for(let i=0;i<46;i++)r+=O(H(i)*1920,H(i,2)*760,2+H(i,3)*4+1.5*Math.sin(t*4+i),'#fff','opacity=".8"');return r};
const zeta=(t,x,y)=>[0,1,2].map(i=>{const u=(t*.8+i/3)%1;return G(x+u*130+Math.sin(u*7)*16,y-u*210,.5+u*.9,-12+u*24,T('Z',0,0,80,'#fff'),Math.sin(u*Math.PI))}).join('');
const gira=(c,t,a,b,z0=1,z1=1.06)=>{const z=mix(z0,z1,L(t,a,b));return`<g transform="translate(960 540) scale(${z}) translate(-960 -540)">${c}</g>`};
// gráfica de oro
const curva=x=>x<.34?-Math.sin(x/.34*Math.PI/2)*250:x<.5?-250+io((x-.34)/.16)*520:x<.68?270+Math.sin((x-.5)/.18*Math.PI)**2*36:270-ei(cl((x-.68)/.3))*900;
const X7=i=>960+(i-3)*258;
const mini=(x,y,l,t,a,c,lleno)=>{const h=l/5;let r='';for(let i=0;i<25;i++){const e=mu(t,a+(i%5+(i/5|0))*.035,.35),k=lleno(i);r+=G(x-l/2+(i%5+.5)*h,y-l/2+((i/5|0)+.5)*h,e*(k>0?1+.4*Math.exp(-k*12):1),0,R(-h*.43,-h*.43,h*.86,h*.86,k>0||i==12?c:'#fff',h*.16))}return r};

Object.assign(ORDEN,{MoReGankFr3man:[8,9,10,16,1,15,24,11,7,14,21,19,23,18,6,0],'El Desgracias v2':[11,14,15,17,5,0,6,24,4,1,10,8,19,21,7,18,16,2,20,13,22,23,9],xPeris:[17,15,2,8,4,10,11,24,18,19,14,0,22,20,6,1]});
const em=(i,x,y,z,o=1,g=0)=>G(x,y,1,g,T(i,0,z*.36,z,'#000','e'),o);
const cuenta=(n,x,y,z,f,t,k,som=C.tinta)=>G(x,y,1+.4*Math.exp(-Math.max(0,t-k)*11)*(t>k),0,T(n,z*.04,z*.36+z*.04,z,som)+T(n,0,z*.36,z,f));
// casillas en fila: n huecos, llenas hasta «v»
const huecos=(n,v,x,y,w,cols,ic,t,a,c='#19c08f')=>{let r='';for(let i=0;i<n;i++){const e=mu(t,a+i*.012,.3),on=i<v,X=x+(i%cols-(cols-1)/2)*w,Y=y+(i/cols|0)*w;r+=G(X,Y,e*(on&&v-i<1.6?1.12:1),0,R(-w*.43,-w*.43,w*.86,w*.86,on?c:'#00000030',w*.16)+(on?T(ic,0,w*.2,w*.54,'#000','e'):''))}return r};
const izq=(t,k,A,B)=>{const s=io(L(t,k,k+.32));return s<=0?A():s>=1?B():`<g transform="translate(${-s*1920} 0)">${A()}</g><g transform="translate(${(1-s)*1920} 0)">${B()}</g>`};

// disco rayado: en «k» la escena se congela y pierde el color; solo sigue un acercamiento muy lento
const rayado=(t,k,d)=>{const u=t-k;return u<0?d(t):`<g style="filter:grayscale(${L(u,0,.12).toFixed(3)}) brightness(${(1-.14*L(u,0,.12)).toFixed(3)})">${G(960,540,1+.03*Math.min(u,3),0,G(-960,-540,1,0,d(k)))}</g>`};
// Escenas hechas con los segundos de una toma vieja, movidas a los de una nueva: M=[[segundo nuevo,segundo viejo],…] (lo escribe monta.py)
const remapea=(es,M)=>{const tr=(x,p,q)=>{let i=0;while(i<M.length-2&&x>=M[i+1][p])i++;const A=M[i],B=M[i+1];return x<M[0][p]?x-M[0][p]+M[0][q]:x>B[p]?x-B[p]+B[q]:A[q]+(x-A[p])*(B[q]-A[q])/(B[p]-A[p])};return es.map(e=>({...e,a:tr(e.a,1,0),d:t=>e.d(tr(t,0,1))}))};
