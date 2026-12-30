const fs=require('node:fs'),{spawnSync}=require('node:child_process'),ort=require('onnxruntime-node')
const voices={may:['Aoede',1.09,1.096],ba:['Gacrux',1.26,.91],me:['Kore',1.13,1.015],dan:['Sulafat',1.23,.98],mc:['Zephyr',1.11,1.05],tu:['Charon',1.19,.86],bo:['Fenrir',1.13,.91]}
const clean=s=>s.normalize('NFC').replaceAll('…',', ').replace(/\s+/g,' ').trim().toLocaleLowerCase('vi-VN')
function write(path,x,hz){
 const r=spawnSync('ffmpeg',['-y','-loglevel','error','-f','f32le','-ar',String(hz),'-ac','1','-i','-','-ar','24000',path],{input:Buffer.from(x.buffer,x.byteOffset,x.byteLength)})
 if(r.status)throw Error(String(r.stderr))
}
async function run(lines,folder,model){
 fs.mkdirSync(folder,{recursive:true})
 lines=lines.filter(l=>l.speaker!=='fish')
 for(let l of lines)if(!voices[l.speaker]||!Number.isInteger(l.id)||!clean(l.text))throw Error(JSON.stringify(l))
 if(model==='google'){
  const client=new(require('@google-cloud/text-to-speech').TextToSpeechClient)()
  try{
   let [bank]=await client.listVoices({languageCode:'vi-VN'})
   for(let l of lines){
    const name='vi-VN-Chirp3-HD-'+voices[l.speaker][0]
    if(!bank.voices.some(v=>v.name===name))throw Error('Unavailable '+name)
    let [r]=await client.synthesizeSpeech({input:{text:l.text.normalize('NFC')},voice:{name,languageCode:'vi-VN'},audioConfig:{audioEncoding:'LINEAR16',sampleRateHertz:24000}})
    fs.writeFileSync(folder+'/'+l.id+'.wav',r.audioContent)
   }
  }finally{await client.close()}
  return
 }
 const p=spawnSync(process.env.PYTHON||'python',[__dirname+'/phones.py',model],{input:JSON.stringify(lines.map(l=>clean(l.text)))})
 if(p.status)throw Error(String(p.stderr))
 const phones=JSON.parse(p.stdout),session=await ort.InferenceSession.create(model,{intraOpNumThreads:3})
 const I=x=>new ort.Tensor('int64',BigInt64Array.from(x,BigInt),[x.length])
 const hz=JSON.parse(fs.readFileSync(model+'.json')).audio.sample_rate
 for(let [i,l] of lines.entries()){
  const [,speed,pitch]=voices[l.speaker],parts=[]
  for(let ph of phones[i]){
   let r=await session.run({input:new ort.Tensor('int64',BigInt64Array.from(ph,BigInt),[1,ph.length]),input_lengths:I([ph.length]),scales:new ort.Tensor('float32',Float32Array.of(.46,speed*pitch,.31),[3])})
   parts.push(r.output.data,new Float32Array(Math.round(hz*.11)))
  }
  const wav=new Float32Array(parts.reduce((a,b)=>a+b.length,0))
  let idx=0;for(let part of parts){wav.set(part,idx);idx+=part.length}
  write(folder+'/'+l.id+'.wav',wav,Math.round(hz*pitch))
 }
}
if(require.main===module)run(JSON.parse(fs.readFileSync(process.argv[2])).lines,process.argv[3],process.argv[4]).catch(e=>{console.error(e);process.exitCode=1})
module.exports={clean,run}
