// Bloque 3: los demás. Cada tramo usa los segundos de su toma (out/voz/bingo-largo/tramos.json)
const B3m=[
{a:0,w:3,d:t=>{ // dieciséis kills con Fizz el primer día
 const u=eo(L(t,.05,.75)),n=Math.min(16,Math.round(L(t,2.35,2.8)*16));let r=fondo(t,'#1fa8ee','#1997d9',2)+(t<2.3?bola(3,mix(-200,620,u),540,190,(1-u)*-500+Math.sin(t*4)*6,{b:1})+nombre(3,620,810,50)+hoja(1370,560,1.05*mu(t,1.25,.45),4,5):'');
 if(t>=2.25)r+=ficha('FIZZ','🔱','#8ff0e4',440,560,1.35*mu(t,3.4,.45),-5+Math.sin(t*3)*2)+bola(3,440,540,mix(170,0,L(t,3.2,3.45)),0,{b:1})+cuenta(n,1270,480,520,'#fff',t,2.8)+pal('KILLS',1270,880,150,C.tinta,t,2.75);return gira(r,t,0,4)}},
{a:3.95,w:2,d:t=>{ // cuatro casillas de golpe
 let r=fondo(t,'#0f77b8','#0c6aa6',0)+carton('MoReGankFr3man',560,600,700,t,4.0,[4.35,4.47,4.59,4.71],-3+golpe(t,4.71,4),'#1fa8ee')+cuenta('+4',1400,430,430,'#fff',t,4.35)+pal('DE GOLPE',1400,740,120,C.oro,t,5.1)+sello('RÉCORD',1400,900,120,C.rojo,t,6.25,-5);return r}},
{a:7.82,w:1,x:960,y:540,d:t=>{ // descubrió que Fizz funcionaba… y ya no tocó otra cosa
 const k=io(L(t,9.7,10.0));let r=fondo(t,C.oro,C.mostaza,2)+bola(3,mix(560,560,1),640,170,Math.sin(t*4)*8)+em('💡',560,300+Math.sin(t*5)*10,230*Math.max(.01,mu(t,8.0,.4)))+ficha('FIZZ','🔱','#8ff0e4',1300,560,1.4*mu(t,8.6,.45),5);
 if(k>0)for(let i=0;i<28;i++)r+=ficha('FIZZ','🔱',['#8ff0e4','#ffd3e0','#ffe08a','#c9b8ff'][i%4],140+(i%7)*275,130+(i/7|0)*280,.66*mu(t,9.76+i*.035,.32),(H(i)-.5)*16);return r}},
{a:11.3,w:3,d:t=>{ // quince con Fizz y dos con Vex
 let r=fondo(t,'#1fa8ee','#1997d9',1);const v=Math.round(L(t,12.6,13.3)*15);for(let i=0;i<17;i++){const f=i/6|0,x=600+(i%6-(f==2?2:2.5))*178,y=540+(f-1)*200,on=i<v,z=i>=15&&t>=14.0+(i-15)*.14;r+=G(x,y,.8*mu(t,11.36+i*.02,.35)*(z?1+.5*Math.exp(-(t-14.0-(i-15)*.14)*10):1),0,R(-100,-100,200,200,z?'#7a4fd0':on?'#fff':'#00000026',28)+(z?T('👻',0,42,120,'#000','e'):on?T('🔱',0,42,120,'#000','e'):''))}
 r+=t<12.6?cuenta(17,1450,480,420,'#fff',t,11.5):cuenta(15,1450,300,300,'#fff',t,12.75)+T('CON FIZZ',1450,520,90,C.tinta)+(t>13.9?cuenta(2,1450,720,260,C.oro,t,14.1)+T('CON VEX',1450,910,90,C.tinta):'');return r}},
{a:14.86,w:2,d:t=>{ // debieron banearle a Fizz
 const k=15.45,u=t<k?0:mix(2.4,1,eo(L(t,k,k+.14)));return G(golpe(t,k,34),golpe(t,k+.01,22),1,0,fondo(t,C.tinta,'#25214f',0)+ficha('FIZZ','🔱',t>k?'#a7a7b5':'#8ff0e4',960,540,1.75,0)+(u?G(960,520,u,0,O(0,0,330,'none',`stroke="${C.rojo}" stroke-width="66"`)+R(-300,-33,600,66,C.rojo,0,'transform="rotate(45)"'),L(t,k,k+.05))+sello('BANEADO',960,930,130,C.rojo,t,15.75,-3):''))}}];
