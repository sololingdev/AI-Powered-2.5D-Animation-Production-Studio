const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas'),fs=require('fs'),{Stage}=require('../studio/stage.cjs')
GlobalFonts.registerFromPath('assets/fonts/Nunito_700Bold.ttf','N')
const {lines}=require('./cut.json'),amplitude=require('./mouth.json')
const cast={
 may:['#e24431','#881f30','#211d32','kid'],me:['#ffcd63','#bb6436','#251b31','long'],
 ba:['#a56042','#542d35','#9a8c90','bun'],bo:['#377885','#153447','#201c2a','crop'],
 tu:['#545969','#272539','#534855','silver'],mc:['#b34067','#72224b','#371e34','long'],
 vendor:['#677b5d','#2b4042','#43303b','hat'],lan:['#658db9','#384378','#452730','kid'],
 an:['#e78a4a','#843937','#30222e','crop'],fish:['gold']}
const stage=new Stage(cast),W=1280,H=720,canvas=createCanvas(W,H),c=canvas.getContext('2d'),{sin,cos,PI,abs,min,max}=Math
const ink='#321e2b',paper='#fff2cb',skin='#ffc18d',clamp=x=>min(1,max(0,x)),ease=x=>(x=clamp(x),x*x*(3-2*x))
let t,u,i,line,plates
function save(x=0,y=0,s=1,a=0){c.save();c.translate(x,y);c.rotate(a);c.scale(s,s)}
function end(){c.restore()}
function grad(x,y,X,Y,...cols){let g=c.createLinearGradient(x,y,X,Y);cols.forEach((z,j)=>g.addColorStop(j/(cols.length-1),z));return g}
function paint(f,w=0,col=ink){if(f){c.fillStyle=f;c.fill()}if(w){c.lineWidth=w;c.strokeStyle=col;c.stroke()}}
function o(x,y,r,f,h=r,w=0,col=ink,a=0){c.beginPath();c.ellipse(x,y,r,h,a,0,7);paint(f,w,col)}
function b(x,y,w,h,f,r=0,d=0,col){c.beginPath();c.roundRect(x,y,w,h,r);paint(f,d,col)}
function p(v,f,w=0,col=ink){c.beginPath();c.moveTo(v[0],v[1]);for(let j=2;j<v.length;j+=2)c.lineTo(v[j],v[j+1]);if(f)c.closePath();paint(f,w,col)}
function q(x,y,a,d,X,Y,col,w){c.beginPath();c.moveTo(x,y);c.quadraticCurveTo(a,d,X,Y);paint(null,w,col)}
function txt(x,y,s,n,f=paper,width=1160){c.textAlign='center';c.textBaseline='middle';c.fillStyle=f;c.font='bold '+n+'px N';c.fillText(s,x,y,width)}
function star(x,y,r){p(Array.from({length:10},(_,j)=>[x+sin(j*PI/5)*r*(j%2?.46:1),y-cos(j*PI/5)*r*(j%2?.46:1)]).flat(),'#ffe076',1,'#bf6631')}
function camera(x,y,s){save(x,y,s);b(-48,-26,96,59,'#232435',8,3);b(-40,-34,23,9,'#b6af94',3);b(-48,-19,96,14,'#887b74');o(3,4,29,ink,29,4,'#ccc4aa');o(3,4,21,grad(-15,-15,16,20,'#78c9d5','#11203e','#297e88'));o(-5,-3,6,'#ffffffbf');o(35,-12,3,'#ff6a5b');end()}
function actor(id,x,y,s,look=0,m='warm',act='',phase=0){
 let [coat,shade,hair,style]=stage.enter(id),kid=style==='kid',old=id==='ba'||id==='tu',g=look*13,walk=act==='run'?sin(phase)*32:0
 let talking=line?.speaker===id,mouth=talking?amplitude[Math.floor(t*60)]||0:0
 save(x,y-abs(walk)*s*.24,s)
 let foot=kid?207:259
 o(8,foot+4+abs(walk)*.24,89,'#210e204d',14)
 for(let d of [-1,1]){
  let X=d*(24+walk),Y=foot-abs(walk)*.55+walk*d*.53
  p([23*d,146,X,Y-10],null,33,'#302639');b(X-20,Y-18,45,20,'#492c31',9,2);q(X-15,Y-6,X,Y-3,X+21,Y-7,'#b48158',3)
 }
 if(style==='long')b(-81,-66,161,196,hair,53,3)
 if(style==='bun')o(-look*80,-38,36,hair,39,3)
 let hem=foot-(kid?48:60)
 p([-42,55,42,55,56,hem,-56,hem],grad(-44,60,50,hem,coat,coat,shade),3)
 q(-52,hem-13,0,hem-8,52,hem-13,'#ffc88890',3)
 p([-36,61,0,100,38,60],shade,2)
 if(id==='may')star(0,122,17)
 if(id==='bo')for(let j of [123,138,153])p([-48,j,48,j],null,5,'#8ac0b4')
 if(id==='tu')p([-40,62,-5,153,39,60],null,5,ink)
 for(let d of [-1,1]){
  let X=d*(60-walk),Y=hem-7
  if(act==='hold'){X=d*28;Y=118}
  if(act==='offer'){X=d*29+look*(52+21*ease((t-(line?.start??t))/.52));Y=119+7*d}
  if(act==='wave'&&d===(look||1)){X=d*(104+12*sin(phase));Y=20}
  if(act==='think'&&d===look){X=26*d;Y=75}
  if(act==='hug'){X=-16*d;Y=103}
  for(let [w,color] of [[39,ink],[34,shade],[26,coat]])q(d*42,83,d*77,125,X,Y,color,w)
  o(X,Y,16,skin,17,2);o(X-10*d,Y-9,7,skin,8,1.5)
 }
 if(id==='tu'&&i!==18)camera(0,act==='snap'?88:150,.78)
 save(0,0,kid?1.12:1,m==='shy'?look*.07:m==='sleep'?.15:0)
 let wide=id==='bo'?88:id==='me'?76:82
 o(0,-23,wide+6,grad(-61,-95,30,10,old?'#dfc7a8':'#65404a',hair,hair),83,3)
 for(let d of [-1,1]){o(d*wide,12,16,'#f6a572',19,2);o(d*wide,13,8,'#e97d5f',10)}
 o(0,0,wide,grad(-54,-58,55,69,'#ffe3a8','#ffc591','#f6a36f'),77,3)
 for(let d of [-1,1])o(d*49+g,28,20,'#eb6b5a66',11)
 o(-18,-66,62,hair,30,0,ink,-.31);o(48,-57,43,hair,22,0,ink,.65)
 if(style==='crop'||kid)p([-70,-53,-87,-94,-44,-81,-23,-116,2,-92,45,-98,70,-68,3,-61],hair)
 if(id==='may')star(54,-51,19)
 if(style==='hat'){p([-123,-55,0,-129,120,-55],'#efbe77',3);q(-122,-55,0,-42,120,-55,'#a16d3b',5)}
 if(style==='silver')for(let d of [-1,1])q(77*d,-46,83*d,-24,79*d,-5,'#b6aba4',9)
 if(id==='ba')q(-70,-51,-48,-74,-8,-79,'#ffe5c0',5)
 if(id==='me'||id==='mc')for(let d of [-1,1])o(d*84,31,5,'#ffe295')
 const surprise=m==='shock',soft=m==='shy'||m==='tear'||m==='sad',smile=m==='laugh',closed=smile||m==='sleep'||(t+id.length*.41+x*.0002)%4.23<.13
 for(let d of [-1,1]){
  let X=d*34+g,Y=5,rx=(kid?19:16)*(d*look>0?.88:1),ry=surprise?23:kid?20:16
  let a=soft?-9:m==='focus'?9:0,L=surprise?-34:m==='ask'&&d===-1?-34:-23
  q(X-d*15,L+a,X,L-8,X+d*15,L-a*.63,hair,old?5:4)
  if(closed)q(X-14,Y+3,X,Y+(smile?-15:16),X+14,Y+3,ink,4)
  else{
   o(X,Y,rx,'#fff6e5',ry,2)
   let E=X+look*4,F=Y+(m==='shy'?6:(m==='focus'?4:0))
   o(E,F,rx*.67,grad(E,F-10,E,F+12,'#271520','#452238','#bc652d'),ry*.87)
   o(E,F-1,rx*.47,ink,ry*.62);o(E-3,F-6,4.2,'#fff');o(E+5,F+4,1.7,'#fff')
   if(m==='tear'){q(X-11,17,X,24,X+11,17,'#fff6da',3);o(X+11*d,23,3,'#fff6da',6)}
  }
  if(id==='tu')o(X,6,28,'#ffe4c416',27,3,'#493039')
  if(old)q(X+13*d,24,X+21*d,26,X+24*d,23,'#c8795b',1.8)
 }
 if(id==='tu')p([g-6,4,g+6,4],null,3)
 q(g+3,17,g+10,22,g,23,'#cd7256',2.5)
 if(smile||mouth>.1||surprise||m==='ask'){
  let h=smile?(talking?6+mouth*12:14):4+mouth*10,w=smile?20:surprise?9:8+mouth*8
  o(g,43,w,'#662333',h,2);o(g,43+h*.46,w*.65,'#f28473',h*.36)
 }else q(g-14,40,g,soft&&m!=='tear'?31:m==='focus'?41:55,g+14,40,ink,3.4)
 end()
 if(act==='snap')camera(g,12,1.1)
 end()
}
function fish(x,y,r,puff=0){
 stage.enter('fish');save(x,y+6*sin(3*t),r/80)
 o(0,0,79,grad(-56,-67,56,67,'#ffffff88','#cbeef829','#87dfea60'),79,2.7,'#efffff')
 p([35,1,67,-23,63,18],'#ed8832',2)
 o(0,0,51+puff*13,grad(0,-43,0,44,'#ff9a32','#ffd450','#fff4bf'),43+puff*15,3)
 for(let X of [-28,4]){o(X,-6,15,'white',19,2);o(X-4,-5,8,ink,12);o(X-6,-9,3,'white')}
 o(-13,18,6,'#a94c33',puff?10:5);o(30,14,17,'#f7a432',9,2,ink,sin(t*9)*.42)
 q(-64,-28,-56,-54,-30,-62,'#ffffffdc',7);o(-17,-67,4,'white');end()
}
function blossom(x,y,r){save(x,y,r);for(let j=0;j<5;j++){c.rotate(PI*.4);o(0,10,8,'#ffb0aa',12)}o(0,0,6,'#f29158');end()}
function branch(x,y,s){save(x,y,s);q(0,0,170,40,343,178,'#482236',12);for(let j=0;j<7;j++){let X=40+j*40,Y=18+j*19;p([X,Y,X+35,Y-52],null,4);blossom(X+35,Y-52,.74);blossom(X,Y,1.2);blossom(X-18,Y-12,.49)}end()}
function lamp(x,y,s){save(x,y,s,.05*sin(t*1.6+x));p([0,-400,0,156],null,7,'#76332c');o(0,0,91,grad(-90,0,87,6,'#941837','#ff6532','#e1311b','#7e1330'),109,3,'#842638')
 for(let j=-2;j<=2;j++)q(11*j,-92,51*j,0,11*j,92,'#ffbe645c',3)
 for(let d of [-1,1])b(-37,94*d-10,74,21,'#edac4b',5)
 b(-11,129,22,66,'#bb3431',7);end()}
