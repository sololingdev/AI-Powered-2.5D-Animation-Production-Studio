"""The order is also used by the contact sheet and the local editor."""
MOODS={
# label, eyes, mouth, brow slope, head tilt, hand pose, accent, beat rate, Vietnamese hints
'joy':('Hỉ · Vui','happy','laugh',0,-7,'cheer','sun',1.5,'vui|tuyệt|hoan hô|haha|mừng|thích quá'),
'anger':('Nộ · Giận','sharp','teeth',-1,6,'fist','anger',2.6,'giận|tức|bực|chẳng|đáng ghét'),
'love':('Ái · Yêu','heart','smile',0,9,'hug','heart',.85,'yêu|thương|đáng yêu|hai đứa|ấm áp'),
'disgust':('Ố · Ghét','half','grimace',-.7,-11,'stop','cross',1.0,'ghét|kinh|ghê|hôi|ớn'),
'sad':('Ai · Buồn','tear','frown',1,9,'down','rain',.62,'buồn|khóc|thất vọng|mất rồi|không có'),
'fear':('Cụ · Sợ','tiny','gasp',1,5,'guard','drop',2.8,'sợ|cứu|run|đáng sợ|nguy'),
'wish':('Dục · Mong','star','o',.5,-6,'hug','star',1.2,'ước|muốn|mong'),
'surprise':('Ngạc nhiên','wide','gasp',.5,-8,'open','bang',1.7,'ơ|ồ|trời|đâu rồi|wow'),
'curious':('Tò mò','look','o',.45,12,'think','question',.92,'gì|sao|ai|nhỉ|kìa'),
'focus':('Quyết tâm','sharp','smirk',-.85,-4,'point','star',1.35,'quyết|thử|nhất định|tìm'),
'proud':('Tự hào','happy','smirk',-.3,-8,'hip','sun',.85,'tự hào|thành công|làm được'),
'shy':('Ngượng','side','smile',.65,11,'hug','heart',.7,'ngại|xấu hổ|ngượng'),
'confused':('Bối rối','look','grimace',.75,-14,'open','question',.9,'bối rối|khó hiểu|ủa'),
'sleepy':('Buồn ngủ','closed','o',0,14,'down','sleep',.42,'buồn ngủ|ngủ|mệt'),
'relief':('Nhẹ nhõm','closed','smile',.6,5,'open','spark',.62,'may quá|hóa ra|hoá ra|nhẹ cả'),
'play':('Tinh nghịch','wink','laugh',-.2,-10,'wave','spark',1.6,'đùa|hihi|xin chào|chào'),
'calm':('Bình thản','normal','smile',0,0,'down','none',.75,'bình yên|bình tĩnh'),
'neutral':('Trung tính','normal','flat',0,0,'down','none',.8,'')}
POSES={'down':(12,12,-9,-9),'cheer':(122,126,5,4),'fist':(64,71,81,74),
'hug':(17,17,-137,-137),'guard':(31,34,-147,-140),'stop':(32,83,-45,37),
'open':(70,79,-8,4),'think':(14,49,-8,-168),'point':(18,102,-55,-3),
'hip':(55,58,-113,-115),'wave':(19,98,-9,44)}
from .world import WORLD,PROPS
from .motion import ACTIONS
SETS=['roof','studio','reef',*WORLD]
CAMS=['push','pull','orbit','pan','tilt','roll','snap','still']
CUTS=['cut','dissolve','wipe','dip','iris']
SHAPES=['round','square','oval']
HAIR=['wave','bun','spike']
CUES=['auto','none','click','paper','knock','keys','bubble','tap']
PALETTES={'berry':['#ff6246','#302852','#ffc857','#ffcf9c','#261e41'],
          'mint':['#21bdb2','#113751','#ffce65','#e8a26f','#222343'],
          'sun':['#ffbd36','#293368','#e54e58','#a75f44','#301e3d'],
          'lilac':['#9475ee','#372c6b','#8bf2df','#ffdfbc','#382552']}
# shirt, trousers, accent, skin, hair
DEFAULT={'title':'Phim của tôi','fps':15,'bpm':120,'beat':True,'format':'9:16','palette':'berry',
         'shape':'round','hair':'wave','size':1,'intensity':.82,'music':'@moon','music_level':.6,
         'sfx_level':.75,'voice_level':1,'captions':True,'seed':12,'actors':{}}
SHOT={'text':'','set':'studio','emotion':'neutral','camera':'push','transition':'cut','cue':'auto',
      'duration':2,'zoom':1,'roll':0,'orbit':9,'move':1,'light':1,'warmth':0,'fade':.27,'lead':0,
      'actor':'main','moon':False,'fish':False,'easing':'smooth','x':0,'pitch':0,'shake':0}

from .design import FACES,STYLES,FIELDS,proportions
SHAPES+=FACES
HAIR+=STYLES
