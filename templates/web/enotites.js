// Σελίδα ενοτήτων: περιγραφή, προαιρετικά στοιχεία, πρότυπα εργαλείων eClass
var course = null;   // {root, code}

var INDESC = [['docs','Φυλλάδια PDF',1],['pres','Παρουσίαση (PDF)',1],['gif','GIF εννοιών',1],['info','Infographic',0],['video','Βίντεο εξήγησης',0],
  ['sim','Βίντεο προσομοίωσης',0],['yt','Βίντεο YouTube',0],['img','Βοηθητική εικόνα',0],['more','Άλλα έγγραφά μου',0]];

// [κλειδί, όνομα, φάκελος module, εικονίδιο, μορφή, προσκληση στην περιγραφή, τίτλος, περιεχόμενο]
var TOOLS = [
 ['blog','Ιστολόγιο (blog)','blog','📝','html','Διάβασε την ανάρτηση και γράψε ένα σχόλιο.','Τι μάθαμε: {t}',
  '## Τι κάναμε στο μάθημα\n{goals}\n## Να θυμάσαι\n{theory}\n## Η γνώμη σου\nΠού συναντάς αυτό το θέμα στην καθημερινότητά σου; Γράψε ένα σχόλιο με 2-3 προτάσεις.'],
 ['wiki','Wiki','wiki','📚','wiki','Συμπληρώνουμε μαζί το λεξικό της τάξης.','Λεξικό τάξης: {t}',
  '## {t}\nΓράψτε με δικά σας λόγια. Κάθε ομάδα συμπληρώνει μία ενότητα.\n### Λέξεις-κλειδιά\n- ...\n### Ένα παράδειγμα\n- ...\n### Κάτι που μας δυσκόλεψε\n- ...'],
 ['forum','Συζητήσεις','forum','💬','html','Γράψε την άποψή σου στη συζήτηση.','Συζήτηση: {t}',
  'Μια ερώτηση για όλους:\n**Τι σου φάνηκε πιο ενδιαφέρον στο μάθημα και γιατί;**\nΑπάντησε με 2 προτάσεις. Σχολίασε ευγενικά μία απάντηση συμμαθητή σου.'],
 ['work','Εργασίες','work','📤','html','Ανέβασε την εργασία σου μέχρι την προθεσμία.','Εργασία {n}: {t}',
  '## Τι θα κάνεις\n- Συμπλήρωσε το φύλλο εργασίας σπιτιού.\n- Ανέβασε το αρχείο ή μια καθαρή φωτογραφία του, χωρίς το πρόσωπό σου.\n## Προθεσμία\n[ημερομηνία]'],
 ['exercise','Ασκήσεις (κουίζ)','exercise','🧠','html','Έλεγξε τι έμαθες με το κουίζ.','Αυτοαξιολόγηση {n}: {t}','Σύντομο κουίζ εξάσκησης. Μπορείς να το δοκιμάσεις όσες φορές θέλεις.'],
 ['poll','Ερωτηματολόγια','questionnaire','📊','html','Πες μας πώς σου φάνηκε το μάθημα.','Πώς πήγε το μάθημα {n};',
  '## Ερωτήσεις (πρόσθεσέ τις μία-μία)\n1. Πόσο εύκολο ήταν; (εύκολο / μέτριο / δύσκολο)\n2. Τι σου άρεσε περισσότερο;\n3. Τι θέλεις να ξαναδούμε;'],
 ['link','Σύνδεσμοι','link','🔗','html','Χρήσιμοι σύνδεσμοι για το μάθημα.','Για το μάθημα {n}: {t}','Περιγραφή του συνδέσμου: τι θα βρεις εκεί και τι να κοιτάξεις.'],
 ['video_m','Πολυμέσα','video','🎥','html','Δες τα βίντεο του μαθήματος.','Βίντεο: {t}','Δες το βίντεο και σημείωσε δύο πράγματα που έμαθες.'],
 ['ebook','Ηλεκτρονικό Βιβλίο','ebook','📖','html','Μελέτησε από το ηλεκτρονικό βιβλίο.','{t}','Θεωρία και διαδραστικό του μαθήματος.'],
 ['lp','Γραμμή Μάθησης','learnPath','🧭','html','Ακολούθησε τα βήματα με τη σειρά.','Βήματα: {t}','1. Διάβασε τη θεωρία.\n2. Δες το βίντεο.\n3. Κάνε το κουίζ.'],
 ['h5p','Διαδραστικό H5P','h5p','🕹️','html','Παίξε το διαδραστικό.','{t}','Διαδραστική παρουσίαση με μικρές ασκήσεις.'],
 ['chat','Κουβέντα (chat)','chat','🗨️','html','Συζητάμε ζωντανά την ώρα που θα ορίσουμε.','Απορίες: {t}','Ώρα συνάντησης: [ημέρα, ώρα]. Ετοίμασε μία ερώτηση.'],
 ['tc','Τηλεσυνεργασία','tc','🖥️','html','Μπες στο διαδικτυακό μάθημα.','Διαδικτυακό μάθημα {n}: {t}','Ημέρα και ώρα: [συμπλήρωσε]. Θέμα: {t}.'],
 ['announce','Ανακοίνωση','announcements','📢','html','Δες τις ανακοινώσεις του μαθήματος.','Νέο υλικό: {t}','Ανέβηκε η ενότητα **{t}** με φυλλάδια και υλικό. Ρίξτε μια ματιά πριν το επόμενο μάθημα.']
];