function cake(x,y,s=1,kind=''){
 save(x,y,s,kind==='bent'?-.13:.02);o(0,78,111,'#220f184d',22)
 if(kind==='tri'){p([-100,69,1,-94,92,69],'#406c39',4);p([-49,0,51,0,49,7,-52,7],'#ffe1a0');p([0,-90,0,68],null,7,paper)}
 else{
 b(-91,-74,182,162,'#203f31',15,4);b(-91,-87,182,158,grad(-90,-83,96,72,'#90aa43','#416831','#29563c'),15,3)
 for(let j=0;j<8;j++)p([-86,-60+j*16,86,-80+j*16],null,2,'#d7ed8433')
 p([-83,-80,3,-10,83,-80],null,4,'#193c28')
 for(let d of [-1,1]){p([d*32,-86,d*32,87],null,7,paper);p([-91,d*30,91,d*30],null,6,paper)}
 for(let d of [-1,1])o(32+d*11,-32,14,null,6,4,paper,-d*.56)
 if(kind==='bent'){save(75,-26,1,.35);b(-26,-38,52,77,'#b92627',4);blossom(0,0,.69);end()}
 }end()
}
function board(y){b(0,y,W,800,grad(0,y,0,y+285,'#ecaf6e','#a55a36','#572d28'));for(let j=0;j<30;j++)q(0,y+j*11,620,y+j*11+9,1280,y+j*11,'#572c241c',2)}
function leaf(x,y,s,a){save(x,y,s,a);o(0,0,52,grad(-52,0,52,0,'#254f32','#68a143','#1d5837'),136,2,'#174835');for(let j=-4;j<=4;j++)for(let d of [-1,1])q(0,j*23+13,20*d,j*23,42*d,j*19-26,'#bdd37277',2);p([0,-132,0,153],null,4,'#c1ce6e');end()}
function bowl(x,y,s,k){save(x,y,s);o(0,48,94,'#45252377',19);o(0,-2,99,grad(-90,0,94,0,'#c3c5ab','#fff5dc','#8eb7af'),61,3);o(0,-15,100,'#254257',32,5,paper)
 if(k<2)for(let j=0;j<175;j++){let X=(j*67%176)-88,Y=-14+(j*29%52-39)*Math.sqrt(1-X*X/8000);o(X,Y,7,k?'#ffcc45':'#fff9e2',4,1,k?'#d88d27':'#dfc485',j)}
 if(k===2)for(let j=0;j<4;j++){save(j*26-41,-20,1,j*.4-.5);b(-19,-26,45,52,'#b9554b',9,2);b(-17,-14,41,11,paper,4);end()}
 if(k===3)o(0,-16,93,'#94cddc',24)
 q(-72,32,0,59,72,32,'#266581',5);end()}
