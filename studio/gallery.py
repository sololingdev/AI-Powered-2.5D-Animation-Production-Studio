from .puppet import *
from .director import ROOT,actor
from pathlib import Path
from tempfile import TemporaryDirectory
def gallery():
    out=ROOT/'assets/gallery';out.mkdir(parents=True,exist_ok=True)
    sheet=Image.new('RGB',(1500,110+319*((len(MOODS)+5)//6)),'#191833');d=ImageDraw.Draw(sheet)
    f=lambda sz: ImageFont.truetype(str(ROOT/'assets/fonts/Nunito_700Bold.ttf'),sz)
    d.text((40,24),f'MÂY   /   {len(MOODS)} sắc thái',font=f(44),fill='#fff2da')
    d.text((1450,49),'THƯ VIỆN NHÂN VẬT     •     2.5D',font=f(20),fill='#6bdec1',anchor='rm')
    with TemporaryDirectory() as t:
        p=Path(t)
        for i,n in enumerate(MOODS):
            a=actor({'palette':list(PALETTES)[i%4],'hair':HAIR[(i//3)%3],'shape':SHAPES[i%3]})
            costume(p,a)
            im=Image.open(p/'head.png').convert('RGBA')
            im.alpha_composite(eyes(n).img);im.alpha_composite(mouth(MOODS[n][2]).img)
            im=im.resize((330,330),Image.Resampling.LANCZOS)
            im.save(out/(n+'.png'))
            x=34+i%6*240;y=110+i//6*319
            d.rounded_rectangle((x,y,x+228,y+300),24,['#ccebe6','#ffcfb5','#eee0fd','#f9e4a8'][i%4])
            thumb=im.resize((222,222),Image.Resampling.LANCZOS)
            sheet.paste(thumb,(x+3,y+5),thumb)
            d.text((x+114,y+237),MOODS[n][0],font=f(22),anchor='mm',fill=INK)
            d.text((x+114,y+269),n,font=f(16),anchor='mm',fill='#574869')
    sheet.save(out/'May25-v3.png')
if __name__=='__main__':gallery()