var PRESETS = [['parousiasi.pdf','Παρουσίαση'],['epipleon-askiseis.pdf','Επιπλέον ασκήσεις'],['odigies.pdf','Οδηγίες δραστηριότητας'],
  ['ylopoiisi.zip','Αρχεία της δραστηριότητας'],['paradeigma.py','Παράδειγμα Python'],['paradeigma.sb3','Παράδειγμα Scratch'],
  ['dedomena.xlsx','Φύλλο υπολογισμού'],['anakefalaiosi.pdf','Ανακεφαλαίωση']];

function parseCourse(v){v=v.trim();var m=v.match(/^(https?:\/\/.+?)\/(?:courses\/|(?:modules\/.*|index\.php)?\?(?:.*&)?course=)([A-Za-z0-9_-]+)/);
  if(m)return {root:m[1].replace(/\/(modules\/.*)?$/,''),code:m[2]};
  return /^[A-Za-z0-9_-]{4,}$/.test(v)?{root:'https://eclass.sch.gr',code:v}:null}
function docUrl(u,name){if(/^https?:\/\//.test(name))return name;
  var path=name.indexOf('/')>-1?name.replace(/^\/+/,''):DATA.folder+'/'+u.tag+'/'+name;
  var base=course?course.root+'/modules/document/file.php/'+course.code:'{BASE}';
  return base+'/'+path.split('/').map(encodeURIComponent).join('/')}
function toolUrl(mod){return course?course.root+'/modules/'+mod+'/index.php?course='+course.code:'{BASE}/'+mod}
function ytId(v){var m=String(v).match(/(?:youtu\.be\/|[?&]v=|\/embed\/|\/shorts\/)([A-Za-z0-9_-]{11})/);return m?m[1]:''}

// απλή γραφή → HTML ή wiki
function toHtml(t){var out='',list='';function close(){if(list){out+='</'+list+'>';list=''}}
  t.split('\n').forEach(function(l){var m;
    var s=function(x){return esc(x).replace(/\*\*(.+?)\*\*/g,'<strong>$1</strong>').replace(/(https?:\/\/[^\s<]+)/g,'<a href="$1" target="_blank" rel="noopener">$1</a>')};
    if(m=l.match(/^(##+) (.*)/)){close();out+='<h4 style="color:#2E75B6;margin:8px 0 4px 0;">'+s(m[2])+'</h4>'}
    else if(m=l.match(/^(-|\d+\.) (.*)/)){var k=m[1]=='-'?'ul':'ol';if(list!==k){close();out+='<'+k+'>';list=k}out+='<li>'+s(m[2])+'</li>'}
    else{close();if(l.trim())out+='<p>'+s(l)+'</p>'}});
  close();return out}
function toWiki(t){return t.split('\n').map(function(l){
  return l.replace(/^### /,'!!').replace(/^## /,'!!!').replace(/^- /,'* ').replace(/^\d+\. /,'# ').replace(/\*\*(.+?)\*\*/g,'__$1__')}).join('\n')}
function toPlain(t){return t.replace(/^##+ /gm,'').replace(/\*\*/g,'')}
function fill(s,u){return s.replace(/\{t\}/g,u.short).replace(/\{n\}/g,u.n).replace('{goals}',u.goals.map(function(g){return '- '+g}).join('\n'))
  .replace('{theory}',u.theory.map(function(g){return '- '+g}).join('\n'))}

// κατάσταση ανά ενότητα
function defaults(u){var s={on:{},f:{ytUrl:u.youtube||'',ytTitle:'Βίντεο: '+u.short,imgName:fileName(u.tag,'voithitiki'),imgText:'Βοηθητική εικόνα',
    simTool:DATA.simTools[0],simScen:u.lab},docs:[[u.tag+'-'+PRESETS[0][0],PRESETS[0][1]]],tools:{}};
  INDESC.forEach(function(o){s.on[o[0]]=!!o[2]});
  TOOLS.forEach(function(t){s.tools[t[0]]={title:fill(t[6],u),body:fill(t[7],u),invite:t[5],url:''}});return s}
function state(u){var d=defaults(u),s=load(u.tag,null);if(!s)return d;
  ['on','f','tools'].forEach(function(k){for(var x in s[k])d[k][x]=s[k][x]});if(s.docs)d.docs=s.docs;return d}
var S = DATA.units.map(state);

function box(title,body,fillc,line){return '<div style="background-color:'+fillc+';border:1px solid '+line+';border-left:8px solid '+line+';padding:10px 14px;margin:0 0 12px 0;">'+
  '<p style="margin:0 0 6px 0;font-size:115%;"><strong><span style="color:'+line+';">'+title+'</span></strong></p>'+body+'</div>'}
function link(url,label){return '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(label)+'</a>'}
function image(url,alt,w){return '<p style="text-align:center;margin:0;"><img src="'+esc(url)+'" alt="'+esc(alt)+'" style="max-width:'+w+'px;width:100%;height:auto;" /></p>'}
function video(url){return '<video controls="controls" preload="metadata" width="100%"><source src="'+esc(url)+'" type="video/mp4" /></video><p style="margin:6px 0 0 0;">'+link(url,'▶ Άνοιγμα του βίντεο')+'</p>'}

function description(i){var u=DATA.units[i],s=S[i],on=s.on,h=u.goalsBox+u.theoryBox+u.schemaBox;
  if(on.gif)h+=box('🎞️ Με μια ματιά',image(docUrl(u,u.tag+'-ennoies.gif'),'Βασικές έννοιες',640),'#FFFFFF','#7F7F7F');
  h+=u.exampleBox;
  if(on.img)h+=box('🔎 '+esc(s.f.imgText),image(docUrl(u,s.f.imgName),s.f.imgText,700),'#FFFFFF','#7F7F7F');
  if(on.info){var iu=docUrl(u,fileName(u.tag,'infographic'));h+=box('🖼️ Infographic',image(iu,'Infographic του μαθήματος',700)+'<p style="text-align:center;margin:6px 0 0 0;">'+link(iu,'Άνοιγμα σε μεγάλο μέγεθος')+'</p>','#FFFFFF','#BF9000')}
  if(on.video)h+=box('🎬 Βίντεο',video(docUrl(u,fileName(u.tag,'video'))),'#FFFFFF','#2E75B6');
  if(on.sim)h+=box('🖱️ Δες πώς γίνεται',video(docUrl(u,fileName(u.tag,'prosomoiosi'))),'#FFFFFF','#2E75B6');
  if(on.yt&&ytId(s.f.ytUrl)){var id=ytId(s.f.ytUrl);h+=box('▶️ '+esc(s.f.ytTitle),'<p style="text-align:center;margin:0;"><iframe src="https://www.youtube.com/embed/'+id+'" width="560" height="315"></iframe></p>'+
    '<p style="text-align:center;margin:6px 0 0 0;">'+link('https://youtu.be/'+id,'Άνοιγμα στο YouTube')+'</p>','#FFFFFF','#C00000')}
  h+=u.labBox;
  TOOLS.forEach(function(t){if(!on[t[0]])return;var c=s.tools[t[0]];
    h+=box(t[3]+' '+esc(c.title),'<p style="margin:0;">'+esc(c.invite)+' '+link(c.url||toolUrl(t[2]),'Άνοιγμα: '+t[1])+'</p>','#F2F2F2','#7030A0')});
  if(on.pres&&u.pres)h+=box('🖥️ Παρουσίαση του μαθήματος','<p style="margin:0;">📊 '+link(docUrl(u,u.pres[0]),'Άνοιγμα της παρουσίασης (PDF)')+'</p>','#DEEBF7','#2E75B6');
  var files=(on.docs?u.docs.filter(function(d){return !(u.pres&&d[0]===u.pres[0])}).map(function(d){return [d[0],d[1]]}):[]).concat(on.more?s.docs.filter(function(d){return d[0]}):[]);
  if(files.length)h+=box('📥 Φυλλάδια και αρχεία','<ul style="margin:0;list-style-type:none;padding-left:0;">'+files.map(function(d){
    return '<li style="margin:4px 0;">📄 '+link(docUrl(u,d[0]),d[1]||d[0])+'</li>'}).join('')+'</ul>','#EDE2F6','#7030A0');
  if(u.pages&&DATA.pagesLabel)h+='<p style="color:#595959;"><em>📖 '+esc(DATA.pagesLabel)+' '+esc(u.pages)+'</em></p>';
  return h}

// ---------- εμφάνιση ----------
function field(i,path,label,value,area){return '<label>'+label+(area?'<textarea data-i="'+i+'" data-f="'+path+'">'+esc(value)+'</textarea>':
  '<input type="text" data-i="'+i+'" data-f="'+path+'" value="'+esc(value)+'">')+'</label>'}
function btn(i,k,label,alt){return '<button'+(alt?' class="alt"':'')+' data-i="'+i+'" data-k="'+k+'">'+label+'</button>'}
function check(i,k,label){return '<label><input type="checkbox" data-i="'+i+'" data-on="'+k+'"'+(S[i].on[k]?' checked':'')+'> '+label+'</label>'}

function options(i){var u=DATA.units[i],s=S[i],h='';
  if(s.on.yt)h+='<div class="opt"><h4>▶️ YouTube</h4>'+field(i,'f.ytUrl','Σύνδεσμος βίντεο',s.f.ytUrl)+field(i,'f.ytTitle','Τίτλος πλαισίου',s.f.ytTitle)+
    (ytId(s.f.ytUrl)?'':'<div class="note">'+(String(s.f.ytUrl||'').trim()?'Δεν αναγνωρίζω σύνδεσμο YouTube.':'Επικόλλησε σύνδεσμο YouTube (youtu.be/… ή youtube.com/watch?v=…).')+'</div>')+'</div>';
  if(s.on.img)h+='<div class="opt"><h4>🔎 Βοηθητική εικόνα</h4>'+field(i,'f.imgName','Όνομα αρχείου (στον φάκελο '+DATA.folder+'/'+u.tag+')',s.f.imgName)+field(i,'f.imgText','Λεζάντα',s.f.imgText)+'</div>';
  if(s.on.sim)h+='<div class="opt"><h4>🖱️ Βίντεο προσομοίωσης → <code>'+fileName(u.tag,'prosomoiosi')+'</code></h4><label>Εργαλείο<select data-i="'+i+'" data-f="f.simTool">'+
    DATA.simTools.map(function(t){return '<option'+(t===s.f.simTool?' selected':'')+'>'+esc(t)+'</option>'}).join('')+'</select></label>'+
    field(i,'f.simScen','Σενάριο: τι να δείξει βήμα-βήμα',s.f.simScen,1)+btn(i,'psim','Αντιγραφή prompt προσομοίωσης')+
    '<div class="note">Το prompt μπαίνει στη <b>συνομιλία</b> του notebook, όχι στο Studio. Χρειάζεται λογαριασμό με εκτέλεση κώδικα.</div></div>';
  if(s.on.more)h+='<div class="opt"><h4>📄 Άλλα έγγραφά μου</h4><div class="note">Όνομα αρχείου → φάκελος '+DATA.folder+'/'+u.tag+'. Με «/» μπροστά: διαδρομή από την αρχή των Εγγράφων.</div>'+
    s.docs.map(function(d,j){return '<div class="row">'+field(i,'docs.'+j+'.0','Αρχείο',d[0])+field(i,'docs.'+j+'.1','Τι γράφει ο σύνδεσμος',d[1])+'</div>'+btn(i,'del.'+j,'Αφαίρεση',1)}).join('')+
    '<label>Προσθήκη με έτοιμο όνομα<select data-i="'+i+'" data-add="1"><option value="">— διάλεξε —</option>'+PRESETS.map(function(p,j){return '<option value="'+j+'">'+p[1]+' ('+u.tag+'-'+p[0]+')</option>'}).join('')+
    '<option value="x">Κενή γραμμή</option></select></label></div>';
  TOOLS.forEach(function(t){if(!s.on[t[0]])return;var c=s.tools[t[0]],k=t[0];
    h+='<div class="opt tool"><h4>'+t[3]+' '+t[1]+': πρότυπο</h4>'+field(i,'tools.'+k+'.title','Τίτλος',c.title)+
      field(i,'tools.'+k+'.body','Περιεχόμενο (## επικεφαλίδα, - λίστα, 1. αρίθμηση, **έντονα**)',c.body,1)+
      btn(i,'tt.'+k,'Αντιγραφή τίτλου')+btn(i,'tb.'+k,t[4]==='wiki'?'Αντιγραφή (σύνταξη wiki)':'Αντιγραφή HTML')+btn(i,'tp.'+k,'Αντιγραφή απλού κειμένου',1)+
      field(i,'tools.'+k+'.invite','Πρόσκληση μέσα στην ενότητα',c.invite)+field(i,'tools.'+k+'.url','Σύνδεσμος του συγκεκριμένου στοιχείου (προαιρετικό· αλλιώς ανοίγει το εργαλείο)',c.url)+'</div>'});
  return h}

function preview(i){var h=description(i);
  h=h.replace(/<iframe [^>]*><\/iframe>/g,'<em>[βίντεο YouTube: εμφανίζεται στο eClass]</em>');
  h=h.replace(/<img [^>]*>/g,'<em>[εικόνα: εμφανίζεται στο eClass]</em>').replace(/<video[\s\S]*?<\/video>/g,'<em>[βίντεο: εμφανίζεται στο eClass]</em>');
  document.querySelector('#'+DATA.units[i].tag+' .prev').innerHTML=h}
function redraw(i){var el=document.getElementById(DATA.units[i].tag);el.querySelector('.opts').innerHTML=options(i);preview(i)}

function build(){var root=document.getElementById('units');root.innerHTML=DATA.units.map(function(u,i){
  return '<details class="unit" id="'+u.tag+'"'+(i?'':' open')+'><summary>'+esc(u.title)+'</summary>'+
  '<h3>Τίτλος</h3>'+btn(i,'title','Αντιγραφή τίτλου')+
  '<h3>Ετικέτες</h3><input type="text" readonly value="'+esc(u.tags)+'">'+btn(i,'tags','Αντιγραφή ετικετών')+
  '<h3>Αρχεία για τα Έγγραφα: <code>'+u.zip+'</code></h3><div class="note">'+u.files.join(', ')+'</div>'+
  '<h3>Μέσα στην περιγραφή</h3><div class="checks">'+INDESC.map(function(o){return check(i,o[0],o[1])}).join('')+'</div>'+
  '<h3>Εργαλεία eClass (πλαίσιο με σύνδεσμο + πρότυπο)</h3><div class="checks">'+TOOLS.map(function(t){return check(i,t[0],t[3]+' '+t[1])}).join('')+'</div>'+
  '<div class="opts"></div><h3>Περιγραφή</h3>'+btn(i,'html','Αντιγραφή HTML περιγραφής')+'<div class="prev"></div>'+
  '<h3>Prompts για το NotebookLM (πηγή: το PDF της θεωρίας)</h3>'+btn(i,'pinfo','Infographic')+btn(i,'pvideo','Βίντεο εξήγησης')+btn(i,'psim','Προσομοίωση')+btn(i,'pgen','Γενικό (με [κενά] προς συμπλήρωση)')+
  '</details>'}).join('');DATA.units.forEach(function(u,i){redraw(i)})}

function setPath(obj,path,v){var p=path.split('.');while(p.length>1)obj=obj[p.shift()];obj[p[0]]=v}
document.addEventListener('input',function(e){var t=e.target;if(t.dataset.f===undefined)return;var i=+t.dataset.i;
  setPath(S[i],t.dataset.f,t.value);save(DATA.units[i].tag,S[i]);preview(i)});
document.addEventListener('change',function(e){var t=e.target,i=+t.dataset.i,u=DATA.units[i];
  if(t.dataset.on){S[i].on[t.dataset.on]=t.checked;save(u.tag,S[i]);redraw(i)}
  if(t.dataset.add&&t.value!==''){var p=PRESETS[+t.value];S[i].docs.push(p?[u.tag+'-'+p[0],p[1]]:['','']);save(u.tag,S[i]);redraw(i)}});
document.addEventListener('click',function(e){var b=e.target.closest('button[data-k]');if(!b)return;
  var i=+b.dataset.i,u=DATA.units[i],s=S[i],k=b.dataset.k.split('.');
  if(k[0]==='del'){s.docs.splice(+k[1],1);save(u.tag,s);return redraw(i)}
  var c=s.tools[k[1]],t=TOOLS.filter(function(x){return x[0]===k[1]})[0];
  var text={title:function(){return u.title},tags:function(){return u.tags},pinfo:function(){return pInfo(u)},pvideo:function(){return pVideo(u)},
    psim:function(){return pSim(u,s.f.simTool,s.f.simScen)},pgen:function(){return pGeneral(u)},tt:function(){return c.title},
    tb:function(){return t[4]==='wiki'?toWiki(c.body):toHtml(c.body)},tp:function(){return toPlain(c.body)},html:function(){return description(i)}}[k[0]]();
  if(k[0]==='html'&&text.indexOf('{BASE}')>-1){alert('Βάλε πρώτα τη διεύθυνση του μαθήματος (πάνω στη σελίδα).');document.getElementById('course').focus();return}
  copy(text,b)});

var input=document.getElementById('course');
function setCourse(){course=parseCourse(input.value);document.getElementById('msg').textContent=course?'Οι σύνδεσμοι θα δείχνουν στο μάθημα '+course.code+' ('+course.root+').':
  (input.value?'Δεν αναγνωρίζω τη διεύθυνση.':'Χωρίς διεύθυνση δεν βγαίνουν σύνδεσμοι.');save('course',input.value);DATA.units.forEach(function(u,i){preview(i)})}
input.addEventListener('input',setCourse);
document.getElementById('export').addEventListener('click',function(){var all={course:input.value,units:{}};DATA.units.forEach(function(u,i){all.units[u.tag]=S[i]});
  var a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(all,null,1)],{type:'application/json'}));a.download=DATA.code+'-rythmiseis-eclass.json';a.click()});
document.getElementById('import').addEventListener('change',function(e){var r=new FileReader();r.onload=function(){try{var all=JSON.parse(r.result);
  for(var tag in all.units)save(tag,all.units[tag]);input.value=all.course||'';S=DATA.units.map(function(u){return all.units[u.tag]||state(u)});build();setCourse()}catch(x){alert('Το αρχείο δεν διαβάζεται.')}};
  if(e.target.files[0])r.readAsText(e.target.files[0])});
input.value=load('course','');build();setCourse();
