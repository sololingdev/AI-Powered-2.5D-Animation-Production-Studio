// Frame-local identity guard, including extras. A photograph has its own cast.
class Stage {
 constructor(cast){this.cast=cast;this.begin()}
 begin(){this.ids=new Set();this.looks=new Set()}
 enter(id){
  if(!Object.hasOwn(this.cast,id))throw Error('Unknown actor '+id)
  const key=id.normalize('NFC').toLowerCase(),look=JSON.stringify(this.cast[id])
  if(this.ids.has(key)||this.looks.has(look))throw Error('Duplicate actor or costume '+id)
  this.ids.add(key);this.looks.add(look);return this.cast[id]
 }
 photo(fn){const {ids,looks}=this;this.begin();try{fn()}finally{this.ids=ids;this.looks=looks}}
}
module.exports={Stage}
