// Bloque 7: podio y despedida
const factura=(x,y,s,r,i)=>G(x,y,s,r,P('M-120 -170H120V170L90 150L60 170L30 150L0 170L-30 150L-60 170L-90 150L-120 170Z','#fff','stroke="#aeb4cf" stroke-width="5"')+T(['LUZ','GAS','AGUA','GIMNASIO','REYES','SEGURO'][i%6],0,-105,i%6>2?40:58,C.tinta)+R(-85,-70,170,12,'#cfcfe0',6)+R(-85,-40,130,12,'#cfcfe0',6)+R(-85,-10,150,12,'#cfcfe0',6)+T(['84 €','127 €','63 €','39 €','210 €','315 €'][i%6],0,88,66,C.rojo));
const B7=[
{a:0,w:2,d:t=>{ // el podio
 const Q=[[1,960,470,1.92,'1',C.oro,'#ff7a1a'],[2,500,620,3.2,'2','#c9d1de','#8b5cf6'],[0,1420,710,4.84,'3','#c77b3b','#19c08f']];let r=fondo(t,'#5a2fc2','#4f27b0',2);r+=Q.map(([j,x,y,k,n,c,f],i)=>{const h=mu(t,.15+i*.12,.5);return R(x-215,1080-(1080-y)*h,430,900,c,18)+G(x,1080-(1080-y)*h+195,1,0,T(n,0,60,200,'#fff'))+(t>k-.12?bola(j,x,y-125-(1-Math.min(1,mu(t,k-.12,.4)))*900-Math.abs(Math.sin((t-k)*6))*(t>6.4?45:0),118,Math.sin(t*4+i)*8,{b:1})+nombre(j,x,y+44,40):'')}).join('');
 r+=(t>1.9?confeti(t,1.95,960,300,70,1.2):'')+confeti(t,3.25,500,420,50)+confeti(t,4.9,1420,500,50)+confeti(t,6.45,960,300,120,1.8);
 if(t>7.4)r+=[3,4,5,6].map((j,i)=>bola(j,[240,720,1190,1680][i],mix(1200,975,Math.min(1.1,mu(t,7.45+i*.07,.42)))-Math.abs(Math.sin(t*7+i))*24,84,Math.sin(t*9+i)*16,{b:1})).join('');return gira(r,t,0,9,1,1.03)}},
{a:9.0,w:3,d:t=>{ // y ahora mirad la cartera
 const o=eo(L(t,9.9,10.5)),fz=t>12.45;let r=R(0,0,1920,1080,'#141b33')+nieve(t,L(t,10.6,11.6)>0?90:40)+P('M0 960Q500 850 1000 950T1920 910V1080H0Z','#fff');
 if(t<13.45){r+=G(960,610,mu(t,9.35,.45),Math.sin(t*3)*2,P(`M-400 ${-180-o*170}Q0 ${-250-o*190} 400 ${-180-o*170}V-60H-400Z`,'#6b3a1f')+R(-420,-170,840,430,'#8a4b2a',50)+R(-390,-140,780,370,'none',36,'stroke="#c98a5a" stroke-width="7" stroke-dasharray="26 18"')+R(250,-20,200,120,'#6b3a1f',30)+O(330,40,24,C.oro));
  if(o>.2)for(let i=0;i<4;i++){const u=(t-10.1-i*.35);if(u>0)r+=em('🦋',960+Math.sin(u*3+i*2)*(160+i*60)+(i-1.5)*90,430-u*130+Math.sin(u*9+i)*20,90,1-L(u,2,3.2),Math.sin(u*14)*20)}
  r+=(t>11.4&&t<12.5?pal('SE ACABARON LAS FIESTAS',960,190,100,'#fff',t,11.4):'')+(fz?pal('NI UN DURO',960,190,150,C.oro,t,12.6):'');return r}
 for(let i=0;i<46;i++){const k=13.55+i*.05,u=t-k;if(u<0)continue;const Y=1120-(i/46)*760-H(i,4)*120,y=Math.min(Y,-250+u*u*2600+u*400),q=y>=Y?1:0;r+=factura(H(i,2)*1900+10+(q?0:Math.sin(u*8)*30),y,1.05,(H(i,3)-.5)*50+(q?0:Math.sin(u*9)*20),i)}
 return G(golpe(t,14.6,14),0,1,0,r)}},
{a:16.7,w:2,d:t=>R(0,0,1920,1080,'#141b33')+nieve(t,110)+P('M0 1080V900Q700 860 1920 330V1080Z','#fff')+P('M0 1080V990Q800 950 1920 520V1080Z','#d9e6f5')+J.slice(0,7).map((_,i)=>{const x=((t-16.7)*95+i*215)-420+760,y=x<700?mix(900,848,cl(x/700)):848-((x-700)/1220)**1.45*518;return x>-90&&x<2000?bola(i,x,y-58,62,x*.9):''}).join('')+pal('LA CUESTA',680,330,190,'#fff',t,16.85,99,{som:C.rojo})+pal('DE ENERO',680,540,190,C.oro,t,17.1,99,{som:C.rojo})}];
