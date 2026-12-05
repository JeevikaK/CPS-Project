// Run: node tests/viewer-controls.cjs
// Exercise the actual page script with a small DOM/canvas harness, not a browser.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('viewer/index.html','utf8');
const data=JSON.parse(html.match(/<script id="aeb-data" type="application\/json">([\s\S]*?)<\/script>/)[1]);
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
const draw=new Proxy({},{get:(target,key)=>target[key]??(()=>{}),set:(target,key,value)=>(target[key]=value,true)});
class Element{
 constructor(id=''){this.id=id;this.options=[];this.children=[];this._value='';this.textContent='';this.disabled=false;this.attrs={};this.width=800;this.height=245;}
 add(option){this.options.push(option);if(this.options.length===1)this._value=option.value;}
 replaceChildren(...children){this.children=children;if(this.id==='scenario'){this.options=[];this._value='';}}
 append(...children){this.children.push(...children);if(this.id==='scenario'){for(const child of children){for(const option of child.children??[]){this.add(option)}}}}
 setAttribute(key,value){this.attrs[key]=String(value)}
 get value(){return this._value}set value(v){this._value=String(v)}
 getBoundingClientRect(){return {left:0,top:0,width:800,height:this.id==='chart'?180:245}}
 getContext(){return draw}
}
const elements={};for(const match of html.matchAll(/\bid="([^"]+)"/g))elements[match[1]]=new Element(match[1]);
elements['aeb-data'].textContent=JSON.stringify(data);elements.method.add({value:'all'});elements.outcome.value='all';elements.rate.value='1';
let frame;
const document={getElementById:id=>{assert.ok(elements[id],id);return elements[id]},createElement:()=>new Element(),activeElement:{tagName:'BODY'},addEventListener(){}};
const context={document,window:{devicePixelRatio:1,addEventListener(){}},Option:function(text,value){this.text=text;this.value=value},requestAnimationFrame:fn=>frame=fn,console};
vm.runInNewContext(script,context);
const e=id=>elements[id];
assert.equal(e('scenario').options.length,1);e('outcome').value='all';e('outcome').onchange();assert.equal(e('scenario').options.length,37);assert.equal(e('scenario').children.length,4);assert.equal(e('time-label').textContent,'0.00 / 10.00 s');
e('play').onclick();assert.equal(e('play').textContent,'Pause');frame(1000);frame(1500);assert.equal(e('timeline').value,'10');
e('play').onclick();const paused=e('timeline').value;frame(2500);assert.equal(e('timeline').value,paused);
e('timeline').value=80;e('timeline').oninput();assert.equal(e('time-label').textContent,'4.00 / 10.00 s');
e('rate').value='2';e('rate').onchange();e('play').onclick();frame(3000);frame(3500);assert.equal(e('time-label').textContent,'5.00 / 10.00 s');
e('reset').onclick();assert.equal(e('timeline').value,'0');assert.equal(e('play').textContent,'Play');
for(const sample of data.examples){
 e('scenario').value=sample.id;e('scenario').onchange();assert.equal(e('timeline').value,'0');
 for(const i of [0,50,100,200]){
  e('timeline').value=i;e('timeline').oninput();
  assert.equal(e('speed-value').textContent,(sample.trace.ego_speed[i]*3.6).toFixed(1));
  assert.equal(e('gap-value').textContent,sample.trace.true_distance[i].toFixed(1));
  assert.equal(e('ttc-value').textContent,sample.trace.ttc[i]===null?'∞':sample.trace.ttc[i].toFixed(2));
 }
 const braking=sample.trace.brake_command.findIndex(v=>v<0);
 if(braking>=0){e('brake-event').onclick();assert.equal(Number(e('timeline').value),braking);}
 const c=sample.config,t=sample.trace;
 const violation=t.time.findIndex((_,i)=>t.true_distance[i]<=c.collision_distance||t.true_distance[i]<c.minimum_separation||(t.ttc[i]!==null&&t.ttc[i]<c.minimum_ttc));
 assert.equal(e('violation-event').disabled,violation<0);
 if(violation>=0){e('violation-event').onclick();assert.equal(Number(e('timeline').value),violation);}
 if(sample.outcome==='collision'){
  e('timeline').value=200;e('timeline').oninput();assert.equal(e('state').textContent,'Contact — terminal state');
  assert.ok(e('speed-note').textContent.includes(sample.impact_kmh.toFixed(1)));
 }
}
e('outcome').value='collision';e('outcome').onchange();assert.equal(e('scenario').options.length,12);assert.equal(e('scenario').children.length,4);e('outcome').value='all';e('outcome').onchange();e('method').value='archive_cma';e('method').onchange();assert.equal(e('scenario').options.length,9);
e('outcome').value='safe';e('outcome').onchange();assert.equal(e('play').disabled,true);assert.equal(e('scenario-title').textContent,'No matching scenarios');e('chart').onclick({clientX:100});
e('method').value='all';e('method').onchange();assert.equal(e('scenario').options.length,1);assert.equal(e('play').disabled,false);
e('outcome').value='all';e('outcome').onchange();assert.equal(e('scenario').options.length,37);
e('timeline').value=200;e('timeline').oninput();e('play').onclick();assert.equal(e('timeline').value,'0');frame(5000);frame(20000);assert.equal(e('play').textContent,'Play');assert.equal(e('timeline').value,'200');
console.log('PASS: 37 scenarios; playback/pause, speed, seeking, event jumps, filters, contact state, and end-of-run behavior');
