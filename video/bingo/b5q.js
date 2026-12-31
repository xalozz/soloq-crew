// Dos entradas a la plata tras el disco rayado (a elegir). La primera frase se dice sobre la imagen congelada
const plata=(t,k1,k2,k3)=>fondo(t,'#8d99ae','#808ca2',2)+bola(0,620,560,200*mu(t,k3,.45),Math.sin(t*4)*8,{b:1})+(t>k3?nombre(0,620,840,48):'')+medalla(1290,560,1.7*mu(t,k1,.5),Math.sin(t*3)*7,'2','#c9d1de')+pal('LA PLATA',1290,1000,120,'#fff',t,k2,99,{som:C.tinta});
// 3: «hay uno que no está aplaudiendo»
const B5q3=[
{a:.9,w:9,d:t=>{const f=io(L(t,2.95,3.3));let r=`<g transform="translate(960 540) scale(1.4) translate(-960 -540)">${fondo(t,C.oro,C.mostaza,2)}</g>`;
 [[1,770,215],[2,1150,215],[3,430,350],[4,1490,350],[5,280,690],[6,1640,690]].forEach(([j,x,y],i)=>{const b=Math.abs(Math.sin(t*9+i*.9));r+=G(x,y,mu(t,.86+i*.03,.35),0,bola(j,0,-b*26,125,Math.sin(t*6+i)*8,{b:1})+em(j==1?'🏆':'👏',100,105-b*20,140,1,Math.sin(t*18+i)*10))});
 r+=confeti(t,.95,960,300,90,1.3)+confeti(t,1.6,400,250,70)+confeti(t,2.1,1500,250,70);
 const foco=`<path d="M-400 -400H2320V1700H-400ZM${960+mix(1500,250,f)} 640a${mix(1500,250,f)} ${mix(1500,250,f)} 0 1 0 ${-2*mix(1500,250,f)} 0a${mix(1500,250,f)} ${mix(1500,250,f)} 0 1 0 ${2*mix(1500,250,f)} 0Z" fill="${C.tinta}" fill-rule="evenodd" opacity="${(.86*f).toFixed(3)}"/>`;
 r+=foco+bola(0,960,640,165*mu(t,.95,.4),0,{b:1})+(t>3.2?G(960,875,mu(t,3.2,.35),0,nombre(0,0,0,54)):'');
 const z=mix(1,1.32,f);return G(960,540,z,0,G(-960,mix(-540,-680,f),1,0,r))+''}},
{a:3.95,w:2,d:t=>{const n=Math.round(mix(5,16,L(t,4.75,5.6))),k=5.6;return fondo(t,'#19a37a','#148c68',2)+hoja(450,570,1.35*mu(t,4.1,.45)*(1+.05*Math.exp(-Math.max(0,t-k)*10)*(t>k)),-5+Math.sin(t*3)*2,n)+medalla(1560,560,1.3*mu(t,5.5,.45),8+Math.sin(t*3)*5,'1',C.oro)+bola(0,1040,580,190*mu(t,4.2,.45),Math.sin(t*4)*8,{b:1})+em('👑',1040,310-Math.abs(Math.sin(t*6))*18,190,t>4.45?1:0,-6)+(t>4.3?nombre(0,1040,850,46):'')}},
{a:5.92,w:3,d:t=>{const g=golpe(t,6.95,22);return G(g,0,1,0,fondo(t,'#8d99ae','#808ca2',2)+medalla(1240,520,1.6*mu(t,6.1,.5),Math.sin(t*3)*6,'2','#c9d1de')+bola(0,680,540,190*mu(t,6.0,.45),Math.sin(t*4)*8,{b:1})+nombre(0,680,800,46)+G(960,560,mu(t,6.86,.4),Math.sin(t*5)*5,em('🛡️',0,0,330))+pal('A DEFENDER',960,960,130,'#fff',t,6.86,99,{som:C.tinta})+anillo(t,6.95,960,560,'#fff',700))}}];
// 4: «este vídeo lo ha pagado Cháloz»
const B5q4=[
{a:1.0,w:9,d:t=>{const e=mu(t,1.02,.45),s=mu(t,2.86,.4),q=(y,a,b,k)=>t<k?'':G(0,y,1,0,T(a,-395,0,44,'#8b88a8','r','start')+T(b,395,0,54,C.tinta,'b','end')+R(-395,32,790,4,'#e4e2f0',2),L(t,k,k+.12));
 const F=fondo(t,'#2f3fa8','#28379a',1);let r=G(960,540,e,-3+Math.sin(t*2.5)*1.2,R(-450,-400,930,850,'#0003',50)+R(-470,-430,940,860,'#fff',50)+P('M-470 -270V-380q0 -50 50 -50H420q50 0 50 50V-270Z','#19a37a')+T('TRANSFERENCIA',0,-318,82,'#fff')
  +(t>1.2?T('Para',-395,-150,44,'#8b88a8','r','start')+T('EL NARRADOR',395,-150,54,C.tinta,'b','end')+R(-395,-118,790,4,'#e4e2f0',2):'')+q(0,'Concepto','VÍDEO DEL BINGO',1.7)+(t>2.16?T('De',-395,150,44,'#8b88a8','r','start')+G(330,140,mu(t,3.1,.4),0,bola(1,0,0,78,0,{}))+(t>3.1?T('xALOzZ',220,160,60,C.tinta,'b','end'):T('···',395,150,70,C.tinta,'b','end')):''));
 if(t>1.2)for(let i=0;i<12;i++){const u=((t-1.2)*.55+H(i,7))%1;r+=em('💸',i%2?1500+H(i,3)*380:40+H(i,3)*380,1180-u*1350,120,L(t,1.2,1.5),Math.sin(t*4+i)*18)}
 return F+G(golpe(t,2.9,24),0,1,0,r+sello('PAGADO',900,880,120,C.rojo,t,2.86,-9))}},
{a:3.6,w:2,d:t=>plata(t,3.72,4.3,5.2)}];
