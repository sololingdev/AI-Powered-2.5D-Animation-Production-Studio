"""Local reference reader. Explicitly separate measurements from semantic suggestions."""
import base64,io,json,subprocess,hashlib,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
def document(path):
    path=Path(path);ext=path.suffix.lower()
    if ext=='.pdf':
        from pypdf import PdfReader
        text='\n'.join(p.extract_text() or '' for p in PdfReader(path).pages)
    elif ext=='.docx':
        with zipfile.ZipFile(path) as z:
            if z.getinfo('word/document.xml').file_size>12000000:raise ValueError('DOCX quá lớn')
            root=ET.fromstring(z.read('word/document.xml'))
        text='\n'.join(''.join(t.text or '' for t in p.iter() if t.tag.endswith('}t')) for p in root.iter() if p.tag.endswith('}p'))
    elif ext in ('.txt','.md'):text=path.read_text(encoding='utf-8-sig')
    else:raise ValueError('Cần TXT, MD, PDF hoặc DOCX')
    if not text.strip():raise ValueError('Không có văn bản, cần OCR trước')
    return text.strip()
def inspect(path,vision=None):
    path=Path(path);suffix=path.suffix.lower()
    result=dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    if suffix in ('.txt','.md','.pdf','.docx'):return dict(result,text=document(path))
    if suffix in ('.mp4','.mov','.webm','.mkv'):
        buf=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-protocol_whitelist','file,pipe','-i',str(path),'-t','60','-vf','fps=4,scale=128:72','-f','rawvideo','-pix_fmt','rgb24','-'],timeout=100)
        frames=np.frombuffer(buf,dtype=np.uint8).reshape(-1,72,128,3)
        if not len(frames):raise ValueError('Video quá ngắn')
        diff=np.abs(np.diff(frames.astype(float),axis=0)).mean(axis=(1,2,3))
        result.update(sampled_seconds=len(frames)/4,cuts=[(int(i)+1)/4 for i in np.where(diff>35)[0]],motion=float(np.median(diff)) if len(diff) else 0)
        im=Image.fromarray(frames[len(frames)//2])
    elif suffix in ('.jpg','.jpeg','.webp','.png'):
        im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    else:raise ValueError('Định dạng tham chiếu chưa hỗ trợ')
    result['size']=im.size;im.thumbnail((768,768))
    pix=im.quantize(colors=8).convert('RGB')
    result['palette']=['#%02x%02x%02x'%c for n,c in sorted(pix.getcolors(),reverse=True)]
    result['warmth']=round(float(np.clip((np.asarray(im,dtype=float)[:,:,0]-np.asarray(im,dtype=float)[:,:,2]).mean()/125,-1,1)),3)
    buf=io.BytesIO();im.save(buf,'JPEG',quality=86);result['image']=base64.b64encode(buf.getvalue()).decode()
    if vision:
        from .providers import request_chat
        result['notes']=request_chat([vision],[dict(role='user',content=[dict(type='text',text='Mô tả ngoại hình, phục trang, bối cảnh, ánh sáng bằng tiếng Việt. Chỉ mô tả.'),dict(type='image_url',image_url={'url':'data:image/jpeg;base64,'+result['image']})])])
    return result
def apply(data,ref,mode):
    if mode=='backdrop':data['backdrop']=ref['image']
    elif mode=='style':
        for s in data['shots']:s['warmth']=ref['warmth']
    elif mode=='motion':
        for s in data['shots']:s['move']=min(2,.45+ref['motion']/12)
    elif mode=='character':
        from .catalog import PALETTES
        colors=list(data.get('colors',PALETTES[data.get('palette','berry')]))
        colors[0]=ref['palette'][0];colors[2]=ref['palette'][-1];data['colors']=colors
    else:raise ValueError('Chế độ không hợp lệ')
    return data
def bake(encoded,dest):
    im=Image.open(io.BytesIO(base64.b64decode(encoded,validate=True)))
    if max(im.size)>2048:raise ValueError('Ảnh quá lớn')
    im.convert('RGB').save(dest/'reference.png')
