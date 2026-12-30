"""Validated, atomic local project persistence (no arbitrary paths from UI)."""
import json, os, re, tempfile, uuid
from pathlib import Path
from .director import ROOT, plan, read

def atomic_json(path, data):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.'+path.name, dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

class Projects:
    def __init__(self, root=None):
        self.root = Path(root) if root is not None else ROOT/'projects'/'saved'
    def path(self, project_id):
        if not isinstance(project_id,str) or not re.fullmatch(r'[a-f0-9]{32}',project_id):
            raise ValueError('Mã dự án không hợp lệ')
        return self.root/project_id/'film.json'
    def save(self, film, project_id=None):
        plan(film)
        project_id = project_id or uuid.uuid4().hex
        path = self.path(project_id)
        if path.exists() and read(path).get('cast_lock') and not film.get('cast_lock'):
            raise ValueError('Không thể xóa khóa của dự án đã ghim')
        atomic_json(path, film)
        return project_id
    def load(self, project_id):
        data=read(self.path(project_id)); plan(data); return data
    def list(self):
        result=[]
        for f in self.root.glob('*/film.json'):
            try:
                data=self.load(f.parent.name)
                result.append({'id':f.parent.name,'title':data.get('title','Phim của tôi'),'shots':len(data['shots']),'updated':f.stat().st_mtime})
            except (ValueError,OSError,TypeError,KeyError): continue
        return sorted(result,key=lambda x:x['updated'],reverse=True)
