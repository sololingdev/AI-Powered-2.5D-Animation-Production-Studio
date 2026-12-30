import subprocess as sp,concurrent.futures as cf,sys
from pathlib import Path
d=Path('tet/video');d.mkdir(exist_ok=True)
fps=24
def render(a):
 b=min(316,a+10)
 path=d/f'{a}.mp4'
 with sp.Popen(['node','tet/movie.cjs',str(a),str(b),str(fps)],stdout=sp.PIPE) as proc:
  sp.run(['ffmpeg','-y','-v','error','-threads','1','-f','rawvideo','-pixel_format','rgba','-video_size','1280x720','-framerate',str(fps),'-i','-','-pix_fmt','yuv420p','-threads','2','-preset','veryfast','-crf','17',str(path)],stdin=proc.stdout,check=True)
  if proc.wait():raise RuntimeError(a)
 n=int(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',str(path)]))
 if n!=(b-a)*fps:raise ValueError(a)
 print(a,n,flush=True)
seq=list(range(0,316,10))
with cf.ThreadPoolExecutor(4) as pool:list(pool.map(render,map(int,sys.argv[1:]) if sys.argv[1:] else seq))
(d/'files.txt').write_text(''.join(f"file '{a}.mp4'\n" for a in seq))
sp.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(d/'files.txt'),'-i','tet/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','128k','-movflags','+faststart','../Chiec-banh-chung-thu-nam-v33.mp4'],check=True)
