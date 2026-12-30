"""Deterministic illustrated test subjects. Ground truth comes from vector coverage only."""
from PIL import Image,ImageDraw,ImageColor
from pathlib import Path
import math,random,sys,json
INK='#24203c'
skin=['#f5c39c','#b97654','#e7a078','#f4c498','#9f5e48']
hair=['#322844','#953c48','#1f4446','#74402d','#5c4579','#243254','#904e28']
clothes=['#138d85','#d86442','#534ebc','#c34171','#215782','#33935e','#995686']
def figure(i,view=0):
    ink=INK;tan=skin[(i*3+i//5)%5];tone=hair[(3*i+1)%7];shirt=clothes[(2*i+i//3)%7]
    accent=['#ffe07a','#fa967d','#91e6e0','#fff0da'][i%4]
    s=3;img=Image.new('RGBA',(336*s,512*s));d=ImageDraw.Draw(img)
    def coords(*xy):return tuple(round(v*s) for v in xy)
    def oval(x,y,w,h,c,k=3):
        d.ellipse(coords(x-w,y-h,x+w,y+h),fill=c,outline=ink if k else None,width=k*s)
    def box(x,y,w,h,c,r=9,k=3):
        d.rounded_rectangle(coords(x-w,y-h,x+w,y+h),r*s,c,outline=ink if k else None,width=s*k)
    def poly(pts,c,k=3):
        pts=[coords(x,y) for x,y in pts];d.polygon(pts,c)
        if k:d.line(pts+[pts[0]],ink,k*s,joint='curve')
    def line(pts,c=INK,w=3):d.line([coords(x,y) for x,y in pts],c,w*s,joint='curve')
    x=168+view*4;dx=93+(i%4)*4;dy=101+(i%3)*4
    for sign in [-1,1]:
        u=168+sign*25;box(u,407,18,53,'#383757',17);box(u+sign*5,462,25,17,shirt,14)
        box(u+sign*5,472,25,7,'#fff1d9',6,2)
        end=168+sign*(87+4*view);z=344+view*sign*13
        a=[(168+sign*44,290),(end,z)]
        for width,c in [(43,ink),(36,shirt)]:line(a,c,width)
        oval(end,z,19,19,tan)
    if i%3==1:poly([(123,268),(213,268),(236,382),(100,382)],shirt)
    else:box(168,320,57,62,shirt,22)
    box(168,269,19,21,tan,14)
    if i%4==0:
        poly([(119,273),(168,318),(217,273)],accent)
        box(168,351,30,13,accent,6)
    elif i%4==1:
        for y in range(310,370,18):line([(128,y),(208,y)],accent,8)
    elif i%4==2:
        line([(168,282),(168,376)],accent,4)
        for y in [307,331,355]:oval(180,y,5,5,accent,1)
    else:
        for a in (-1,1):line([(168+a*37,273),(168+a*21,347)],accent,12)
        box(168,352,31,17,accent,6)
    style=i%10
    oval(x,145,dx+9,dy+6,tone)
    if style in (0,6):
        for a in [-1,1]:oval(x+a*89,87,41 if style==0 else 27,43,tone)
    if style in (2,7):
        for a in [-1,1]:
            for j in range(4):oval(x+a*(92+4*math.sin(j)),140+j*26,23,29,tone)
    for a in [-1,1]:oval(x+a*dx,175,17,22,tan)
    oval(x,161,dx,dy-1,tan)
    oval(x,102,dx-2,54,tone)
    if style in (1,3,8):
        poly([(x-84,103),(x-80,40),(x-40,61),(x-12,22),(x+7,57),(x+63,31),(x+86,95)],tone)
    if style in (4,9):oval(x+34,53,36,33,tone)
    for n in range(5):
        u=x-74+37*n
        oval(u,110+12*math.sin(n*1.1+style),26+style%3*3,24+(n+style)%4*4,tone,0)
    if style in (3,5,6):
        box(x,106,102,12,accent,10)
    if style in (2,4,7,9):
        for n in range(6):oval(x-68+16*math.cos(n*math.pi/3),104+16*math.sin(n*math.pi/3),11,11,accent,1)
        oval(x-68,104,9,9,'#f38456',1)
    if style in (0,1,8):
        poly([(x+35,103),(x+75,80),(x+82,123)],accent)
        oval(x+40,104,10,10,accent,2)
    for a in [-1,1]:
        u=x+a*39+view*2
        oval(u,177,14,17,ink);oval(u-4,172,5,5,'white',0)
        oval(u+a*21,202,11,6,'#ed8b76',0)
    line([(x-12,216),(x,220),(x+12,216)],w=4)
    return img.resize((336,512),Image.Resampling.LANCZOS)
def fixture(i,v):
    fg=figure(i,v-1)
    bg=Image.new('RGB',fg.size,['#e9ecdf','#f9e7e0','#dae8f6'][v])
    bg.paste(fg,mask=fg.getchannel('A'))
    return bg,fg.getchannel('A').point(lambda a:255 if a>=128 else 0)
def create(root):
    root=Path(root);root.mkdir(parents=True,exist_ok=True)
    for i in range(20):
        d=root/f'role{i+1:02}';d.mkdir(exist_ok=True)
        for v in range(3):
            im,mask=fixture(i,v)
            im.save(d/f'view{v}.png');mask.save(d/f'view{v}-mask.png')
    (root/'README.txt').write_text('60 ảnh minh họa tự tạo để thử kỹ thuật. Ba biến thể tư thế mỗi vai. Mặt nạ lấy từ độ phủ hình vẽ trước khi ghép nền. Không có ảnh chụp thật. Không dùng bộ này để tuyên bố đạt kiểm thử độc lập.',encoding='utf8')
if __name__=='__main__':create(sys.argv[1])
