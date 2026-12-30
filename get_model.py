from pathlib import Path
from urllib.request import urlopen
import hashlib
url='https://huggingface.co/rhasspy/piper-voices/resolve/main/vi/vi_VN/vais1000/medium/vi_VN-vais1000-medium.onnx'
for suffix,digest in [('', '0567643f67b8329a46b3f0b549befc58e1e7e21ef558677768068d23a41d8471'),('.json','19240ab1eb13e5eb9c7dd00f9d1de5db08ff88d591c5008cbd24f1a25f51e13a')]:
 p=Path('vi.onnx'+suffix)
 data=p.read_bytes() if p.exists() else urlopen(url+suffix,timeout=150).read()
 if hashlib.sha256(data).hexdigest()!=digest:raise ValueError('Kiểm tra lại phiên bản '+str(p))
 if not p.exists():p.write_bytes(data)
