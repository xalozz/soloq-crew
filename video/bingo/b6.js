// Bloque 6: la gala de los fracasos
const telon=(t,ab)=>{let r='';for(const q of[0,1])for(let i=0;i<7;i++){const w=138,x=q?1920-(i+1)*w*(1-ab*.86)-0:i*w*(1-ab*.86);r+=R(x,-10,w*(1-ab*.86)+2,1100,i%2?'#b3202f':'#d12c3c')}for(let i=0;i<10;i++)r+=P(`M${i*192} -10h192v90q-96 90 -192 0Z`,i%2?'#e63946':'#c42836');return r+R(0,-10,1920,34,C.oro)};
const gala=(t)=>R(0,0,1920,1080,'#2a1140')+[0,1,2].map(i=>P(`M${[200,960,1720][i]} -60L${[700,960,1220][i]-260+Math.sin(t*1.6+i*2)*220} 1080h520Z`,'#fff','opacity=".09"')).join('')+P('M0 900Q960 800 1920 900V1080H0Z','#4b2168')+Array.from({length:26},(_,i)=>O(40+i*75,1045,13,Math.sin(t*9+i*1.7)>0?C.oro:'#7a5a20')).join('');
const premio=(t,s,a)=>G(960,150,mu(t,a,.45),0,P('M-700 -60H-560V60H-700L-660 0Z','#c08a00')+P('M700 -60H560V60H700L660 0Z','#c08a00')+R(-600,-76,1200,152,C.oro,20)+T(s,0,32,s.length>24?58:s.length>18?68:88,C.tinta));
const B6a=[
{a:0,w:3,d:t=>{ // no hemos venido a hablar de los que ganaron
 const c=io(L(t,1.35,2.1)),o=io(L(t,2.5,3.1));let r=t<2.3?fondo(t,C.oro,C.mostaza,2)+[[1,960,470],[2,520,600],[0,1400,680]].map(([j,x,y])=>R(x-190,y+120,380,700,'#fff',20)+bola(j,x,y,125,Math.sin(t*4+j)*8)).join(''):gala(t)+pal('GALA DE LOS',960,440,150,'#fff',t,2.95)+pal('FRACASOS',960,670,225,C.oro,t,3.6,99,{som:C.rojo});
 return r+(t<2.3?`<g>${telon(t,1-c)}</g>`:telon(t,o))}},
{a:4.7,w:2,d:t=>{ // premio «por uno»
 const v=Math.floor(L(t,9.0,10.45)*29.01);let r=gala(t)+premio(t,'PREMIO «POR UNO»',4.8);if(t<7.05)return r+bola(3,960,520,190*mu(t,4.95,.45),Math.sin(t*4)*8,{b:1})+(t>5.6?nombre(3,960,800,52):'');
 r+=huecos(30,v,960,330,142,10,'💥',t,7.1,'#19c08f')+cuenta((t<8.9?30:v),960,860,250,'#fff',t,t<8.9?7.94:10.42);return r+(t>10.45?G(960+4.5*142,330+284,1,0,R(-61,-61,122,122,'none',20,`stroke="${Math.sin(t*20)>0?C.rojo:'#fff'}" stroke-width="12"`)):'')}}];