function pot(x,y,s){
 save(x,y,s)
 for(let j=-4;j<=4;j++)o(j*30,83,23,j%2?'#ff722d':'#ffca55',30+12*sin(j+t*7))
 b(-147,-86,294,164,grad(-145,0,150,0,'#102438','#427077','#172337'),36,4)
 o(0,-77,148,'#85a8a2',27,5);o(0,-79,137,'#365451',20)
 for(let j=0;j<11;j++){let a=(.39*t+j*.26)%1;o(91*sin(j*4)+a*26*sin(t+j),-79-214*a,12+a*36,'rgba(255,250,220,'+.26*(1-a)+')',19+a*38)}end()
}
function family(x,y,s,withTu){
 save(x,y,s)
 actor('me',-282,0,.92,0,'warm');actor('bo',277,-11,.96,0,'laugh')
 actor('ba',withTu?-101:0,18,.87,0,'laugh')
 if(withTu)actor('tu',92,0,.94,0,'laugh')
 actor('may',0,137,.73,0,'laugh','wave')
 end()
}
function photo(x,y,s,last){
 save(x,y,s,-.043);b(-407,-171,814,545,paper,5);b(-385,-145,770,429,'#a0bdb3');b(-385,107,770,177,'#dda265')
 c.save();c.beginPath();c.rect(-385,-145,770,429);c.clip()
 const time=t,voice=line;t=1.52;line=null;stage.photo(()=>{family(0,10,.96,last);if(last)fish(83,148,59,1)});t=time;line=voice
 c.restore();txt(0,329,last?'Tết 2027':'Tết 2026',36,'#744333');b(-15,-191,30,64,'#bd8652',4);end()
}
function street(){
 if(u<4.5){branch(-70-u*30,60-u*15,1.42);return}
 if(u<10.6){
 // Cargo tricycle with seated courier. Far foot is occluded by the frame.
 let a=u-4.5,X=1710-a*340
 for(let j=0;j<2;j++)actor(j?'lan':'an',j?756-26*a:892-26*a,357+a*12+j*6,.48+a*.018,-1,'laugh','run',t*14+j)
 save(X,474,1)
 for(let D of [-151,151]){
  save(D,0,1,-a*340/89);o(0,0,88,null,88,11);for(let j=0;j<16;j++){c.rotate(PI/8);p([0,0,89,0],null,2,'#554349')}end()
 }
 p([-151,0,-121,-148,6,1,151,0,58,-120,-118,-116],null,11,'#1c625f')
 b(-144,-168,61,13,ink,5)
 // Side profile rider, fixed hips, bent knee and rotating pedal.
 stage.enter('vendor')
 p([46,-122,45,-69,-10,-66,-27,-114], '#343046',4)
 b(4,-226,91,117,'#446654',29,3)
 save(30,-267,.69);o(0,0,61,skin,75,4);o(31,-30,49,'#352332',63);o(-49,5,7,ink,9);p([-109,-36,22,-124,103,-44],'#f6c578',5);q(-50,31,-43,36,-33,29,ink,3);end()
 p([47,-200,-39,-146,-94,-158],null,26,'#365748');o(-96,-158,13,skin)
 let A=-a*340/77,xx=36*cos(A),yy=36*sin(A)
 p([0,0,xx,yy],null,6);p([40,-111,-37+xx*.52,-71+yy*.66,xx,yy-8],null,30,'#353247');o(xx-7,yy-7,26,ink,10)
 b(113,-177,152,98,'#ab5f30',7,4);save(156,-141,.84,-1.14);branch(0,0,1);end();end()
 }else{
 let a=ease((u-10.6)/4.4);lamp(180-a*327,158,1.5+a);lamp(1100+a*327,158,1.5+a)
 save(640,236, .79+a*.28);b(-474,-69,948,138,'#9a2324',6,4,'#fcc05a');txt(0,-19,'NGÀY HỘI GÓI BÁNH CHƯNG',45);txt(0,29,'GÓI TRỌN YÊU THƯƠNG  •  ĐÓN TẾT SUM VẦY',21,'#ffd58c');end()
 }
}
const starts=[0,8,23,40,55,70,85,98,110,125,145,160,180,200,217,237,252,277,306,316]
const cuts=[[0,2,5.3],[0,4.5,10.6],[0,7.9,11,14],[0,8.3,11.5],[0,7.5,11.9],[0,5.2,9],[0,4,8],[0,6],[0,5,10],[0,8.8,14],[0,7,11],[0,2,4,6,8,14],[0,3,5,12,16],[0,6,12],[0,7,12],[0,6,10],[0,2,9,12.6,17.6],[0,5,7,10,26],[0,6]]
function beat(){
 const M=(x,y,s,m,a='',g=1)=>actor('may',x,y,s,g,m,a),B=(x,y,s,m,a='',g=-1)=>actor('ba',x,y,s,g,m,a)
 function insert(){board(0);leaf(1120,358,2,.6);leaf(132,321,1.88,-.56)}
 const cap=(v,x=640,y=115,n=35)=>{b(x-248,y-31,496,62,'#412031dc',31);txt(x,y,v,n,paper,461)}
 switch(i){
 case 1:case 17:
  if(u<2){insert();cake(735-87*u,352,3.28,'bent')}
  else if(i===17&&u<9){
   board(0);cake(294,330,1.94,'bent');save(817,343,1,-.038);b(-344,-218,688,436,'#af2826',12);b(-327,-200,654,400,paper,10)
   ;['Gửi bác Tư!','Cảm ơn bác vì đã lưu giữ Tết','cho mọi người.','Năm nay bác nhớ vào trong ảnh nhé!','Mây và Cá Nóc'].forEach((v,j)=>txt(0,[-130,-55,-8,54,135][j],v,j?31:42,'#932f28',611));end()
  }else if(i===1||u<12.6){let zoom=i===1&&u<5.3;actor('tu',731,zoom?309:262,zoom?3.43:1.93,-1,u<(i===1?4:10)?'shock':'tear','hold');cake(526,656,1.56,'bent')}
  else if(u<17.6){M(525,312,2.25,u<15?'shy':'warm','hug');fish(896,345,112)}
  else{M(368,352,1.32,'warm','offer');actor('tu',837,212+134*ease((u-17.6)/1.5),1.48,-1,u<21?'tear':'laugh','offer');cake(635,484,1,'bent');fish(164,218,81)}
  if(i===1&&u>7.32)o(610,280,1000*ease((u-7.32)/.68),paper)
 break
 case 2:street();break
 case 3:
  if(u<7.9){actor('mc',624,236,1.32,0,'warm','wave',u);lamp(207,85,.85);lamp(1064,86,.8);board(471);for(let j=0;j<5;j++)cake(299+j*170,513-.08*(j-2)**2,.7*ease((u-1-j*.74)/.46))}
  else if(u<14){let a=ease((u-7.9)/1.2);actor('may',117+a*325,319,1.54,1,u<11?'laugh':'focus',a<1?'run':'think',u*12);fish(837,303,139,u>10?1:0);board(544);cake(791,524,.9)}
  else{actor('tu',658,266,1.95,0,'warm',u>15?'snap':'hold');if(u>15.9)b(0,0,W,H,'rgba(255,245,220,'+clamp(1-(u-15.9)*3)+')')}
 break
 case 4:case 7:
  if(i===4&&u>=8.3){M(372,347,1.39,u<11.5?'ask':'laugh','think');B(884,276,1.4,u<11.5?'warm':'laugh');board(532);bowl(670,526,1.13,0)}
  else{board(0);let j=i===4?min(2,Math.floor(u/2.77)):min(2,Math.floor(u/4))
   leaf(619,377,2.6,1.35)
   for(let k=0;k<3;k++){let x=249+k*384;bowl(x,372-(j===k?65*sin(PI*(i===4?u/2.77:u/4)%PI):0),j===k?1.67:1.27,k);txt(x,495,(i===4?['Nếp · 650 g','Đậu xanh · 400 g','Ba chỉ · 300 g']:['Trộn chút muối','Đồ chín, giã nhuyễn','Ướp 30–60 phút'])[k],29,paper,354)}
   cap(i===4?'Cho 5 chiếc bánh':'Sơ chế phần nhân')
  }break
 case 5:
  M(300,304,1.38,u>9?'shock':'focus','offer');board(492);bowl(810,454,2.27,3)
  leaf(542,399,1.25,1.1+sin(u*2)*.24);leaf(923,431,1.32,1.4)
  fish(790,176+196*ease((u-7)/1.2),94,u>8?1:0)
  if(u>7.5)for(let j=0;j<15;j++){let a=(u+j*.21)%1;o(788+sin(15*j)*234*a,413-222*sin(PI*a),7,'#abeafaac',12)}
 break
 case 6:
  actor('me',322,243,1.48,1,'warm','offer');M(864,335+(u>8?63*ease(u-8):0),1.23,u>8?'sleep':'ask','think',-1);board(478);bowl(342,493,1.27,0);bowl(845,505,1.27,1)
  txt(338,591,'Nếp 4–8 tiếng',29);txt(846,591,'Đậu 2–4 tiếng',29)
  if(u>8)txt(1006,228,'z  Z',38+sin(u*3)*4)
 break
 case 8:
  M(335,316,1.52,u<6?'ask':'focus','think');fish(872,289,u<6?115:174,ease((u-4)/2));board(492)
  for(let j=0;j<4;j++)o(511+92*j,504,42,grad(0,475,0,555,'#ffe77f','#db841f'),37,2)
  if(u>7)cap('Đã tìm thấy thủ phạm!',856,85,30)
 break
 case 9:case 11:
  if(u>=10){M(378,309,1.45,'ask','think');B(880,235,1.44,'laugh','offer');board(503);cake(720,495,.98)}
  else{insert();b(433,138,414,381,'#995032',12,14,'#623320');b(463,166,354,329,'#39292b')
   if(i===9){for(let j=0;j<4;j++){save(640,330,1,j*PI/2);leaf(0,-89-169*(1-ease((u-j*1.95)/1.4)),1.74,1.57);end()}}
   else{cake(640,340,1.91);for(let j=0;j<4;j++){save(640,338,1,j*PI/2);p([62,-169,62,-169+337*ease((u-2*j)/1.4)],null,14,'#ffd783');end()}}
   for(let d of [-1,1]){let x=640+d*(220+67*cos(PI*u));p([640+700*d,571,x,394],null,78,'#82412a');o(x,383,48,skin,51,3)}
   cap(i===9?'Khuôn 12 × 12 cm':'4 sợi lạt · Buộc vừa tay',640,72,28)
  }break
 case 10:
  if(u<14){b(0,0,W,H,grad(0,0,W,H,'#123638','#32786a','#062833'))
   for(let j=0;j<5;j++){
    let a=.55+.39*ease(u/14),X=518,Y=515-j*(99-66*ease((u-9-j*.6)/2))-580*(1-ease((u-j*1.22)/1.21)),w=195*cos(a),h=195*sin(a),color=['#fff6d2','#efb537','#da6751','#efb537','#fff6d2'][j]
    p([X-w-h,Y+(w-h)*.26,X+w-h,Y-(w+h)*.26,X+w+h,Y-(w-h)*.26,X-w+h,Y+(w+h)*.26],color,5,'#9a683a')
    if(Y>0)txt(1003,518-j*92,(j+1)+'    '+['Nếp','Đậu','Thịt','Đậu','Nếp'][j],36)
   }
  }else{M(312,304,1.54,'focus','think');fish(921,257,126,1);for(let j=0;j<5;j++){b(487+j*144,441,135,84,paper,15);txt(555+j*144,482,'THỊT',32,'#9d3424')}}
 break
 case 12:
  if(u<14){let a=ease((u-6)/1.2)*(1-ease(u-7.6));M(341+212*a,315+162*a,1.53,u<4?'focus':u<8?'shock':'sad','offer')
   fish(998,276,103,u>4?1:0);board(508)
   if(u<8){b(490,429,278,111,'#84462d',6,6);leaf(625,438,1.13,1.44+ease((u-2)/1.5))
    for(let j=0;j<62;j++){let h=(u+j*.016)%1;o(617+sin(j*64)*198*h,419+(u<2?-172*sin(PI*h):127*h),7,j%2?paper:'#efab46',4)}
    if(u>4)for(let j=0;j<3;j++)p([403,404+j*19,962,287+j*5],null,5,'#ffdc91')
   }else{cake(511,483,1,'tri');cake(831,483,1)}
  }else{M(322,339,1.46,'shy','hug');B(818,290,1.61,'laugh','offer');board(531);cake(583,499,.83,'tri')}
 break
 case 13:
  if(u<3){actor('tu',647,265,1.95,0,'warm',u>1.6?'snap':'hold');board(520);for(let j=0;j<4;j++)cake(321+201*j,517,.72)}
  else if(u<12){photo(727,260,.95,false);M(184,424,1.35,'ask','think')}
  else{M(351,335,1.39,u<16?'sad':'focus',u<16?'think':'offer');B(895,269,1.44,'warm','offer');board(511);b(625-195*ease((u-16)/3),457,217,95,'#9f6336',7,8,'#623824')}
 break
 case 14:case 15:
  M(281,333,1.21,u<6?'ask':i===15?(u>15?'laugh':'warm'):(u<8?'shock':'warm'),'think')
  if(i===14){actor('bo',1002,233,1.27,-1,'warm','offer');if(u>5)cap('5–10 tiếng  •  Luôn ngập nước',640,99,27)}
  else B(969,297,1.46,u<17?'warm':'laugh','hug')
  pot(615,452,1.18);fish(616,193,62)
 break
 case 16:
  if(u<6){actor('tu',961,279,.77,-1,'warm','snap');M(338,292,1.64,'focus','offer');fish(772,311,98);board(485);b(513,439,232,125,'#bd2721',6);p([585+sin(19*u)*34,507,469,396],null,13,'#ffd45f')}
  else if(u<10){actor(u<8?'bo':'me',851,243,1.26,-1,'warm','hold');pot(504,442,1.33)}
  else{board(451);for(let j=0;j<5;j++)cake(209+219*j,438,.95,j===4?'bent':'');cap('Sáng 29 tháng Chạp')}
 break
 case 18:
  if(u<10){family(723,265,1.13,true);for(let d of [-1,1])p([162,340,162+91*d,588],null,12);camera(162,303,1.72)
   let a=ease((u-5)/2),e=ease((u-8.2)/1.67)
   if(u>5)branch(231,-21,1.33)
   fish(176+390*a+221*e,186+44*a+184*e,77,u>7?1:0)
   if(u>6.4&&u<9.4)txt(1089,120,String(3-Math.floor(u-6.4)),101)
  }else if(u<26){let s=1.48-.59*ease((u-10)/12);p([0,142,1280,78],null,7,'#daa478');photo(640,265,s,true);if(u<10.6)b(0,0,W,H,'rgba(255,253,229,'+clamp(1-(u-10)*2)+')')}
  else{b(0,0,W,H,grad(0,0,W,H,'#ffe193','#f8af6a'));branch(-60,0,1.4);txt(640,252,'MÂY VÀ CÁ NÓC   /   TẾT 2027',28,'#913530');txt(640,347,'Chúc mừng năm mới!',74,'#852a31');txt(640,446,'Tết là khi không ai bị bỏ quên.',33,'#833e34')}
 break
 case 19:
  M(361,305,1.55,u<7?'ask':'shock','think');fish(893,281,141,u>6?1:0);board(483);bowl(840,502,1.56,5);if(u>6)leaf(1060,432,.92,1.22);if(u>8.7)txt(1123,152,'Ợ!',65)
 }
}
const subs=fs.readFileSync('tet/source.srt','utf8').trim().split(/\r?\n\r?\n/).map(r=>{let [n,t,...v]=r.split(/\r?\n/);return [...t.split(' --> ').map(x=>x.replace(',','.').split(':').reduce((a,b)=>a*60+Number(b),0)),v.join(' ')]})
function frame(T){
 t=T;stage.begin();i=starts.findIndex(s=>s>t);u=t-starts[i-1];line=lines.find(l=>t>=l.start&&t<l.end)
 let list=cuts[i-1],j=list.findLastIndex(z=>u>=z),a=ease((u-list[j])/((list[j+1]??starts[i]-starts[i-1])-list[j]))
 let k=i===2?u<4.5?0:1:i===6||i===14||i===15||i===16&&u<10?3:i===3?1:2
 let streetView=i===2,zoom=streetView?1.15+.16*a:1.13+.045*a,dx=(j%2===0?1:-1)*(a-.5)
 c.lineCap=c.lineJoin='round'
 c.drawImage(plates,k%2*836+4,Math.floor(k/2)*470+4,828,462,640-640*zoom-dx*93,360-360*zoom-(streetView?dx*93:0),W*zoom,H*zoom)
 b(0,0,W,H,k===3?'#14103130':'#3f1d2448')
 let close=[3,4,5,12,13,15,16,17,18,19].includes(i)&&j%2===1&&!(i===17&&u<9)&&!(i===18&&u>=10)
 let scale=close?1.12+.045*(1-a):1+.045*a
 let fx=close?(i===15?815:i===14?500:i===13?605:529):640
 // Intentional cutaways, keep the sight line on one side of the 180° axis.
 if(i===15){
  scale=j===0?1.55+.13*a:j===1?1.77-.08*a:1.01+.06*a
  fx=j===0?69:j===1?1225:640
 }
 if(i===13&&j===3){scale=1.86;fx=1100}
 if(i===17&&j===2){scale=1.25+.17*a;fx=925}
 if(i===14&&j===0){scale=1.04;fx=640}
 save(fx,322,scale);c.translate(-fx,-322);beat();end()
 if((k<3&&![4,7,9,10,11].includes(i))||i===18&&u>=26){
  for(let z=0;z<12;z++){let x=(z*207+49*t+sin(t+z)*41)%1340,y=(z*129+t*68)%810;o(x,y,5+z%5,'#ffb9adac',2+z%3,0,ink,t+z)}
 }
 if(k===3)b(0,0,W,H,grad(0,180,0,720,'#ffad4b00','#ff842331'))
 if(i===15||i===13||i===17){
  const shade=c.createRadialGradient(640,344,270,640,344,755)
  shade.addColorStop(0,'#240f2400');shade.addColorStop(1,'#190c2395');b(0,0,W,H,shade)
 }
 if(i===2&&u<4.5){b(0,0,W,H,grad(0,20,0,710,'#3a212407','#261120b0'));txt(640,348,'Chiếc bánh chưng thứ năm',67);txt(640,270,'M Â Y   &   C Á   N Ó C      /      T Ế T   2 0 2 7',22);txt(640,434,'24 giờ trước   •   28 tháng Chạp',26)}
 let sub=subs.find(([a,b])=>a<=t&&t<b)
 if(sub){let s=sub[2];c.font='bold 33px N';let w=min(1146,c.measureText(s).width+57);b(640-w/2,601,w,64,'#180e1ce3',18);txt(640,632,s,33,'#fff8e6',w-31)}
 if(t>315.6)b(0,0,W,H,'rgba(0,0,0,'+clamp((t-315.6)*2.5)+')')
}
async function run(){
 plates=await loadImage('tet/plates.png')
 if(process.argv[2]==='check'){
 let j=0;for(let v of [1,3,9,15,21,25,34,42,53,65,81,93,106,116,133,142,149,166,173,186,199,209,231,241,248,258,264,273,285,299,310,314]){frame(v);fs.writeFileSync('../check/'+String(j++).padStart(2,'0')+'.png',canvas.toBuffer('image/png'))}
 }else{
 let fps=+process.argv[4]||24
 for(let n=+process.argv[2]*fps;n<+process.argv[3]*fps;n++){frame(n/fps);if(!process.stdout.write(canvas.data()))await new Promise(r=>process.stdout.once('drain',r))}
 }
}
run().catch(e=>{console.error(e);process.exitCode=1})
