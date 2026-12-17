'use strict';
const el = id => document.getElementById(id);
const picture = key => '../assets/' + key + '.png';
const ms = v => (v < 0 ? '−' : v > 0 ? '+' : '') + Math.abs(v) + ' ms';
const describe = (file, n, seconds) => file + ' #' + n + ' · ' + Number(seconds).toFixed(3) + 's';

function compare() {
  const i = Number(el('pos').value);
  const r = pairs[el('method').value][i], a = Number(r.plaid);
  el('delta').textContent = ms(Math.round(Number(r.rel_ms)));
  for (const [k, n, t, file] of [['plaid', a, r.plaid_s, '2.MOV'], ['blue', i, r.seconds, '7.mp4'], ['side', r.side, r.side_s, '16.mp4']]) {
    el(k).src = picture(k+n);
    el(k+'T').textContent = describe(file,n,t);
  }
  el('pixel').src = picture('pixel'+i);
  const sleeve = a < 487 ? 'The hand has yet to reach the checked sleeve.' :
    a < 493 ? 'The fingers rise beside the extended arm.' :
    a < 497 ? 'The fingers reach the edge of the sleeve.' :
    'The checked-shirt fingers are against the upper sleeve.';
  const blue = i < 747 ? 'A foreground hand and microphone pass through the view.' :
    i === 756 ? 'The strip under the blue arm gets sharper on this keyframe.' :
    i === 759 ? 'The movement marker is here. The arms are still crossed.' :
    'Most of the other hand is hidden beneath the blue arm.';
  el('observation').textContent = sleeve + ' ' + blue;
}
const phases = [
  [191,'01 / Crossing','Start at the white sleeve','The bare forearm moves in from the right. Follow it across the blue sleeves as the wrist rises.'],
  [199,'02 / Foreground','Two arms overlap','The fist is continuous with the bare arm crossing the shirt. The side view still shows the fold.'],
  [202,'03 / Separation','A gap opens','Watch the light area between the blue sleeves in the side view. The foreground fist continues across the other picture.'],
  [206,'04 / Descent','Both hands lower','One hand is below the other. The bag stays behind the man as his hands move down.'],
  [212,'05 / Hip','A hand reaches the hip','The fingers overlap the front of the trousers. No distinct object or pocket opening is visible.'],
  [220,'06 / One camera','Near the waist','Only the side view continues here. The first panel magnifies this same frame. The hands come close together.'],
  [227,'07 / Apart','The hands separate','The hand on the left of the picture moves down and away. No visible item can be traced through the movement.'],
  [234,'08 / Last frames','The view slips away','The camera tilts toward the crowd. The last view does not resolve a pocket opening or an object.']
];
function follow() {
  const i=Number(el('hip').value);
  const [time, sec, j, frontSec] = after[i];
  const [,step,title,description] = phases.filter(row => i>=row[0]).pop();
  el('afterTime').textContent = ms(time);
  el('hipView').src = picture('hip'+i);
  el('hipLabel').textContent = describe('16.mp4', i, sec);
  const front = el('frontView');
  front.src = picture(j ? 'fore'+j : 'hip'+i);
  front.alt = j ? 'Front view across the folded arms' : 'Magnified waist in the same side frame';
  front.classList.toggle('detail', !j);
  front.closest('figure').querySelector('b').textContent = j ? 'Front' : 'Side · detail';
  el('frontLabel').textContent = j ? describe('7.mp4',j,frontSec) : 'Same frame #' + i;
  el('aStep').textContent=step;
  el('aHead').textContent=title;
  el('aText').textContent=description;
}
function slider(id, back, next, jump, draw) {
  const range=el(id);
  if (!range) return;
  const buttons = document.querySelectorAll('['+jump+']');
  function update(n) {
    range.value=n;
    const v=Number(range.value);
    el(back).disabled=v===Number(range.min);
    el(next).disabled=v===Number(range.max);
    buttons.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.getAttribute(jump))===v)));
    draw();
  }
  range.oninput=()=>update(range.value);
  el(back).onclick=()=>update(+range.value-1);
  el(next).onclick=()=>update(+range.value+1);
  buttons.forEach(b=>b.onclick=()=>update(b.getAttribute(jump)));
  update(range.value);
}
slider('pos','prev','next','data-go',compare);
slider('hip','prevHip','nextHip','data-at',follow);
if(el('method')) el('method').onchange=compare;