const B6c=[{a:0,w:1,x:960,y:540,d:t=>{ // cuarenta minutos: dos se quedan a las puertas y xPeris la saca al final
 let r=gala(t)+premio(t,'PREMIO AL CRONÓMETRO',.05);if(t<3.55)return r+G(960,610,mu(t,.45,.45),Math.sin(t*5)*2,R(-30,-330,60,70,C.tinta,10)+O(0,0,270,C.rojo)+O(0,0,232,C.crema)+T(t<2.5?'':'40:00',0,38,120,C.tinta)+`<rect x="-7" y="-215" width="14" height="${t<2.5?235:60}" rx="7" fill="${C.rojo}" transform="rotate(${t*300})"/>`);
 const z=eo(L(t,11.5,11.95)),w=L(t,11.5,12.75);r+=G(1607,580,1,0,R(-7,-310,14,620,'#fff',0,t>11.6?'opacity=".45"':''))+T('40:00',1607,945,60,C.oro);
 [[6,'38:27',.80,3.68,4.85],[5,'38:57',.88,5.42,7.3],[4,'39:09',.945,7.98,9.5]].forEach(([j,x,f,k,q],i)=>{const u=eo(L(t,k,q)),y=370+i*205,F=i==2?mix(f*u,1.13,z):f*u,s=Math.round(mix(2349,2512,w)),X=i==2&&w>0?(s/60|0)+':'+String(s%60).padStart(2,'0'):x;r+=R(250,y-14,1350,28,'#ffffff22',14)+(t>k?R(250,y-14,1350*F,28,J[j][1],14)+bola(j,250+1350*F,y,82*(i==2?1+.35*Math.exp(-Math.max(0,t-11.6)*5)*(t>11.6):1),F*720,{b:1})+(t>q-.6?G(250+1350*F-250-85*z*(i==2),y-62,mu(t,q-.6,.35)*(i==2?1+.25*w:1),0,T(X,0,22,72,i==2&&w==1?C.oro:'#fff')):''):'')});
 r+=confeti(t,11.62,1660,780,90,1.3);
 const h=mu(t,10.25,.4)*(1-io(L(t,11.2,11.48)));return h>.01?r+R(0,0,1920,1080,'#1a0a2a',0,`opacity="${.7*Math.min(1,h)}"`)+hoja(960,570,1.35*h,-4+Math.sin(t*5)*2,30):r}},
{a:13.7,w:2,d:t=>{ // el premio, para los otros dos
 const e=i=>mu(t,15.0+i*.16,.42);let r=gala(t)+premio(t,'PREMIO AL CRONÓMETRO',-9);if(t<15.0)return r+em('🏆',960,590+Math.sin(t*6)*12,430*Math.max(.01,mu(t,13.95,.45)));
 return r+[[6,620,'38:27'],[5,1300,'38:57']].map(([j,x,m],i)=>{const u=eo(L(t,15.0,15.35));return bola(j,x,650+(1-Math.min(1,e(i)))*600,165,Math.sin(t*6+i)*8,{b:1})+em('🏆',mix(960,x,u),mix(590,370,u)-Math.abs(Math.sin(t*7+i))*16,mix(430,230,u))+G(x,910,e(i),0,T(m,0,30,100,C.oro))}).join('')+confeti(t,15.3,960,420,80)}}];
const B6t=[{a:0,w:2,d:t=>izq(t,7.75,()=>{ // trabajo en equipo: también Morgank Freeman
 const v=Math.floor(L(t,6.2,7.1)*16.01);let r=gala(t)+premio(t,'PREMIO AL TRABAJO EN EQUIPO',.05);if(t<3.45)return r+bola(3,960,540,190*mu(t,1.3,.45),Math.sin(t*4)*8,{b:1})+nombre(3,960,820,52)+(t>2.7?em('🏆',620,560,230*mu(t,2.75,.4))+em('🏆',1300,560,230*mu(t,2.9,.4)):'');
 return r+huecos(25,v,760,330,142,5,'🫶',t,3.5,'#19c08f').replace(/^/,'')+cuenta(t<6.2?25:v,1450,540,330,'#fff',t,t<6.2?4.2:7.1)+T('ASISTENCIAS',1450,790,78,C.oro)},()=>{ // la kill se la lleve otro
 const u=eo(L(t,9.7,10.15));let r=fondo(t,'#1fa8ee','#1997d9',1);[[4,300,760],[5,620,820],[6,1300,820],[0,1620,760]].forEach(([j,x,y])=>r+=bola(j,mix(x,x+(x<960?70:-70),L(t,8.4,9.4)),y-Math.abs(Math.sin(t*6+j))*20,105,Math.sin(t*3+j)*10,{b:1}));
 r+=em('💀',mix(960,960,u),mix(520,330,u)+Math.sin(t*6)*10,mix(230,250,u))+(t>9.6?bola(3,960,mix(1300,570,u),165,mix(200,0,u),{b:1})+sello('¡MÍA!',960,850,120,C.rojo,t,10.12,-6):'');return r})}];
