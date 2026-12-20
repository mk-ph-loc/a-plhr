// Σελίδα ενοτήτων eClass: κάθε ενότητα έχει ΜΟΝΟ τίτλο, ετικέτες και περιγραφή με 7 στοιχεία:
// Φυλλάδια PDF, Παρουσίαση (PDF), GIF εννοιών, Infographic, Βίντεο προσομοίωσης, Διαδραστικό H5P, Γραμμή μάθησης.
var course = null;   // {root, code}

function parseCourse(v){v=v.trim();var m=v.match(/^(https?:\/\/.+?)\/(?:courses\/|(?:modules\/.*|index\.php)?\?(?:.*&)?course=)([A-Za-z0-9_-]+)/);
  if(m)return {root:m[1].replace(/\/(modules\/.*)?$/,''),code:m[2]};
  return /^[A-Za-z0-9_-]{4,}$/.test(v)?{root:'https://eclass.sch.gr',code:v}:null}
function docUrl(u,name){var path=DATA.folder+'/'+u.tag+'/'+name;
  var base=course?course.root+'/modules/document/file.php/'+course.code:'{BASE}';
  return base+'/'+path.split('/').map(encodeURIComponent).join('/')}
function root(){return course?course.root:'{BASE}'}
function code(){return course?course.code:'X'}
function h5pUrl(id){return root()+'/modules/h5p/view.php?course='+code()+'&id='+id}
function lpUrl(l){return root()+'/modules/learnPath/viewer.php?course='+code()+'&path_id='+l.path_id+'&module_id='+l.module_id}

function box(title,body,fillc,line){return '<div style="background-color:'+fillc+';border:1px solid '+line+';border-left:8px solid '+line+';padding:10px 14px;margin:0 0 12px 0;">'+
  '<p style="margin:0 0 6px 0;font-size:115%;"><strong><span style="color:'+line+';">'+title+'</span></strong></p>'+body+'</div>'}
function link(url,label){return '<a href="'+esc(url)+'" target="_blank" rel="noopener">'+esc(label)+'</a>'}
function image(url,alt,w){return '<p style="text-align:center;margin:0;"><img src="'+esc(url)+'" alt="'+esc(alt)+'" style="max-width:'+w+'px;width:100%;height:auto;" /></p>'}
function video(url,embed){return (embed?'<video controls="controls" preload="metadata" width="100%"><source src="'+esc(url)+'" type="video/mp4" /></video>':'')+
  '<p style="margin:6px 0 0 0;">'+link(url,'▶ Άνοιγμα του βίντεο')+'</p>'}

// embed=true: με ενσωματωμένο βίντεο (επικόλληση στο κουμπί <>)· false: μόνο σύνδεσμος (απλή επικόλληση στον επεξεργαστή)
function description(i,embed){var u=DATA.units[i],h='';
  var pdfs=u.docs.filter(function(d){return /\.pdf$/.test(d[0])&&!(u.pres&&d[0]===u.pres[0])});
  if(pdfs.length)h+=box('📥 Φυλλάδια PDF','<ul style="margin:0;list-style-type:none;padding-left:0;">'+pdfs.map(function(d){
    return '<li style="margin:4px 0;">📄 '+link(docUrl(u,d[0]),d[1])+'</li>'}).join('')+'</ul>','#EDE2F6','#7030A0');
  if(u.pres)h+=box('🖥️ Παρουσίαση (PDF)','<p style="margin:0;">📊 '+link(docUrl(u,u.pres[0]),'Άνοιγμα της παρουσίασης')+'</p>','#DEEBF7','#2E75B6');
  h+=box('🎞️ GIF εννοιών',image(docUrl(u,u.tag+'-ennoies.gif'),'Βασικές έννοιες',640),'#FFFFFF','#7F7F7F');
  var iu=docUrl(u,fileName(u.tag,'infographic'));
  h+=box('🖼️ Infographic',image(iu,'Infographic του μαθήματος',700)+'<p style="text-align:center;margin:6px 0 0 0;">'+link(iu,'Άνοιγμα σε μεγάλο μέγεθος')+'</p>','#FFFFFF','#BF9000');
  h+=box('🖱️ Βίντεο προσομοίωσης',video(docUrl(u,fileName(u.tag,'prosomoiosi')),embed),'#FFFFFF','#2E75B6');
  if(u.h5p)h+=box('🕹️ Διαδραστικό H5P','<p style="margin:0;">Εξασκήσου με το διαδραστικό. '+link(h5pUrl(u.h5p),'Άνοιγμα του H5P')+'</p>','#E2F0D9','#548235');
  if(u.lp&&u.lp.length)h+=box('🧭 Γραμμή Μάθησης','<ul style="margin:0;list-style-type:none;padding-left:0;">'+u.lp.map(function(l){
    return '<li style="margin:4px 0;">🧭 '+link(lpUrl(l),l.title)+'</li>'}).join('')+'</ul>','#FFF2CC','#BF9000');
  return h}

