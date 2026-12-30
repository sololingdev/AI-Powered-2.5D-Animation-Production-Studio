import sys,threading,tempfile,json,urllib.request,subprocess
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from http.server import ThreadingHTTPServer
from unittest.mock import patch
from studio import web
from studio.projects import Projects
with tempfile.TemporaryDirectory() as d,patch.object(web,'store',lambda:Projects(d)):
    server=ThreadingHTTPServer(('127.0.0.1',0),web.Handler);threading.Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    def api(path,data=None,token=web.TOKEN):
        req=urllib.request.Request(base+path,data=json.dumps(data).encode() if data is not None else None,headers={'X-May':token,'Content-Type':'application/json'})
        with urllib.request.urlopen(req) as r:return json.load(r)
    try:
        db=api('/init');assert len(db['demo']['shots'])==8
        f={'title':'HTTP test','shots':[{}]};pid=api('/save',{'film':f})['id']
        assert api('/open',{'id':pid})['film']==f
        assert api('/projects',{})['projects'][0]['id']==pid
        data=api('/split',{'text':'## Tập 1\nMây: A\nLinh: B\n## Tập 2\nLinh: C\nMây: D','title':'Test','limit':10})
        assert len(data['ids'])==2
        a,b=[api('/open',{'id':key})['film'] for key in data['ids']]
        assert a['identities']==b['identities'] and b['shots'][0]['actor']=='Role2'
        import base64
        from studio.audio import SR,save
        import numpy as np
        clip=Path(d)/'cue.wav'
        test=np.zeros((SR,2),np.float32);test[1000:5000]=.12;save(clip,test)
        voice=api('/direct',dict(text='Lời dẫn: [Mây] Đêm xuống.\nLinh: Kia kìa!',mode='screenplay'))
        assert voice['shots'][0]['speaker']=='@narrator' and len(voice['identities'])==2
        orig=api('/save',dict(film=voice))['id']
        payload=dict(film=voice,id=orig,allowSilent=True,files={'1':dict(name='test.wav',actor='@narrator',voice='narrator',text='Đêm xuống.',data=base64.b64encode(clip.read_bytes()).decode())})
        new=api('/dub',payload)
        assert new['id']!=orig and new['report'][0]['source']=='recorded'
        assert api('/open',{'id':orig})['film']==voice
        assert api('/open',{'id':new['id']})['film']['voice']=='media/voice.wav'
        assert new['film']['shots'][1]['silent']
        for change in [dict(allowSilent=False),dict(files={})]:
            try:api('/dub',{**payload,**change});raise AssertionError('missing file accepted')
            except urllib.error.HTTPError as error:assert error.code==400
        print('HTTP narrator import, source unchanged, failure handling: PASS')
        from studio.vault import operations
        with urllib.request.urlopen(base+'/cast') as html:
            body=html.read().decode();assert 'SESSION_KEY' not in body
            subprocess.run(['node','--check'],input=body.split('<script>')[1].split('</script>')[0],text=True,check=True)
        x=api('/vault',dict(op='migrate',records=api('/cast-sample'),by='QA',reason='init'))
        x=api('/vault',dict(op='attach',book=x['book'],by='QA',reason='crop',id='main',source='sample',scope='local',subjects=2,confirmed=True,crop=[0,0,120,120],data=base64.b64encode((web.ROOT/'assets/gallery/joy.png').read_bytes()).decode()))
        film=api('/direct',dict(text='Mây: A',mode='screenplay',records=x['records']))
        job=dict(op='verify',film=film,book=x['book'])
        assert api('/vault',job)==operations(job)
        film['hair']='bun'
        try:api('/vault',job);raise AssertionError('accepted drift')
        except urllib.error.HTTPError as error:assert error.code==400
        print('HTTP /vault and CLI verification parity: PASS')

        new=api('/vault',dict(op='new',id='Vung',name='Vừng',by='QA',reason='new'))
        raw=base64.b64encode((web.ROOT/'projects/portrait/Vung.png').read_bytes()).decode()
        spec=dict(id='Vung',book=new['book'],files=[dict(data=raw,source='test',scope='QA',subjects=1)])
        draft=api('/portrait',{**spec,'op':'draft'})
        assert draft['sheet'] and draft['archive'] and 'book' not in draft
        approved=api('/portrait',{**spec,'op':'approve','token':draft['token'],'confirmed':True,'by':'QA','reason':'demo'})
        assert approved['records']['Vung']['passport']['revision']==2
        assert api('/direct',dict(text='Vừng: A',mode='screenplay',records=approved['records']))['identities']['Vung']['passport']['portrait']['hashes']==draft['hashes']
        print('HTTP portrait creation, explicit approval and screenplay binding: PASS')
        media=api('/media',{'id':pid,'kind':'phonemes','name':'cue.json','data':base64.b64encode(b'[]').decode()})
        assert media['path']=='media/phonemes.json'
        assert api('/save',{'id':pid,'film':{**f,'phonemes':media['path']}})['id']==pid
        from unittest.mock import Mock
        received=[]
        def queue(ids,title,quality):
            received.append((ids,title,quality));web.state.update(busy=False,queue=False)
        with patch.object(web,'launch_series',queue):
            assert api('/series',{'ids':[pid],'title':'QA series','quality':'draft'})['ok']
            for _ in range(50):
                if received:break
                import time;time.sleep(.01)
            assert received==[([pid],'QA series','draft')]

        try:api('/save',{'film':f},'wrong');raise AssertionError('token accepted')
        except urllib.error.HTTPError as e:assert e.code==403
        path=Path(d)/'init.json';path.write_text(json.dumps(db),encoding='utf8')
        subprocess.run(['node','qa/editor_logic.cjs',str(path)],check=True)
    finally:server.shutdown();server.server_close()
print('Real HTTP server + JS logic simulation: PASS (not full browser)')
