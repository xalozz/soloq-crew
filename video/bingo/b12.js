// Bloques 1 y 2: arranque y escapada. Segundos de palabras-A.json
const B12=[
{a:0,w:0,d:t=>{ // Siete jugadores, veinticuatro casillas cada uno
 const s=io(L(t,1.12,1.45));let r=fondo(t,C.oro,C.mostaza,2)+(t<1.5?G(960,560,mu(t,.02,.5)*(1-ei(L(t,1.1,1.35))),0,T('7',0,300,860,'#fff')):'');
 r+=pal('24',960,1010,260,C.rojo,t,1.5,9,{som:C.tinta})+pal('CASILLAS',1500,985,92,C.tinta,t,1.62)+pal('CADA UNO',420,985,92,C.tinta,t,2.2);
 J.forEach((j,i)=>{const a=.08+i*.075,u=t-a;if(u<0)return;const ca=u<.26?1-(u/.26)**2:Math.abs(Math.sin((u-.26)*9))*Math.exp(-(u-.26)*5)*.28,y0=mix(570-ca*760,200,s),q=u>.24&&u<.36?.2*Math.sin((u-.24)/.12*Math.PI):0;
  r+=bola(i,X7(i),y0,mix(112,82,s),(1-ca)*20-20+t*8,{sx:1+q,sy:1-q})+nombre(i,X7(i),mix(745,325,s),mix(33,29,s),L(u,.3,.4))+mini(X7(i),545,236,t,1.3+i*.045,j[1],()=>0)});return gira(r,t,0,2.8)}},
{a:2.62,w:1,x:960,y:1000,d:t=>{ // casi un mes para rellenarlas
 let r=fondo(t,C.rojo,C.vino,1),c=R(-600,-400,1230,830,'#0003',44)+R(-620,-420,1240,830,C.crema,44)+P('M-620 -270V-376q0 -44 44 -44H576q44 0 44 44V-270Z',C.verde)+T('DICIEMBRE',0,-312,92,'#fff');
 for(let d=1;d<=31;d++){const k=d,cx=-510+(k%7)*170,cy=-190+(k/7|0)*128,on=d>=5?t-(2.95+(d-5)*.048):-1,z=on>0?1+.6*Math.exp(-on*11):1;c+=G(cx,cy,z,0,R(-74,-55,148,110,on>0?J[d%7][1]:'#ead9b8',20)+T(d,0,22,56,on>0?'#fff':'#b9a681'))}
 return gira(r+G(960,555,mix(.6,1,mu(t,2.62,.5)),mix(-14,-2,mu(t,2.62,.6)),c),t,2.6,4.5,1,1.1)}},
{a:4.42,w:2,d:t=>{ // había que hacerse pentas
 let r=fondo(t,C.tinta,'#25214f',0);const f=t>=5.32;
 for(let i=0;i<5;i++){const k=4.72+i*.12,e=mu(t,4.45+i*.05,.35),x=960+(i-2)*330,h=t>k;r+=G(x,mix(540,330,io(L(t,5.22,5.45))),e*mix(1,.72,L(t,5.22,5.45))*(1+(h?.35*Math.exp(-(t-k)*14):0)),h?golpe(t,k,16):0,O(0,0,130,h?C.rojo:'#4a4580')+O(-42,-20,h?0:20,'#fff')+O(42,-20,h?0:20,'#fff')+R(-40,45,80,14,h?'none':'#fff',7)+(h?P('M-62 -38l40 40m0 -40l-40 40M22 -38l40 40m0 -40l-40 40M-45 66q45 -44 90 0','none','stroke="#fff" stroke-width="16" stroke-linecap="round"'):''))+(h&&t-k<.2?G(x,540,1,-35,R(-260*L(t,k,k+.07),-9,520*L(t,k,k+.07),18*(1-L(t,k+.06,k+.2)),'#fff',9)):'')}
 r+=f?`<g transform="translate(${golpe(t,5.32)} ${golpe(t,5.33,18)})">${anillo(t,5.32,960,740,C.oro,1000)}${pal('¡PENTA!',960,870,330,C.oro,t,5.3,9,{som:C.rojo,paso:.012})}</g>`:'';return gira(r,t,4.4,5.9)}},
{a:5.78,w:3,d:t=>{ // remontar perdidas y perder ganadas: una sola línea
 const x=t<7.3?mix(0,.6,io(L(t,5.8,7.3))**.8):mix(.6,.98,L(t,7.3,8.95)),W=3300,cam=Math.max(0,x*W-1050),ma=curva(x)<0,fo=L(curva(x),4,40);
 let r=R(0,0,1920,1080,col(C.vino,C.pino,fo));for(let i=0;i<28;i++)r+=R(i*160-cam*.5%160,0,4,1080,'#fff',0,'opacity=".09"');for(let i=0;i<7;i++)r+=R(0,i*180-10,1920,4,'#fff',0,'opacity=".09"');
 let d='';for(let i=0;i<=160;i++){const u=x*i/160;d+=(i?'L':'M')+(u*W-cam+150).toFixed(1)+' '+(540-curva(u)).toFixed(1)}const hx=x*W-cam+150,hy=540-curva(x);
 r+=P(d+`L${hx} 540L${150-cam} 540Z`,'#fff','opacity=".18"')+R(0,536,1920,8,'#fff',4,'opacity=".6" ')+P(d,'none',`stroke="${C.oro}" stroke-width="26" stroke-linejoin="round" stroke-linecap="round"`)+G(hx,hy,1+.06*Math.sin(t*14),0,O(6,8,64,'#0003')+O(0,0,64,C.mostaza)+O(0,0,50,C.oro)+T('$',0,24,66,'#fff'));
 r+=G(150+.2*W-cam,300,mu(t,6.05,.4),-5,T('–5.000 DE ORO',0,0,86,'#fff'))+G(150+.60*W-cam,760,mu(t,7.5,.4),4,T('+5.000 DE ORO',0,0,86,'#fff'));
 r+=t<7.7?sello('REMONTADA',150+.5*W-cam+30,900,96,C.verde,t,7.0,-6):'';r+=sello('TIRADA',1250,300,150,C.rojo,t,8.5,-9);return r}},
{a:9.12,w:1,x:1250,y:900,d:t=>{ // eso a esta gente le sale solo
 let r=fondo(t,C.rosa,'#ff7593',0)+P('M-50 330L1500 1000V1100H-50Z',C.tinta)+P('M-50 330L1500 1000','none',`stroke="${C.crema}" stroke-width="22"`);
 J.forEach((j,i)=>{const u=(t-9.1-i*.13)*1.05;if(u<0)return;const s=u*u*420+u*500,q=s<1420?0:s-1420;const x=-90+s*.918,y=250+s*.397+(q>0?q*q*.0016:0);r+=bola(i,x,y,84,s*.68)});
 r+=pal('LE SALE',1330,300,170,C.tinta,t,9.98)+pal('SOLO',1400,510,230,'#fff',t,10.4,99,{som:C.tinta});return gira(r,t,9.1,10.9)}},
{a:10.84,w:2,d:t=>{ // esto fue el bingo navideño, y así de mal salió
 let r=R(0,0,1920,1080,C.noche)+P('M0 900Q480 760 960 880T1920 840V1080H0Z','#2a2a63')+nieve(t)+P('M0 980Q600 880 1100 980T1920 950V1080H0Z','#fff');
 r+=pal('ESTO FUE EL',960,215,82,C.oro,t,10.9,12.7);const cc=[C.rojo,'#19c08f',C.oro,'#1fa8ee','#ff5d8f'];
 [...'BINGO'].forEach((c,i)=>{const e=mu(t,11.42+i*.07,.5),k=12.86+[.42,0,.62,.2,.8][i],u=Math.max(0,t-k),x=960+(i-2)*310+u*(i%2?90:-90);if(t<11.42+i*.07)return;
  const y=430-(1-e)*600+Math.min(1600*u*u,u>.0?470:0)-(u>.54?Math.abs(Math.sin((u-.54)*7))*70*Math.exp(-(u-.54)*4):0);r+=G(x,y,1,u*(i%2?210:-170)+(t>12.8&&u==0?Math.sin(t*40)*4:0),O(8,12,150,'#0003')+O(0,0,150,cc[i])+P('M-150 12Q0 160 150 -50A150 150 0 0 1 -150 12Z','#0002')+O(0,0,100,'#fff')+T(c,0,56,150,C.tinta))});
 const v=t>12.86?28*(1-Math.exp(-(t-12.86)*3)*Math.cos((t-12.86)*9)):0;r+=`<g transform="translate(440 640)rotate(${v})translate(-440 -640)">${sello('NAVIDEÑO',960,720,150,C.rojo,t,11.94,0)}</g>`;return r}},
{a:14.02,w:3,d:t=>{ // cinco de diciembre
 let r=fondo(t,C.verde,C.pino,1);const n=t<14.2?3:t<14.32?4:5,u=L(t,14.32,14.7);
 r+=G(960,560,mu(t,14.0,.45)*(1+.18*Math.exp(-Math.max(0,t-14.32)*12)*(t>14.32)),golpe(t,14.32,9)-3,hoja(0,0,1.45,0,n));if(t>14.2)r+=hoja(960-ei(L(t,14.2,14.6))*900,560-Math.sin(L(t,14.2,14.6)*3)*300,1.45*(t<14.6),-L(t,14.2,14.6)*90,3);if(t>14.32&&t<14.8)r+=hoja(960+ei(L(t,14.32,14.8))*1100,560-Math.sin(u*3)*300,1.45,u*110,4);
 return gira(r+anillo(t,14.32,960,560,C.oro,1000),t,14,15.5,1,1.12)}},
{a:15.38,w:1,x:960,y:560,d:t=>{ // medianoche → una menos cuarto
 const min=t<17?mix(560,720,io(L(t,15.45,16.75))):mix(720,765,io(L(t,17.05,17.95))),s=io(L(t,17.95,18.3)),z=io(L(t,20.12,20.45));
 let r=R(0,0,1920,1080,C.noche)+estrellas(t)+luna(1640,mix(420,190,eo(L(t,15.4,16.6))),110)+P('M0 960Q500 850 1000 950T1920 910V1080H0Z','#fff');
 const rx=mix(960,440,s),rr=mix(330,250,s);r+=G(rx,540,mix(.5,1,mu(t,15.4,.5)),t>16.75&&t<17.05?golpe(t,16.75,14):Math.sin(t*3)*1.5,reloj(0,0,rr,min));
 r+=(t<17.1?pal('00:00',960,1040,130,C.rojo,t,16.42,16.95):'')+pal('00:45',rx,1040,mix(130,120,s),C.rojo,t,17.66);
 r+=carton('ArNOOBal',1360,590,600,t,18.12,[18.9,19.12],2)+(t>18.05?bola(0,mix(2100,900,eo(L(t,18.05,18.7))),850,105,-(1-eo(L(t,18.05,18.7)))*600)+nombre(0,900,1000,32,L(t,18.5,18.7)):'')+pal('+2',900,690,170,C.oro,t,19.3);
 const Z=mix(1,2.6,z);r=`<g transform="translate(${960+golpe(t,21.0,20)} 540)scale(${Z})translate(${-mix(960,440,z)} -540)">${r}</g>`;
 return r+(t>20.1?sello('¡A LA UNA!',1330,400,150,C.rojo,t,20.62,-5)+sello('MENOS CUARTO',1300,690,112,C.oro,t,20.98,4,C.tinta):'')}},
{a:21.58,w:3,d:t=>{ // a dormir con cuatro, se levantó y metió siete más
 const d=io(L(t,22.85,23.35)),sa=eo(L(t,23.0,23.35));let r=R(0,0,1920,1080,col(C.noche,C.cielo,d))+`<g opacity="${1-d}">${estrellas(t)}</g>`+luna(330,mix(190,-200,d),95)+G(330,mix(1250,220,d),1,t*30,[...Array(12)].map((_,i)=>`<rect x="-14" y="-200" width="28" height="60" rx="14" fill="${C.oro}" transform="rotate(${i*30})"/>`).join('')+O(0,0,118,C.oro));
 r+=R(0,930,1920,150,col('#3a2f6b','#e08a4e',d));const by=mix(655,560,Math.sin(sa*Math.PI))+(sa>=1?-Math.abs(Math.sin((t-23.35)*9))*60:0)+(t<22.9?Math.sin(t*4)*5:0),bx=mix(330,560,sa);
 r+=R(150,520,44,430,'#8a4b2a',14)+R(760,700,40,250,'#8a4b2a',14)+R(170,790,610,70,'#a65f38',12)+R(180,730,590,80,'#fff',30)+R(200,680,190,80,C.crema,34);
 if(sa<=0)r+=bola(0,330,650,100,-75+Math.sin(t*4)*3);r+=G(0,0,1,0,P(`M400 ${mix(650,740,d)}Q590 ${mix(600+Math.sin(t*4)*8,720,d)} 780 ${mix(660,745,d)}V830H400Z`,C.rojo)+[0,1,2].map(i=>O(470+i*110,mix(710,770,d),20,'#fff','opacity=".8"')).join(''));
 if(sa<=0)r+=zeta(t,400,540);else r+=bola(0,bx,by,105,-75+sa*435);
 const st=[-1,-1,22.36,22.48,23.56,23.67,23.78,23.89,24.0,24.11,24.22],n=st.filter(x=>x<=t).length,ul=Math.max(-1,...st.filter(x=>x<=t));
 r+=carton('ArNOOBal',1450,590,640,t,21.6,st,-2+golpe(t,24.22,3));r+=G(905,400,1+.4*Math.exp(-(t-ul)*13)*(ul>0),0,T(n,8,88,210,C.tinta)+T(n,0,80,210,d>.5?C.rojo:C.oro));return r}},
{a:24.72,w:1,x:950,y:400,d:t=>{ // once en un solo día
 let r=fondo(t,C.oro,C.mostaza,2)+anillo(t,24.8,960,480,'#fff',1100)+G(960+golpe(t,24.8),0,1,0,pal('11',0,760,760,C.rojo,t,24.72,99,{som:C.tinta,paso:.05}))+sello('EN UN SOLO DÍA',960,930,120,C.tinta,t,25.6,-3)+confeti(t,24.85,960,480,110,1.6);return gira(r,t,24.7,26.5,1,1.12)}},
{a:26.36,w:2,d:t=>{ // nueve y media de la noche siguiente: primera línea
 const s=io(L(t,27.75,28.1)),h=t<26.95?Math.round(mix(1180,1290,L(t,26.4,26.95))):1290,tx=String(h/60|0).padStart(2,'0')+':'+String(h%60).padStart(2,'0');let r=fondo(t,C.azul,'#26348f',1);
 r+=G(mix(960,430,s),mix(540,560,s),mix(1,.62,s)*mu(t,26.4,.4),-3,[...tx].map((c,i)=>{const x=[-420,-190,0,190,420][i];return c==':'?O(x,-50,22,C.oro)+O(x,50,22,C.oro):R(x-104,-150,208,300,C.tinta,26)+T(c,x,72,200,'#fff')+R(x-104,-3,208,6,'#0008')}).join('')+T('NOCHE DEL DÍA 6',0,265,78,C.oro));
 const st=Array(14).fill(-1).concat([28.3]),k=L(t,28.6,28.82);r+=carton('ArNOOBal',1370,600,660,t,27.72,st,0);if(k>0)r+=G(1370,600,1,0,`<rect x="-18" y="-345" width="36" height="${690*eo(k)}" rx="18" fill="${C.rojo}"/>`);
 r+=sello('¡LÍNEA!',480,870,150,C.rojo,t,28.84,-7)+confeti(t,28.84,1370,600,60);return r}},
{a:29.38,w:3,d:t=>{ // al tercer día, 16 de 24. Acabado, ¿no?
 const q=io(L(t,33.78,34.12)),v=mix(15,16,L(t,30.5,30.9)),f=eo(L(t,30.2,31.0))*16/24,Rr=300,pe=2*Math.PI*Rr;let r=fondo(t,C.verde,C.pino,0);
 let i='';[5,6,7].forEach((d,k)=>{const e=mu(t,29.44+k*.17,.38);i+=G(330+k*0,250+k*270,e,k%2?4:-4,R(-105,-105,226,226,'#0003',26)+R(-113,-113,226,226,'#fff',26)+R(-113,-113,226,62,C.rojo,26)+T(d,0,86,130,C.tinta))});
 i+=G(1080,560,mu(t,29.9,.5),0,O(0,0,Rr+70,C.tinta,'opacity=".25" transform="translate(12 16)"')+O(0,0,Rr+70,C.crema)+O(0,0,Rr,'none',`stroke="#ead9b8" stroke-width="70"`)+O(0,0,Rr,'none',`stroke="#19c08f" stroke-width="70" stroke-dasharray="${f*pe} ${pe}" transform="rotate(-90)"`)+T(Math.round(f*24),0,70,270,C.tinta)+(t>31.2?G(0,150,mu(t,31.35,.4),0,T('DE 24',0,0,80,C.verde)):''));
 i+=bola(0,1660,mix(-200,860,1)-Math.abs(Math.sin((t-29.6)*6))*130,120,Math.sin(t*6)*14,{});i+=sello('ACABADO',1080,560,190,C.rojo,t,32.8,-12)+pal('¿NO?',1610,250,200,'#fff',t,33.34,99,{som:C.tinta});
 r+=`<g transform="translate(${-q*2100} 0)">${i}</g>`;
 if(q>0){const px=mix(2500,1420,io(L(t,33.85,35.0)));r+=`<g transform="translate(${(1-q)*2100} 0)">`+P('M560 -20L250 1000H870Z','#fff','opacity=".2"')+R(330,880,460,90,C.tinta,14)+R(380,850,360,40,'#2b2858',10)+bola(0,560,730-Math.abs(Math.sin((t-33.8)*8))*50,120,Math.sin(t*7)*12)+nombre(0,560,928,34)+'</g>'+G(px,0,1,0,trofeo(0,650-Math.abs(Math.sin(t*9))*8,1.45,Math.sin(t*9)*3)+R(-260,948,520,30,C.crema,10)+O(-170,1000,40,C.tinta)+O(170,1000,40,C.tinta)+O(-170,1000,14,C.oro)+O(170,1000,14,C.oro))}
 return r}},
{a:35.04,w:9,d:t=>{ // pues no
 const y=ei(L(t,35.1,35.4))*1400;let r=R(0,0,1920,1080,C.rojo)+(t<35.45?R(1412,-1000,16,1380-y+260,C.crema)+trofeo(1420,650-y,1.45,L(t,35.1,35.4)*-14):'');
 return r+bola(0,560,730,120,-8)+R(330,880,460,90,C.tinta,14)+R(380,850,360,40,'#2b2858',10)+nombre(0,560,928,34)+G(golpe(t,35.46,40),golpe(t,35.47,24),1,0,pal('PUES',1330,470,200,'#fff',t,35.06)+pal('NO',1330,850,430,C.tinta,t,35.42,99,{paso:.02}))}},
{a:35.98,w:2,d:t=>{ // en doce días, dos
 let r=R(0,0,1920,1080,C.arena)+O(1500,250,130,'#ffdf9e')+P('M0 760L260 500H470L640 760Z','#d98d4a')+P('M1050 760L1230 560H1420L1600 760Z','#d98d4a')+R(0,755,1920,330,'#e59b50');
 for(let i=0;i<12;i++){const d=8+i,u=t-(36.3+i*.066),e=mu(t,36.3+i*.066,.36),k=d==12?37.5:d==13?37.66:1e9,on=t>=k;r+=G(125+i*152,430,e*(on?1+.5*Math.exp(-(t-k)*12):1),(1-e)*40,R(-60,-78,132,176,'#0003',18)+R(-66,-84,132,176,'#fff',18)+P('M-66 -40V-66q0 -18 18 -18H48q18 0 18 18V-40Z',C.rojo)+T(d,0,12,54,C.tinta)+(on?O(0,54,34,'#19c08f')+T(d==12?'🌾':'⏳',0,68,40,'#000','e'):t>37.35?T('✕',0,72,50,'#d8c6a8','r'):''))}
 r+=pal('12 DÍAS',960,260,150,C.tinta,t,36.5);const mx=mix(-150,2100,L(t,35.95,37.75)),my=880-Math.abs(Math.sin(t*5))*130;let m='';for(let i=0;i<9;i++)m+=`<ellipse rx="78" ry="${24+i*6}" fill="none" stroke="#8a5a2b" stroke-width="7" transform="rotate(${i*37})"/>`;
 r+=G(mx,my,1,t*320,m)+bola(0,420,880,115,-20)+(t<38.7?zeta(t,480,770):'')+pal('+2',1330,980,260,C.rojo,t,37.55);return gira(r,t,36,38.8,1,1.05)}},
{a:38.66,w:9,d:t=>{ // DOS
 return G(golpe(t,38.72,44),golpe(t,38.73,30),1,0,fondo(t,C.rojo,C.vino,2)+anillo(t,38.72,960,540,C.oro,1200)+pal('DOS',960,800,700,'#fff',t,38.64,99,{som:C.tinta,paso:.03}))}},
];