function build(){var root=document.getElementById('units');root.innerHTML=DATA.units.map(function(u,i){
  return '<details class="unit" id="'+u.tag+'"'+(i?'':' open')+'><summary>'+esc(u.title)+'</summary>'+
  '<h3>1. Τίτλος</h3><div class="v">'+esc(u.title)+'</div><button data-i="'+i+'" data-k="title">Αντιγραφή τίτλου</button>'+
  '<h3>2. Περιγραφή (7 στοιχεία)</h3><button data-i="'+i+'" data-k="rich">Αντιγραφή περιγραφής</button>'+
  '<button class="alt" data-i="'+i+'" data-k="html">Αντιγραφή HTML (για το κουμπί &lt;&gt; με βίντεο)</button><div class="prev"></div>'+
  '<h3>3. Ετικέτες</h3><div class="v">'+esc(u.tags)+'</div><button data-i="'+i+'" data-k="tags">Αντιγραφή ετικετών</button>'+
  '<h3>Αρχεία για τα Έγγραφα: <code>'+u.zip+'</code></h3><div class="note">'+u.files.join(', ')+', '+u.tag+'-infographic.png, '+u.tag+'-prosomoiosi.mp4</div>'+
  '</details>'}).join('');DATA.units.forEach(function(u,i){preview(i)})}

function preview(i){var h=description(i,false);
  if(h.indexOf('{BASE}')>-1)h=h.replace(/<img [^>]*>/g,'<em>[εικόνα]</em>').replace(/\{BASE\}[^"<]*/g,'…');
  document.querySelector('#'+DATA.units[i].tag+' .prev').innerHTML=h}

function copyRich(html,b){var ok=function(){var o=b.textContent;b.classList.add('ok');b.textContent='Αντιγράφηκε ✓';setTimeout(function(){b.classList.remove('ok');b.textContent=o},1200)};
  var old=function(){var d=document.createElement('div');d.contentEditable='true';d.style.cssText='position:fixed;left:-9999px';d.innerHTML=html;document.body.appendChild(d);
    var r=document.createRange();r.selectNodeContents(d);var s=getSelection();s.removeAllRanges();s.addRange(r);var res=document.execCommand('copy');s.removeAllRanges();d.remove();if(res)ok();else alert('Η αντιγραφή απέτυχε. Δοκίμασε το κουμπί «Αντιγραφή HTML».')};
  if(navigator.clipboard&&window.ClipboardItem&&window.isSecureContext)
    navigator.clipboard.write([new ClipboardItem({'text/html':new Blob([html],{type:'text/html'}),'text/plain':new Blob([html.replace(/<[^>]+>/g,' ')],{type:'text/plain'})})]).then(ok,old);
  else old()}

document.addEventListener('click',function(e){var b=e.target.closest('button[data-k]');if(!b)return;
  var i=+b.dataset.i,u=DATA.units[i],k=b.dataset.k;
  if(k==='title')return copy(u.title,b);
  if(k==='tags')return copy(u.tags,b);
  var h=description(i,k==='html');
  if(h.indexOf('{BASE}')>-1){alert('Βάλε πρώτα τη διεύθυνση του μαθήματος (πάνω στη σελίδα).');document.getElementById('course').focus();return}
  if(k==='rich')copyRich(h,b);else copy(h,b)});

var input=document.getElementById('course');
function setCourse(){course=parseCourse(input.value);document.getElementById('msg').textContent=course?'Οι σύνδεσμοι θα δείχνουν στο μάθημα '+course.code+' ('+course.root+').':
  (input.value?'Δεν αναγνωρίζω τη διεύθυνση.':'Χωρίς διεύθυνση δεν βγαίνουν σύνδεσμοι.');save('course',input.value);DATA.units.forEach(function(u,i){preview(i)})}
input.addEventListener('input',setCourse);
input.value=load('course',DATA.root+'/courses/'+DATA.course+'/');build();setCourse();
