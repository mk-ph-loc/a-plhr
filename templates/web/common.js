// Κοινά για τις δύο σελίδες
function esc(s){return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;')}
function load(k,d){try{var v=localStorage.getItem('bg:'+DATA.code+':'+k);return v===null?d:JSON.parse(v)}catch(e){return d}}
function save(k,v){try{localStorage.setItem('bg:'+DATA.code+':'+k,JSON.stringify(v))}catch(e){}}
function copy(t,b){function ok(){var o=b.textContent;b.classList.add('ok');b.textContent='Αντιγράφηκε ✓';
setTimeout(function(){b.classList.remove('ok');b.textContent=o},1200)}
function old(){var a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();
var r=document.execCommand('copy');a.remove();if(r)ok();else prompt('Αντίγραψε με Ctrl+C:',t)}
if(navigator.clipboard&&window.isSecureContext)navigator.clipboard.writeText(t).then(ok,old);else old()}
function fileName(tag,kind){var ext={infographic:'png',video:'mp4',prosomoiosi:'mp4',voithitiki:'png'}[kind];return tag+'-'+kind+(ext?'.'+ext:'')}
function pagesRef(p){p=String(p||'').trim();return p?' ('+(DATA.pagesLabel||'σελ.')+' '+p+')':''}   // χωρίς σελίδες: τίποτα
function terms(){return DATA.terms||'ορολογία του σχολικού βιβλίου'}
function naming(name){return ' Όνομα αρχείου: δώσε στην έξοδο τον τίτλο ακριβώς «'+name.replace(/\.[a-z0-9]+$/,'')+'» (χωρίς άλλες λέξεις), ώστε το αρχείο που θα κατεβάσω να λέγεται '+name+'.'}
function pInfo(u){return 'Φτιάξε infographic στα ελληνικά για '+DATA.audience+' με θέμα «'+u.short+'». Δείξε μόνο αυτά: '+u.goals.join(' ')+
' Λίγες λέξεις, μεγάλα γράμματα, απλά σχήματα, κατακόρυφη διάταξη. Χρησιμοποίησε την ορολογία των πηγών.'+naming(fileName(u.tag,'infographic'))}
function pVideo(u){return 'Φτιάξε σύντομο βίντεο εξήγησης (έως 3 λεπτά) στα ελληνικά για '+DATA.audience+' με θέμα «'+u.short+'». Κάλυψε: '+u.goals.join(' ')+
' Απλή γλώσσα, ένα παράδειγμα από την καθημερινότητα, χωρίς ύλη έξω από τις πηγές.'+naming(fileName(u.tag,'video'))}
function pSim(u,tool,scenario){var n=fileName(u.tag,'prosomoiosi');
return 'ΜΗΝ φτιάξεις Video Overview ούτε βίντεο με διαφάνειες. Γράψε και εκτέλεσε κώδικα στον υπολογιστή του notebook που παράγει ένα αρχείο MP4 με όνομα '+n+'.\n'+
'Περιεχόμενο: προσομοίωση της οθόνης του εργαλείου «'+tool+'», σαν καταγραφή οθόνης, για '+DATA.audience+'.\n'+
'Σενάριο: '+scenario+'\n'+
'Απαιτήσεις: 1280x720, 60 έως 90 δευτερόλεπτα, ορατός δείκτης ποντικιού, πληκτρολόγηση χαρακτήρα-χαρακτήρα, κάθε βήμα με μεγάλη ελληνική λεζάντα στο κάτω μέρος, '+
'παύση 3 δευτερολέπτων στο αποτέλεσμα. Σχεδίασε απλοποιημένη δική σου απεικόνιση του περιβάλλοντος, χωρίς λογότυπα και χωρίς προσωπικά δεδομένα. '+
'Χρησιμοποίησε γραμματοσειρά που δείχνει σωστά τα ελληνικά και έλεγξε δύο καρέ πριν μου δώσεις το αρχείο.'}
function pGeneral(u){return 'Με βάση ΜΟΝΟ τις πηγές του notebook, φτιάξε [ΕΙΔΟΣ ΠΕΡΙΕΧΟΜΕΝΟΥ] στα ελληνικά για '+DATA.audience+' με θέμα «'+u.short+'»'+pagesRef(u.pages)+'.\n'+
'Στόχοι: '+u.goals.join(' ')+'\nΈκταση/διάρκεια: [ΕΚΤΑΣΗ]\nΎφος: [ΥΦΟΣ], σύντομες προτάσεις, '+terms()+'.\nΝα περιέχει: [ΤΙ ΝΑ ΠΕΡΙΕΧΕΙ]\nΝα μην περιέχει: ύλη έξω από τις πηγές, προσωπικά δεδομένα.\n'+
'Όνομα αρχείου: '+u.tag+'-[ΕΙΔΟΣ-ΜΕ-ΛΑΤΙΝΙΚΑ] (δώσε αυτόν τον τίτλο στην έξοδο).'}
