const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const data=JSON.parse(fs.readFileSync('data.json','utf8'))
const nodes={},buttons=[]
const document={
  querySelector:s=>nodes[s]??={append:b=>buttons.push(b)},
  querySelectorAll:()=>buttons,
  createElement:()=>({setAttribute(){}})
}
let failed=false
const context=vm.createContext({document,location:{hostname:'localhost'},AbortSignal,
 setInterval(){},fetch:async()=>({ok:!failed,json:async()=>data})})
const run=code=>vm.runInContext(code,context)
run(fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0])
setImmediate(async()=>{
 const totals=new Map()
 for(const p of data.players){
   totals.set(p.participant,(totals.get(p.participant)||0)+p.pts+p.assists)
 }
 const actual=Array.from(nodes['#cards'].innerHTML.matchAll(/<strong>(\d+)점/g),m=>+m[1])
 assert.deepEqual(actual,[...totals.values()].sort((a,b)=>b-a))
 const pick=data.players.find(p=>p.name==='메이슨 그린우드')
 assert.equal(pick.team,'마르세유')
 assert.equal(pick.assists,0)
 pick.assists=8
 await run('refresh()')
 assert.equal(run("players.find(p=>p.assistsAtTransfer!=null).score"),pick.pts)
 pick.assistsAtTransfer=3
 await run('refresh()')
 assert.equal(run("players.find(p=>p.assistsAtTransfer===3).score"),pick.pts+3)
 pick.assistsAtTransfer=0
 await run('refresh()')
 assert.match(nodes['#list'].innerHTML,/타 리그 이적/)
 assert.equal(run('rank([{score:2},{score:2},{score:1}]).map(x=>x.rank).join()'),'1,1,3')
 for(const b of buttons){
   b.onclick()
   assert.equal(nodes['#list'].innerHTML.match(/<strong>/g).length,b===buttons[0]?9:3)
 }
 const before=nodes['#list'].innerHTML
 failed=true
 await run('refresh()')
 assert.match(nodes['#state'].textContent,/갱신 실패/)
 assert.equal(before,nodes['#list'].innerHTML)
 console.log('Dashboard OK',actual)
})