const B3d=[
{a:0,w:3,d:t=>{ // se hundió 155, los recuperó y subió otros 200
 const X=t<1.85?mix(0,.33,io(L(t,.55,1.7))):t<3.5?mix(.33,.62,io(L(t,2.3,3.0))):mix(.62,1,io(L(t,3.9,4.7))),f=x=>x<.33?-io(x/.33)*300:x<.62?-300+io((x-.33)/.29)*300:io((x-.62)/.38)*330;let d='';for(let i=0;i<=90;i++){const x=X*i/90;d+=(i?'L':'M')+(200+x*1400).toFixed(1)+' '+(560-f(x)).toFixed(1)}
 const y=f(X);let r=R(0,0,1920,1080,col(C.vino,'#6b3fd6',L(y,-60,0)));for(let i=0;i<9;i++)r+=R(0,i*140-10,1920,4,'#fff',0,'opacity=".1"');r+=R(150,556,1620,8,'#fff',4,'opacity=".5"')+P(d,'none',`stroke="${C.oro}" stroke-width="24" stroke-linecap="round" stroke-linejoin="round"`)+bola(2,200+X*1400,560-y-10,100,X*900,{b:1});
 r+=nombre(2,300,170,46)+(t<2.35?pal('–155 LP',1240,420,190,'#fff',t,.9,2.2):'')+(t<3.9?sello('TODOS',700,300,130,'#19c08f',t,3.04,-7):'')+pal('+200 LP',1330,900,170,'#fff',t,4.3,99,{som:C.tinta});return r}},
{a:5.2,w:2,d:t=>{ // Galio, catorce muertes
 const v=Math.floor(L(t,7.1,8.1)*14.01);let r=fondo(t,'#4b2a9c','#41248a',0)+ficha('GALIO','🗿','#cfd6e6',430,560,1.35*mu(t,6.6,.45),-5+Math.sin(t*3)*2)+(t<6.6?bola(2,960,540,190*mu(t,5.25,.4),(t-5.9)*30,{b:1}):huecos(14,v,1290,300,200,5,'💀',t,6.7,C.rojo));
 return t<8.18?r:G(golpe(t,8.24,40),golpe(t,8.25,26),1,0,fondo(t,C.rojo,C.vino,2)+anillo(t,8.24,960,540,'#fff',1200)+pal('¡14!',960,820,720,'#fff',t,8.16,99,{som:C.tinta,paso:.03}))}},
{a:8.9,w:3,d:t=>{ // y aun así tachó casilla: 28 asistencias
 const a=Math.floor(L(t,10.5,12.5)*28.01),x=mix(0,2900,L(t,10.2,13.0));let r=fondo(t,'#8b5cf6','#7d4eea',1);
 if(t<10.25)return r+carton('El Desgracias v2',960,600,740,t,8.95,Array(14).fill(-1).concat([9.7]),-3,'#19a37a')+sello('¡CASILLA!',960,560,150,C.rojo,t,9.95,-8);
 for(let i=0;i<13;i++){const X=500+i*330-x;r+=em('💀',X,330,170)+(i<12?em('🫶',X+165,330,120+30*Math.sin(t*12+i)):'')}r+=R(0,455,1920,14,C.tinta)+cuenta(a,560,760,430,'#fff',t,12.5)+pal('ASISTENCIAS',1340,810,120,C.oro,t,12.2);return r}}];