const B6g=[
{a:0,w:3,d:t=>{ // el premio gordo: 164 partidas, cero cuádruples
 const N=window.PARTIDAS_NACHO||164,n=Math.round(eo(L(t,1.7,3.0))*N);let r=gala(t)+premio(t,'EL PREMIO GORDO',.05);if(t<1.68)return r+bola(0,960,560,220*mu(t,.95,.45),Math.sin(t*4)*8,{b:1})+nombre(0,960,860,54);
 r+=cuenta(n,545,540,345,'#fff',t,2.9)+T('PARTIDAS',545,770,100,C.oro);return r+(t>3.8?G(1370,540,mu(t,3.9,.42),3,R(-230,-260,500,560,'#0005',40)+R(-250,-280,500,560,'#fff',40)+T('✋',0,20,280,'#000','e',)+T('CUÁDRUPLES',0,215,60,C.tinta)):'')+(t>4.65?sello('CERO',1370,520,230,C.rojo,t,4.72,-10):'')}},
{a:5.34,w:1,x:960,y:540,d:t=>izq(t,10.75,()=>{ // cincuenta y tres campeones
 const v=Math.floor(L(t,8.2,9.8)*53.01);let r=fondo(t,'#0f9d74','#0c8c66',0);if(t<7.6)return r+bola(0,500,540,170,Math.sin(t*4)*8,{b:1})+G(1270,520,mu(t,6.3,.42),4,R(-280,-250,600,540,'#0003',40)+R(-300,-270,600,540,'#fff',40)+T('🆕',0,60,280,'#000','e')+T('CAMPEÓN NUEVO',0,195,52,C.tinta))+sello('NO',1270,480,260,C.rojo,t,6.9,-10);
 for(let i=0;i<53;i++)r+=G(106+(i%18)*100.5,200+(i/18|0)*130,mu(t,7.62+i*.008,.3),0,R(-45,-56,90,112,i<v?'#fff':'#0003',16)+(i<v?T('✓',0,24,68,'#19a37a','r'):''));return r+cuenta(v,960,790,400,'#fff',t,9.8)},()=>izq(t,13.88,()=>{ // cambiar de juego
 const G2=['⚽','🏎️','🎣','♟️','🎳','🃏'],i=Math.floor(Math.max(0,t-12.45)/.21)%6;let r=fondo(t,'#5a2fc2','#4f27b0',2);if(t<12.4){for(let y=0;y<3;y++)r+=R(420,330+y*240,1080,22,'#8a4b2a',8);return r+em('🕸️',560,220,170)+em('🕸️',1380,690,150)+pal('0 CAMPEONES',960,980,120,'#fff',t,10.95)}
 return r+G(960,560,1,0,P('M-430 -110Q-430 -260 -270 -260H270Q430 -260 430 -110L480 190Q480 330 360 290L230 130H-230L-360 290Q-480 330 -480 190Z','#fff')+R(-290,-120,130,44,C.tinta,10)+R(-247,-163,44,130,C.tinta,10)+O(240,-130,30,C.rojo)+O(300,-70,30,C.oro)+O(180,-70,30,'#1fa8ee'))+G(960,500,1+.3*Math.exp(-(((t-12.45)%.21))*18),0,T(G2[i],0,80,220,'#000','e'))+pal('CAMBIAR DE JUEGO',960,1000,120,C.oro,t,12.7)},()=>{ // Teyeno no jugó
 let r=R(0,0,1920,1080,'#23232e')+P('M960 -40L560 1080H1360Z','#fff','opacity=".08"');return r+bola(['7g','#8b8b98'],960,560,190,-20+Math.sin(t*1.5)*3)+zeta(t,1090,420)+pal('0 PARTIDAS',960,940,130,'#fff',t,14.44)}))}];
