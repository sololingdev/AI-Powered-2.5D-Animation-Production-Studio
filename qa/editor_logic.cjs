const fs=require('fs'),vm=require('vm'),assert=require('assert');
class Element{
 constructor(tag='div'){this.tagName=tag;this.files=[];this.children=[];this.style={};this.value='';this.textContent='';this.disabled=false;this.scrollTop=0}
 set id(v){elements.set(v,this)}
 append(...x){this.children.push(...x)} appendChild(x){this.append(x);return x} replaceChildren(...x){this.children=x}
 setAttribute(key,value){this[key]=value} querySelector(){return null} focus(){} click(){return this.onclick?.()} showModal(){}close(){}
}
const elements=new Map(),get=id=>{if(!elements.has(id))elements.set(id,new Element());return elements.get(id)};
const db=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),saved={};let count=0;
const context={console,document:{getElementById:get,createElement:t=>new Element(t),createTextNode:t=>t},window:{addEventListener(){}},Option:function(t,v){this.textContent=t;this.value=v},confirm:()=>true,setTimeout,clearTimeout,fetch:async(url,opt)=>{let data=opt?.body?JSON.parse(opt.body):{};
 let x=url==='/init'?db:url==='/state'?{busy:false}:url==='/projects'?{projects:Object.entries(saved).map(([id,f])=>({id,title:f.title}))}:url==='/save'?(()=>{let id=data.id||String(++count);saved[id]=data.film;return {id}})():url==='/open'?{film:saved[data.id]}:{};
 return {json:async()=>x};}};
vm.createContext(context);
const html=fs.readFileSync('studio/editor.html','utf8');vm.runInContext(html.split('<script>')[1].split('</script>')[0],context);
(async()=>{await new Promise(r=>setTimeout(r,10));assert.equal(get('timeline').children.length,8,get('status').textContent);
 await get('newProject').click();get('title').oninput({target:{value:'Kiểm thử editor'}});get('line').oninput({target:{value:'Một cảnh'}});get('add').click();
 assert.equal(get('timeline').children.length,2);get('undo').click();assert.equal(get('timeline').children.length,1);get('redo').click();assert.equal(get('timeline').children.length,2);
 await get('storeProject').click();assert.equal(get('saveState').textContent,'Đã lưu');const savedId=get('projectPicker').value;assert(savedId);
 get('newProject').click();await get('projectPicker').onchange({target:{value:savedId}});assert.equal(get('title').value,'Kiểm thử editor');assert.equal(get('timeline').children.length,2);
 get('newActor').click(); assert(get('actorList').children.length>0);
 get('addCompanion').click(); assert(get('companions').children.length>0);
 get('addProp').click();assert(get('props').children.length>0);
 let who=get('speakerChoice');who.value='@narrator';who.onchange();
 assert.equal(get('narratorSettings').hidden,false);
 get('narratorLabel').value='Người kể chuyện';get('narratorLabel').onchange()
 get('openDub').click();assert.equal(get('dubRows').children.length,1)
 assert.match(get('dubRows').children[0].children[0].textContent,/Người kể chuyện/);
 await get('makeDub').click();assert.match(get('dubWarning').textContent,/Chọn ít nhất/);
 get('closeDub').click();await get('storeProject').click()
 assert.equal(saved[savedId].shots[0].speaker,'@narrator')
 assert.equal(saved[savedId].narrator.name,'Người kể chuyện')
 await get('seriesOpen').click();assert(get('seriesProjects').children.length>0);
 console.log('JS actual editor script / mock DOM: PASS');
})().catch(e=>{console.error(e);process.exitCode=1});