const B3x=[
{a:0,w:2,d:t=>{ // treinta y un campeones distintos
 const I=['⚔️','🛡️','🏹','🔮','🪓','🗡️','🐍','🐺','🦂','🕷️','🦊','🐙','🌪️','❄️','🔥','⚡','🌙','☀️','💣','🪝','🎻','🏮','🐗','🦅','👊','🧊','🌿','🐻','🎯','🦇','⚓'];let r=fondo(t,'#ff5d8f','#f54b80',2)+bola(4,410,480,170*mu(t,.05,.45),Math.sin(t*4)*10,{b:1})+nombre(4,410,730,48);
 for(let i=0;i<31;i++){const e=mu(t,.72+i*.036,.32),f=i/8|0;r+=G(1262+(i%8-(f==3?3:3.5))*152,540+(f-1.5)*190,.84*e,(1-e)*90,R(-84,-84,168,168,'#fff',26)+T(I[i],0,36,104,'#000','e'))}return t<2.68?r:G(golpe(t,2.8,38),golpe(t,2.81,24),1,0,fondo(t,C.oro,C.mostaza,2)+pal('31',960,850,800,'#ff3f7a',t,2.66,99,{som:C.tinta,paso:.04}))}},
{a:3.66,w:1,x:960,y:540,d:t=>izq(t,5.95,()=>{ // 18 de 53
 const v=Math.floor(L(t,3.8,4.5)*18.01),q=Math.floor(L(t,4.6,5.5)*35.01);let r=fondo(t,C.noche,'#25245a',0);for(let i=0;i<53;i++){const g=i<v,p=i>=18&&i<18+q;r+=G(700+(i%9)*133,190+(i/9|0)*140,mu(t,3.7+i*.006,.3),0,O(0,0,56,g?'#19c08f':p?C.rojo:'#ffffff22')+(g?T('✓',0,24,66,'#fff','r'):p?T('✕',0,24,66,'#fff','r'):''))}
 return r+cuenta(18,330,430,340,'#19c08f',t,4.3,'#0008')+T('GANADAS',330,680,72,'#fff')+T('DE 53',330,830,130,C.oro)},()=>{ // más de cuatrocientos LP
 const u=io(L(t,6.3,7.5)),n=Math.round(u*434);let r=R(0,0,1920,1080,C.vino);for(let i=0;i<12;i++)r+=R(0,((i*160-t*900)%1920+1920)%1920-200,1920,26,'#fff',0,'opacity=".07"');return r+bola(4,430,mix(260,760,u)+Math.sin(t*22)*7,150,t*260,{b:1})+cuenta('–'+n,1230,470,370,'#fff',t,7.4)+T('LP',1230,850,190,C.oro)})},
{a:8.24,w:3,d:t=>{ // el campeón nuevo, el primer día
 let r=fondo(t,'#19a37a','#148c68',2)+carton('xPeris',560,600,690,t,8.3,[-1,-1,-1,-1,10.75],-3,'#ff5d8f')+G(1370,480,mu(t,9.5,.45),4,R(-300,-250,640,540,'#0003',40)+R(-320,-270,640,540,'#fff',40)+T('🆕',0,60,280,'#000','e')+T('CAMPEÓN NUEVO',0,195,54,C.tinta))+sello('EL PRIMER DÍA',1370,900,100,C.rojo,t,10.94,-4);return r}},
{a:11.62,w:2,d:t=>{ // Arnúbal todavía la está buscando
 const x=960+Math.sin((t-11.6)*2.6)*520,y=600+Math.sin((t-11.6)*4.1)*110;let r=fondo(t,'#0b6e52','#095f47',0);for(let i=0;i<40;i++)r+=G(120+(i%10)*187,170+(i/10|0)*220,.9,(H(i)-.5)*10,R(-76,-84,152,168,'#ffffff24',22)+T('?',0,40,110,'#ffffff55'));
 r+=bola(0,x-150,y+120,120,(x-960)*.3,{b:1})+G(x,y,1,-20,R(-20,150,40,190,'#8a4b2a',18,'transform="rotate(40)"')+O(0,0,160,'#d8f3ff','opacity=".35"')+O(0,0,160,'none',`stroke="${C.oro}" stroke-width="32"`))+pal('SIGUE BUSCANDO',960,1010,110,C.oro,t,12.2);return r}}];
