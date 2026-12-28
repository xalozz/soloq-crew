// Bloque 4: la remontada. Segundos de palabras-A.json (la mezcla A, sin el bloque 3)
// marcador partido: Nacho a la izquierda, Cháloz a la derecha
const duelo=(t,n1,n2,a,k1=-9,k2=-9)=>{const e=eo(L(t,a,a+.35));return G(-960*(1-e),0,1,0,P("M0 0H1040L880 1080H0Z","#0f9d74")+bola(0,430,330+Math.sin(t*5)*10,130,Math.sin(t*3)*10,{b:1})+nombre(0,430,520,44)+G(430,790,1+.5*Math.exp(-Math.max(0,t-k1)*11)*(t>k1),0,T(n1,10,140,360,C.tinta)+T(n1,0,130,360,"#fff")))+G(960*(1-e),0,1,0,P("M1040 0H1920V1080H880Z","#ff7a1a")+bola(1,1490,330+Math.sin(t*5+2)*10,130,Math.sin(t*3+1)*10,{b:1})+nombre(1,1490,520,44)+G(1490,790,1+.5*Math.exp(-Math.max(0,t-k2)*11)*(t>k2),0,T(n2,10,140,360,C.tinta)+T(n2,0,130,360,"#fff")))+P("M1026 0h28L894 1080h-28Z","#fff")};
// ficha de campeón: símbolo y nombre, sin ilustración
const ficha=(n,ic,c,x,y,s,r=0)=>G(x,y,s,r,R(-164,-204,356,436,"#0003",34)+R(-178,-218,356,436,"#fff",34)+R(-154,-194,308,290,c,24)+T(ic,0,15,190,"#000","e")+T(n,0,176,n.length>6?52:66,C.tinta));
const B4=[
{a:40.02,w:1,x:1300,y:800,d:t=>{ // alguien venía por detrás
 const o=L(t,41.9,43.3),e=io(L(t,42.1,44.0));let r=R(0,0,1920,1080,col('#ff9d6b','#2a1c4d',o))+O(1500,mix(420,960,o),170,col('#ffe08a','#e0533d',o))+P('M0 720L300 430L560 700L860 380L1200 720L1500 500L1920 760V1080H0Z',col('#d4617a','#1d1540',o))+R(0,790,1920,300,col('#5b3a78','#0f0b26',o));for(let i=-1;i<12;i++)r+=R(i*200+40,925,110,16,'#fff',8,'opacity=".5"');
 r+=P(`M1390 840L${mix(1500,1900,o)} 850L1390 865Z`,'#0003')+bola(0,1330,740,120,-20+(t>43.4?golpe(t,43.44,14):0))+(t<43.4?zeta(t,1400,620):pal('!',1330,590,190,C.oro,t,43.44))+nombre(0,1330,905,36);
 const bx=mix(-420,400,e);if(e>0)r+=P(`M${bx} 830L1240 800V860L${bx} 865Z`,'#000','opacity=".35"')+bola(t>=44.28?1:['x',col('#1a1230','#ff7a1a',L(t,43.7,44.1)),'?'],bx,570,290,e*360);return gira(r,t,40,44.6,1,1.09)}},
{a:44.72,w:2,d:t=>{ // Cháloz había empezado perdiendo
 let r=fondo(t,C.vino,'#8f2025',0)+T('LP',1700,170,90,'#fff','b','middle','opacity=".35"');const u=eo(L(t,44.8,46.1)),pt=[[120,260],[420,330],[640,300],[900,560],[1120,520],[1430,820]];let d='M120 260';const n=u*5;for(let i=1;i<6;i++){const v=cl(n-i+1);if(v>0)d+=`L${mix(pt[i-1][0],pt[i][0],v)} ${mix(pt[i-1][1],pt[i][1],v)}`}
 const q=d.slice(1).split('L').pop().split(' ').map(Number);r+=P(d,'none',`stroke="#fff" stroke-width="22" stroke-linejoin="round" stroke-linecap="round"`)+bola(1,q[0],q[1]-20,100,u*500)+nombre(1,q[0],q[1]+120,36)+sello('PERDIENDO',1240,300,130,C.tinta,t,45.72,-7);return gira(r,t,44.7,46.4)}},
{a:46.3,w:1,x:560,y:560,d:t=>{ // tres casillas en una partida, y una era tirarla
 const m=io(L(t,49.7,50.1)),n=[47.3,47.42,47.54];let r=fondo(t,'#ff9a3c','#f58a26',2)+carton('xALOzZ',mix(620,470,m),600,660,t,46.35,n,-3,C.tinta.replace('14122e','d9480f'));
 r+=G(1370,430,1+.4*Math.exp(-Math.max(0,t-47.3)*8)*(t>47.3),0,t>47.0&&t<49.75?T('+3',10,140,420,C.tinta)+T('+3',0,130,420,'#fff'):'')+(t<49.75?pal('EN UNA SOLA PARTIDA',1410,790,60,C.tinta,t,47.6):'');
 if(m>0)r+=G(1330,540,mu(t,49.75,.5),mix(-10,2,m),R(-330,-250,690,560,'#0003',40)+R(-350,-270,690,560,'#fff',40)+T('🎁',0,20,230,'#000','e')+T('TIRAR UNA GANADA',0,150,58,C.tinta)+T('–5.000 DE ORO',0,225,44,C.rojo));
 r+=sello('¡TIRADA!',1330,540,170,C.rojo,t,51.0,-12);return r}},
{a:51.58,w:3,d:t=>{ // con Arnúbal en su equipo, que también la tachó
 const j=io(L(t,52.1,52.7)),g=mix(700,205,j);let r=fondo(t,C.azul,'#26348f',1);const by=560+Math.abs(Math.sin(t*5))*-26;
 r+=bola(1,960-g,by,180,-g*.5)+bola(0,960+g,by,180,g*.5)+nombre(1,960-g,820,44)+nombre(0,960+g,820,44);
 r+=t>53.5?G(960,330,mu(t,53.5,.4),-4,T('🎁',-205,60,150,'#000','e')+T('🎁',205,60,150,'#000','e')):'';r+=sello('✓',755,300,90,'#19c08f',t,53.84,-10)+sello('✓',1165,300,90,'#19c08f',t,54.1,8);
 r+=pal('NADA UNE MÁS',960,1010,130,C.oro,t,54.78);for(let i=0;i<9;i++){const u=(t-54.7-i*.08)/1.3;if(u>0&&u<1)r+=G(960+(H(i)-.5)*700,700-u*620,.6+H(i,2)*.9,Math.sin(u*6+i)*20,P('M0 20C-60 -30 -40 -80 0 -50C40 -80 60 -30 0 20Z','#ff5d8f'),1-u)}return gira(r,t,51.6,56.2)}},
{a:56.02,w:2,d:t=>{ // nueve de diciembre: cuatro casillas en menos de cuatro horas
 const c=[[57.3,'🤝','70 % KP'],[59.3,'🔥','3 SEGUIDAS'],[60.55,'🚀','5 SEGUIDAS'],[62.0,'✋','CUÁDRUPLE']],s=io(L(t,56.75,57.05)),f=L(t,56.9,63.6);let r=fondo(t,'#ff7a1a','#ee6a0b',0);
 r+=hoja(mix(960,190,s),mix(560,250,s),mix(1.3,.55,s)*mu(t,56.05,.45),-4,9);
 c.forEach(([k,i,x],n)=>{const e=mu(t,k,.42),X=330+n*420,z=1+.25*Math.exp(-Math.max(0,t-k)*9);if(e>0)r+=G(X,590,e*z,(1-e)*-40+(n%2?2:-2),R(-168,-178,364,400,'#0003',34)+R(-182,-192,364,400,'#fff',34)+R(-158,-168,316,250,'#19c08f',24)+T(i,0,10,160,'#000','e')+T(x,0,155,46,C.tinta))+anillo(t,k,X,590,'#fff',330)});
 r+=s>0?R(420,215,1320,34,'#0003',17)+R(420,215,1320*f,34,'#fff',17)+O(420+1320*f,232,40,C.tinta)+T('19:14',420,180,54,'#fff')+T('23:02',1740,180,54,'#fff','b','middle',`opacity="${L(t,63.0,63.4)}"`):'';
 r+=sello('MENOS DE 4 HORAS',960,935,110,C.tinta,t,63.2,-3);return r}},
{a:64.3,w:3,d:t=>duelo(t,16,t<64.95?15:16,64.3,-9,64.95)+sello('EMPATE',960,575,118,C.tinta,t,64.62,-8)},
{a:65.56,w:1,x:960,y:540,d:t=>{ // dieciséis de diciembre: perder también vale
 const v=t>67.9;let r=fondo(t,v?'#19a37a':C.vino,v?'#148c68':'#8f2025',v?2:0);r+=hoja(330,560,.95*mu(t,65.6,.45),-5,16)+(t<67.95?G(1220,520,1,golpe(t,66.92,8),pal('DERROTA',1220-1220,60,230,'#fff',t,66.86,99,{som:C.tinta})):'');
 if(v)r+=G(1220,520,mu(t,67.95,.45),3,R(-300,-250,640,560,'#0003',40)+R(-320,-270,640,560,'#fff',40)+R(-290,-240,580,370,'#ff7a1a',28)+T('📅',0,30,250,'#000','e')+T('3 DÍAS JUGANDO',0,220,64,C.tinta))+sello('TACHADA',1220,480,150,C.rojo,t,68.05,-12)+confeti(t,68.05,1220,480,60);return r}},
{a:69.3,w:2,d:t=>duelo(t,18,t<69.95?17:18,69.3,-9,69.95)+sello('EMPATE',960,575,118,C.tinta,t,69.62,-8)},
{a:70.44,w:3,d:t=>{ // tres horas después subió de división
 const s=eo(L(t,71.35,72.2)),y=mix(0,1080,s);let r=`<g transform="translate(0 ${y})">`+R(0,-1100,1920,2200,'#0b7f5f');for(let i=-3;i<4;i++)r+=R(0,i*360,1920,10,'#fff',0,'opacity=".25"');
 r+=T('ESMERALDA IV',960,880,120,'#fff','b','middle','opacity=".55"')+R(0,0,1920,14,C.oro)+T('ESMERALDA III',960,-190,170,'#fff')+'</g>';for(let i=0;i<7;i++){const u=(t*1.7+i/7)%1;r+=G(180+i*260,1180-u*1300,1,0,P('M0 -70L70 10H30V80H-30V10H-70Z','#fff'),.18)}
 r+=bola(1,960,mix(660,540,s)+Math.sin(t*9)*8,150,mix(0,720,s))+(t>72.0?confeti(t,72.05,960,540,80,1.3)+anillo(t,72.05,960,540,C.oro,900):'');r+=t<71.4?pal('3 HORAS DESPUÉS',960,300,110,C.oro,t,70.5,71.2):'';return r}},
{a:72.68,w:9,d:t=>G(golpe(t,72.76,36),golpe(t,72.77,24),1,0,fondo(t,'#ff7a1a','#ee6a0b',2)+anillo(t,72.76,960,540,'#fff',1200)+pal('19',960,830,760,'#fff',t,72.68,99,{som:C.tinta,paso:.05}))},
{a:73.42,w:1,x:960,y:900,d:t=>{ // Arnúbal mira hacia arriba
 const e=eo(L(t,74.1,75.2)),m=io(L(t,76.7,77.4));let r=R(0,0,1920,1080,C.cielo);for(let i=0;i<6;i++)r+=G((i*420+t*40)%2300-200,150+H(i)*380,.8+H(i,2)*.6,0,O(-70,0,60,'#fff')+O(0,-28,80,'#fff')+O(80,0,58,'#fff')+R(-120,0,250,58,'#fff',29),.85);
 const a=mix(480,640,e),b=mix(560,420,e);r+=R(330,1080-b+90,440,900,'#19c08f',24)+R(1150,1080-a+90,440,900,'#ff7a1a',24)+T('18',550,1080-b+250,130,'#fff')+T('19',1370,1080-a+250,150,'#fff')+bola(1,1370,1080-a-40+Math.sin(t*6)*6,130,Math.sin(t*4)*8)+bola(0,550,1080-b-40,130,mix(0,-32,m));
 if(m>0)r+=P(`M690 ${1080-b-110}Q900 ${1080-b-260} ${mix(700,1190,m)} ${mix(1080-b-130,1080-a-60,m)}`,'none',`stroke="${C.tinta}" stroke-width="14" stroke-dasharray="6 34" stroke-linecap="round"`);
 r+=pal('POR PRIMERA VEZ',960,150,110,C.tinta,t,74.1);return gira(r,t,73.4,78)}},
{a:77.9,w:2,d:t=>{ // el diecinueve jugaron juntos
 const g=mix(760,175,io(L(t,78.7,79.3)));let r=fondo(t,'#7b4fe0','#6c40d4',1)+hoja(330,300,.62*mu(t,77.95,.45),-6,19);const y=590-Math.abs(Math.sin((t-79.3)*7))*(t>79.3?70:0);
 r+=bola(0,960-g,y,165,g*.6)+bola(1,960+g,y,165,-g*.6)+R(560,770,800,40,'#0002',20)+sello('VICTORIA',960,930,150,C.oro,t,80.0,-4,C.tinta)+confeti(t,80.0,960,560,80,1.2);return gira(r,t,77.9,80.7)}},
{a:80.62,w:1,x:520,y:540,d:t=>{ // diez cero con Diana y casilla del dúo
 const s=io(L(t,82.95,83.3));let r=`<g transform="translate(${-s*1920} 0)">`+fondo(t,'#0f9d74','#0b8a65',0)+ficha('DIANA','🌙','#bcd3ff',430,560,1.25*mu(t,80.7,.45),-5)+bola(0,1690,230,100,Math.sin(t*4)*12,{b:1})+pal('10/0',1230,680,400,'#fff',t,81.68,99,{som:C.tinta})+(t>82.0?T('KILLS / MUERTES',1230,850,70,C.oro):'')+'</g>';
 if(s>0)r+=`<g transform="translate(${(1-s)*1920} 0)">`+fondo(t,'#ff7a1a','#ee6a0b',0)+carton('xALOzZ',1300,590,650,t,82.9,Array(19).fill(-1).concat([84.0]),3,'#d9480f')+bola(1,430,430,140,Math.sin(t*4)*12,{b:1})+pal('EN DÚO',430,790,150,'#fff',t,84.0,99,{som:C.tinta})+'</g>';return r}},
{a:84.68,w:3,d:t=>{ // fue bonito, fue precioso, duró un día
 const c=t>=87.02;let r=c?R(0,0,1920,1080,'#4b4a5e'):fondo(t,'#ff9db3','#ff8ba5',2);const k=L(t,87.05,87.5);
 if(!c)for(let i=0;i<16;i++){const u=(t*.35+H(i))%1;r+=G(H(i,2)*1920,1150-u*1300,.7+H(i,3)*1.2,Math.sin(t*3+i)*18,P('M0 40C-90 -30 -60 -100 0 -60C60 -100 90 -30 0 40Z','#fff'),.6)}
 r+=G(960,480,c?1:1+.05*Math.sin(t*10),0,[-1,1].map(q=>G(q*ei(k)*260,ei(k)*160,1,q*k*24,P(q<0?'M0 330C-460 60 -360 -330 0 -140L-50 0L40 90L-30 190Z':'M0 330C460 60 360 -330 0 -140L-50 0L40 90L-30 190Z',c?'#7a7990':C.rojo)+bola(q<0?0:1,q*150,10,105,q*8))).join(''));
 r+=t<85.55?pal('BONITO',960,1010,150,C.tinta,t,85.2):c?'':pal('PRECIOSO',960,1010,170,C.rojo,t,86.0,99,{som:'#fff'});r+=sello('DURÓ UN DÍA',960,900,150,C.tinta,t,87.1,-5);return r}},
{a:87.66,w:2,d:t=>{ // el veinte jugó trece partidas
 let r=fondo(t,C.noche,'#25245a',0)+hoja(300,560,.95*mu(t,87.7,.45),-5,20);const n=Math.min(13,Math.max(0,Math.floor((t-88.65)/.055)));for(let i=0;i<13;i++){const e=mu(t,88.65+i*.055,.35);r+=G(720+(i%5)*245,300+(i/5|0)*240,e,(1-e)*60,R(-98,-90,208,196,'#0004',28)+R(-104,-98,208,196,i%2?'#ff7a1a':C.oro,28)+T(i+1,0,42,110,i%2?'#fff':C.tinta))}
 if(t>=90.14)r=G(golpe(t,90.22,36),golpe(t,90.23,24),1,0,fondo(t,C.oro,C.mostaza,2)+anillo(t,90.22,960,540,'#fff',1200)+pal('¡13!',960,820,720,C.rojo,t,90.12,99,{som:C.tinta,paso:.03}));return r}},
{a:90.74,w:3,d:t=>{ // Milio, dos casillas más
 const s=io(L(t,93.1,93.45));let r=`<g transform="translate(${-s*1920} 0)">`+fondo(t,'#e8590c','#d64f08',1)+ficha('MILIO','🔥','#ffe3a3',560,560,1.35*mu(t,91.2,.45),-5+Math.sin(t*3)*2)+pal('0 PARTIDAS',1330,480,140,'#fff',t,91.75)+pal('EN TODO EL AÑO',1330,620,100,C.oro,t,92.5)+sello('GANADA',545,600,96,'#19c08f',t,92.2,-12)+'</g>';
 if(s>0)r+=`<g transform="translate(${(1-s)*1920} 0)">`+fondo(t,'#e8590c','#d64f08',2)+carton('xALOzZ',700,590,720,t,93.0,Array(21).fill(-1).concat([93.7,93.9]),-2,'#19a37a')+pal('+2',1450,690,400,'#fff',t,93.8,99,{som:C.tinta})+'</g>';return r}},
{a:94.58,w:1,x:900,y:540,d:t=>{ // le quedaba una: veinticinco asistencias
 const u=io(L(t,94.7,96.4)),z=mix(1,1.9,u),px=mix(808,640,u),py=mix(894,590,u);let r=R(0,0,1920,1080,'#0d0c22')+`<g transform="translate(${px} ${py})scale(${z})translate(-808 -894)">`+carton('xALOzZ',960,590,760,t+9,-9,Array(23).fill(-1),0,'#19a37a')+'</g>';const q=mix(1300,128*z,io(L(t,94.75,95.5)))+Math.sin(t*6)*8;
 r+=`<path d="M0 0H1920V1080H0ZM${px-q} ${py}a${q} ${q} 0 1 0 ${2*q} 0a${q} ${q} 0 1 0 ${-2*q} 0Z" fill="#0d0c22" fill-rule="evenodd" opacity=".9"/>`+O(px,py,q,'none',`stroke="${C.oro}" stroke-width="12"`)+pal('QUEDA UNA',1370,430,130,C.oro,t,94.9)+pal('25',1370,700,260,'#fff',t,95.52)+pal('ASISTENCIAS',1370,860,92,'#fff',t,95.96);return r}},
{a:97.14,w:9,d:t=>{ // lunes, una y dieciséis; Braum
 const s=io(L(t,99.1,99.4)),b=.5+.5*Math.sin((t-97.2)*9);let r=R(0,0,1920,1080,'#0d0c22')+estrellas(t)+G(mix(960,430,s),540,mix(1,.6,s),0,R(-610,-230,1220,460,'#1d1b45',50)+T('LUNES',0,-290,90,C.oro)+T('01'+(b>.35?':':' ')+'16',0,110,320,'#ff5a4d'));
 if(s>0)r+=ficha('BRAUM','🛡️','#a8dcf5',1330,540,1.55*mu(t,99.55,.45),4+Math.sin(t*4)*2);return gira(r,t,97.2,100,1,1.1)}},
{a:99.96,w:9,d:t=>{ // y metió… treinta y una
 const n=t<100.38?Math.round(mix(0,24,L(t,99.98,100.36))):Math.min(31,24+Math.floor((t-100.36)/.085)),k=100.36+(n-24)*.085,F=n>=25;let r=fondo(t,F?'#e8590c':'#1d1b45',F?'#d64f08':'#25245a',2);for(let i=0;i<31;i++){const g=i/31*6.283-1.571,on=i<n;r+=G(960+Math.cos(g)*455,540+Math.sin(g)*455,on?1:.6,g*57.3+90,R(-20,-46,40,92,on?(i>=25?'#fff':C.oro):'#ffffff30',14))}
 r+=G(960+golpe(t,100.98,26),540,1+.22*Math.exp(-Math.max(0,t-k)*12)*(n>=24),0,T(n,14,170,460,C.tinta)+T(n,0,156,460,'#fff')+T('ASISTENCIAS',0,265,74,C.oro));return gira(r,t,99.96,101.7,1,1.12)}},
{a:101.62,w:9,d:t=>{ // ¡BINGO!
 const u=t-101.7,cc=[C.rojo,'#19c08f','#1fa8ee','#8b5cf6','#ff5d8f'],f=Math.max(0,1-u*3.2);let r=fondo(t*1.6,C.oro,C.mostaza,2)+anillo(t,101.7,960,470,'#fff',1300)+anillo(t,101.95,960,470,C.rojo,1300)+`<g opacity="${io(L(t,103.5,104.2))}">${fondo(t,'#5a2fc2','#4f27b0',2)}</g>`;
 const st=Array(24).fill(-1),s=io(L(t,103.7,104.3));r+=(s>0?carton('xALOzZ',1400,640,mix(100,570,s),t+20,-9,st,mix(20,3,s),'#e8590c')+trofeo(560,660+Math.sin(t*4)*10,1.3*mu(t,103.9,.5),Math.sin(t*3)*3):'');
 r+=[...'¡BINGO!'].map((c,i)=>{const e=mu(t,101.6+i*.018,.45),x=mix(960+(i-3)*250,960+(i-3)*158,s),y=mix(480,130,s)+Math.sin(t*6+i*.7)*mix(26,8,s),z=mix(1,.5,s);if(i==0||i==6)return G(x,y,e*z,Math.sin(t*5+i)*4,T(c,12,110,330,C.tinta)+T(c,0,98,330,C.rojo));return G(x,y,e*z,Math.sin(t*4+i)*8,O(8,14,132,'#0003')+O(0,0,132,cc[i-1])+P('M-132 12Q0 145 132 -44A132 132 0 0 1 -132 12Z','#0002')+O(0,0,90,'#fff')+T(c,0,50,136,C.tinta))}).join('');
 if(s<1)r+=G(960,860+s*500,mu(t,102.2,.5),0,bola(1,-430,0,120,Math.sin(t*5)*14,{b:1})+T('24 DE 24',130,60,170,C.tinta));r+=confeti(t,101.7,960,480,150,2)+confeti(t,102.7,300,300,70,1.2)+confeti(t,103.2,1620,300,70,1.2)+confeti(t,104.6,960,200,90,1.6)+confeti(t,106.0,500,300,70,1.4);
 return G(golpe(t,101.7,46),golpe(t,101.71,30),1,0,r)+R(0,0,1920,1080,'#fff',0,`opacity="${f*.9}"`)}},
];