const videos = [...document.querySelectorAll('video')];
for(const video of videos){
  video.onplay = () => videos.filter(v=>v!==video).forEach(v=>v.pause());
}
document.querySelectorAll('[data-play]').forEach(button => button.onclick = () => {
  const video=el(button.dataset.play);
  video.muted = button.dataset.sound === '0';
  video.currentTime=0;
  video.play().catch(()=>video.controls=true);
});
document.querySelectorAll('[data-seek]').forEach(button=>button.onclick=()=>{
  const video=el(button.dataset.clip);
  videos.forEach(v=>v.pause());
  video.preload='auto';
  video.currentTime=Number(button.dataset.seek);
});

// Times belong to each original recording. The second value in each row is
// a listening note, not a reconstructed transcript or a speaker assignment.
const listening = {
  bag:[446,[
    [0,'Amplified question about the resurrection. Crowd underneath.'],
    [4.6,'The amplified response mentions creation. The bag comes forward.'],
    [6.4,'The question and answer continue over the crowd. No close voice can be tied to the pair.']
  ]],
  palms:[558,[
    [0,'An amplified question begins.'],
    [1.5,'Crowd calls interrupt as the hands meet.'],
    [6.8,'Several voices overlap while the hand is near the hip.'],
    [10.2,'The question starts again.']
  ]],
  voices:[1457,[
    [0,'Crowd voices and a short electronic sound.'],
    [2.6,'Possible “watch my back.” Speaker unclear.'],
    [4.6,'Wind and overlapping voices.'],
    [7.9,'A voice mentions an active shooter. Someone else is talking at the same time.']
  ]],
  reach:[1470,[
    [0,'A voice near the microphone mentions a safety team.'],
    [1.9,'“I just heard them say…” The near voice reports what others said.'],
    [5.6,'The voice reports that Kirk was hit and attributes the report to security.'],
    [10,'Wind and overlapping calls as the view pans away.'],
    [16.7,'Calls continue as the tent returns. No clear line from the man at the mount.']
  ]],
  table:[1499.5,[
    [0,'Crowd calls and wind compete.'],
    [3.2,'A louder shout cuts through. No clear exchange between the men in the shade.']
  ]],
  leave:[1523,[
    [0,'The near voice describes a message. A second voice cuts in.'],
    [2.6,'A more distant voice calls out, “You need to leave.”'],
    [3.8,'A short reply, “Yes, sir.” Speaker uncertain.']
  ]],
  'family-window':[8099.8,[
    [0,'Group singing is already audible.'],
    [2.5,'Singing continues as the procession blocks the view.'],
    [3.7,'The hymn continues. No isolated side remark can be heard.']
  ]],
  reveal:[5159,[
    [0,'The speaker describes making time to share a love of life.'],
    [3.7,'First predicted lull. The voice drops substantially.'],
    [5.5,'He speaks about a love of the outdoors.'],
    [7.0,'Second predicted lull. The last word carries over.'],
    [8.7,'The next sentence begins with a memory of watching dogs.']
  ]]
};
function clock(seconds) {
  const tenths=Math.round(seconds*10);
  const hh=Math.floor(tenths/36000);
  const mm=Math.floor(tenths/600)%60;
  const ss=Math.floor(tenths/10)%60;
  const two=n=>String(n).padStart(2,'0');
  return (hh?hh+':'+two(mm):mm)+':'+two(ss)+'.'+tenths%10;
}
for(const video of videos) {
  const [start,notes]=listening[video.id];
  const panel=document.createElement('div');
  panel.className='listening';
  const row=document.createElement('div');
  const display=document.createElement('span');
  const toggle=document.createElement('button');
  const note=document.createElement('p');
  note.hidden=true;
  note.id=video.id+'-note';
  toggle.setAttribute('aria-controls',note.id);
  function update() {
    display.textContent='Source '+clock(start+video.currentTime);
    const current=notes.filter(([t])=>t<=video.currentTime).pop();
    if (note.textContent!==current[1]) note.textContent=current[1];
    toggle.textContent=note.hidden?'Show listening notes':'Hide listening notes';
    toggle.setAttribute('aria-expanded',String(!note.hidden));
  }
  toggle.onclick=()=>{note.hidden=!note.hidden;update()};
  row.append(display,toggle);
  panel.append(row,note);
  video.after(panel);
  video.addEventListener('timeupdate',update);
  video.addEventListener('seeked',update);
  update();
}