const B3f=[
{a:0,w:1,x:960,y:540,d:t=>{ // quince kills: catorce
 const v=Math.floor(L(t,2.6,3.6)*14.01),p=t>3.65&&Math.sin(t*22)>0;let r=fondo(t,'#8a9110','#7d840c',1)+bola(5,330,420,160*mu(t,.05,.45),Math.sin(t*4)*8,{b:1})+nombre(5,330,650,46)+huecos(15,v,1240,330,225,5,'☠️',t,.9,'#19c08f');
 if(v>=14)r+=G(1240+2*225,780,1,0,R(-97,-97,194,194,'none',30,`stroke="${p?C.rojo:'#fff'}" stroke-width="14"`));return r+cuenta(v+' / 15',330,880,150,'#fff',t,3.6)}},
{a:3.98,w:3,d:t=>{ // treinta entre kills y asistencias: veintiocho
 const v=Math.floor(L(t,6.2,7.1)*28.01);let r=fondo(t,'#b0560f','#9f4c0b',0)+huecos(30,v,960,200,160,10,'💥',t,4.5,'#19c08f')+cuenta(v+' / 30',960,760,270,'#fff',t,7.1);return r+sello('EN LA MISMA PARTIDA',960,985,84,C.rojo,t,7.95,-2)}},
{a:8.94,w:2,d:t=>{ // veinte días después, en Navidad
 const d=Math.round(mix(5,25,io(L(t,9.95,10.95)))),k=11.6;let r=R(0,0,1920,1080,'#0b6e52')+nieve(t)+hoja(480,570,1.25*mu(t,9.0,.4),-4+golpe(t,10.95,6),d);
 r+=(t>10.6?em('🎄',1000,650,330*mu(t,k,.45)):'')+(t<k?cuenta('14 / 15',1390,470,190,'#fff',t,9.3):cuenta('15 / 15',1430,430,190,C.oro,t,k)+ficha('HEIMER','🔧','#ffe08a',1430,770,.95*mu(t,k+.1,.4),4))+confeti(t,k,1400,420,90,1.3);return r}},
{a:12.36,w:9,d:t=>G(golpe(t,12.54,30),golpe(t,12.55,20),1,0,R(0,0,1920,1080,'#3a3a48')+bola(['5g','#77777f'],960,360,170,-18)+pal('Y PERDIÓ',960,900,300,'#fff',t,12.4,99,{som:C.tinta,paso:.02}))}];
const B3p=[
{a:0,w:3,d:t=>{ // solo juega de support
 let r=fondo(t,'#4560ff','#3b54ec',2)+bola(6,620,520,210*mu(t,.05,.45),Math.sin(t*4)*8,{b:1})+nombre(6,620,810,50)+em('🛡️',1300,430+Math.sin(t*4)*10,380*Math.max(.01,mu(t,.85,.4)))+pal('SOLO SUPPORT',1300,850,110,'#fff',t,1.3);return gira(r,t,0,2)}},
{a:1.96,w:2,d:t=>{ // ocho minions por minuto
 let r=fondo(t,'#2f7d32','#296e2c',0);for(let i=0;i<8;i++){const e=mu(t,2.6+i*.06,.35);r+=G(330+(i%4)*420,330+(i/4|0)*330-Math.abs(Math.sin(t*7+i))*22,e,0,P('M-80 30Q-84 -80 0 -92Q84 -80 80 30Z','#8f4fd8')+P('M-104 34H104L80 0H-80Z','#6c35b3')+O(0,48,58,'#2a2044')+O(-22,46,10,C.oro)+O(22,46,10,C.oro)+R(-60,88,120,40,'#6c35b3',18))}
 return r+pal('8 POR MINUTO',960,1000,150,C.oro,t,3.1,99,{som:C.tinta})}},
{a:4.26,w:1,x:480,y:540,d:t=>{ // Ornn, al top, farmeó siete
 const u=io(L(t,5.75,6.4));let r=fondo(t,'#c2571a','#b14d14',1)+ficha('ORNN','🔨','#ffcf9e',400,560,1.3*mu(t,5.2,.45),-5)+(t<5.2?bola(6,400,540,180,(t-4.7)*40,{b:1}):'');
 if(t<6.62)r+=G(1290,540,mu(t,5.5,.4),0,R(-400,-400,800,800,'#1f5a35',50)+P('M-330 330L330 -330','none','stroke="#4aa3c7" stroke-width="70"')+P('M-300 300V-300H300','none',`stroke="${C.arena}" stroke-width="46" stroke-linejoin="round"`)+P('M-300 300H300V-300','none',`stroke="${C.arena}" stroke-width="46" stroke-linejoin="round"`)+T('TOP',40,-190,130,'#fff')+bola(6,mix(290,-290,u),mix(290,-290,u)*1,76,u*-500,{b:1}));
 else r+=huecos(8,Math.floor(L(t,6.64,7.05)*7.01),1290,430,210,4,'🌾',t,6.55,'#19c08f')+cuenta(7,1290,880,240,'#fff',t,7.05);return r}},
{a:7.46,w:9,d:t=>{ // y perdió. Cuatro veces
 let r=fondo(t,C.noche,'#25245a',0)+(t<8.42?pal('Y PERDIÓ',960,650,300,'#fff',t,7.5,99,{som:C.rojo,paso:.02}):bola(6,960,540,150,-14));if(t>8.4)for(let i=0;i<4;i++)r+=sello('DERROTA',[480,1440,480,1440][i],[290,290,800,800][i],150,C.rojo,t,8.46+i*.15,[-9,6,5,-7][i]);return G(golpe(t,8.46,18)+golpe(t,8.76,18),0,1,0,r)}}];
