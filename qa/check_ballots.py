"""Structural and UI smoke checks only. No human score produced or persisted."""
import json,sys,subprocess
from pathlib import Path
folder=Path(sys.argv[1])
key=json.loads((folder/'Quan-tri/key.json').read_text())
for idx in ['01','02','03']:
    text=(folder/f'Cham-{idx}.html').read_text(encoding='utf8')
    script=text.split('<script>')[1].split('</script>')[0]
    data=json.loads(script.split('const pack=')[1].split(', $=s=>')[0])
    assert not any(term in text for term in ['role01','key.json','"answer":','http://','https://','fetch('])
    assert data['batch']==key['batch'] and data['id']==idx and len(data['questions'])==20
    assert set(q['key'] for q in data['questions'])==set(key['slots'][idx])
    assert len({q['draft'] for q in data['questions']})==20
    assert all(len(set(q['options']))==5 for q in data['questions'])
    shim="""const assert=require('node:assert'),els={};
    function element(){return {children:[],style:{},value:'',replaceChildren(){this.children=[]},append(t){this.children.push(t)},click(){}}}
    const document={getElementById:s=>els[s]??=element(),createElement:element};
    """
    check="""assert.equal(els.cards.children.length,5);els.go.onclick();assert.equal(results.length,0);
    for(let i=0;i<20;i++){els.cards.children[i%5].onclick();els.go.onclick()}
    assert.equal(results.length,20);assert.equal(els.bar.value,20);
    """
    subprocess.run(['node'],input=shim+script.replace('setTimeout(()=>URL.revokeObjectURL(a.href),3000)','URL.revokeObjectURL(a.href)')+check,text=True,check=True)
print('PASS: 3 offline ballots, 20 unique cards each, 5 choices per item, JS mock, no scores saved')
for name in ['tong-hop','ve-mat-na']:
    script=(folder/'Quan-tri'/(name+'.html')).read_text(encoding='utf8').split('<script>')[1].split('</script>')[0]
    subprocess.run(['node','--check'],input=script,text=True,check=True)
    if name=='tong-hop':
        checks="""const key={batch:'mock',stage:'before',practice:true,slots:{}},forms=[];
        for(let i=0;i<3;i++){let f={batch:'mock',stage:'before',id:i,results:[]};key.slots[i]={};
         for(let j=0;j<20;j++){key.slots[i][j]={group:'test',answer:2,choices:[0,1,2,3,4]};f.results.push({question:j,answer:j>=18?1:2,ms:5})}forms.push(f)}
        assert.equal(score(key,forms).correct,54);assert.equal(score(key,forms).status,'BLOCKED');
        assert.throws(()=>score(key,[forms[0],forms[0],forms[1]]));forms[0].batch='wrong';assert.throws(()=>score(key,forms))"""
        subprocess.run(['node'],input=shim+script+checks,text=True,check=True)
print('PASS: offline aggregation arithmetic + malformed batch rejection. Mask editor syntax checked.')
