const test=require('node:test'),a=require('node:assert/strict'),{Stage}=require('../studio/stage.cjs'),{clean}=require('../studio/voice.cjs')
test('Frame and nested photographs',()=>{let s=new Stage({ba:['brown'],extra:['brown'],me:['yellow']});s.enter('ba');a.throws(()=>s.enter('ba'));a.throws(()=>s.enter('extra'));s.photo(()=>s.enter('ba'));a.throws(()=>s.enter('ba'));s.enter('me');s.begin();s.enter('ba');a.throws(()=>s.enter('nobody'))})
test('Vietnamese tones and numbers',()=>a.equal(clean('  MÂY… TÁM TIẾNG?'.normalize('NFD')),'mây, tám tiếng?'))
