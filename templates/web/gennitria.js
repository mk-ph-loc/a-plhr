// Γεννήτρια: [όνομα, κατάληξη αρχείου, επίθημα, πού φτιάχνεται, πού μπαίνει, οδηγία είδους, προεπιλεγμένη έκταση]
var F = DATA.folder;
var KINDS = [
 ['Infographic','png','infographic','Studio → Infographic → προσαρμογή','Έγγραφα '+F+'/{tag} · κουτάκι «Infographic»','infographic με λίγες λέξεις, μεγάλα γράμματα και απλά σχήματα','1 σελίδα, κατακόρυφα'],
 ['Βίντεο εξήγησης','mp4','video','Studio → Video Overview → προσαρμογή','Έγγραφα '+F+'/{tag} · κουτάκι «Βίντεο εξήγησης»','βίντεο εξήγησης με αφήγηση','έως 3 λεπτά'],
 ['Βίντεο προσομοίωσης περιβάλλοντος','mp4','prosomoiosi','Συνομιλία του notebook (εκτέλεση κώδικα)','Έγγραφα '+F+'/{tag} · κουτάκι «Βίντεο προσομοίωσης»','','60-90 δευτερόλεπτα'],
 ['Ηχητική σύνοψη','mp3','audio','Studio → Audio Overview → προσαρμογή','Έγγραφα '+F+'/{tag} · «Άλλα έγγραφά μου»','ηχητική συζήτηση σύνοψης','5 λεπτά'],
 ['Παρουσίαση','pdf','parousiasi','Studio → Slide Deck → προσαρμογή','Έγγραφα '+F+'/{tag} · «Άλλα έγγραφά μου»','παρουσίαση με μία ιδέα ανά διαφάνεια','6-8 διαφάνειες'],
 ['Νοητικός χάρτης','png','xartis','Studio → Mind Map','Έγγραφα '+F+'/{tag} · «Βοηθητική εικόνα» (όνομα '+'{tag}-xartis.png)','νοητικό χάρτη των εννοιών','έως 12 κόμβους'],
 ['Οδηγός μελέτης','pdf','odigos','Studio → Reports','Έγγραφα '+F+'/{tag} · «Άλλα έγγραφά μου»','οδηγό μελέτης','1-2 σελίδες'],
 ['Κάρτες μνήμης (εξάσκηση)','','kartes','Studio → Flashcards','Μοιράζεται ως σύνδεσμος (εργαλείο «Σύνδεσμοι»). Μόνο εξάσκηση.','κάρτες μνήμης για εξάσκηση','10 κάρτες'],
 ['Κουίζ Aiken για εισαγωγή στο eClass','txt','aiken','Συνομιλία του notebook','Ασκήσεις → εισαγωγή Aiken. Μόνο εξάσκηση, όχι ύλη τεστ.','ερωτήσεις πολλαπλής επιλογής σε μορφή Aiken: η ερώτηση σε μία γραμμή, 4 γραμμές «A. …» έως «D. …», μετά «ANSWER: B», κενή γραμμή. Μόνο απλό κείμενο','8 ερωτήσεις'],
 ['Ανάρτηση ιστολογίου','','blog','Συνομιλία του notebook','Ιστολόγιο → νέα ανάρτηση → προσθήκη στην ενότητα','ανάρτηση ιστολογίου με τίτλο, 3 μικρές παραγράφους και μία ερώτηση για σχόλια','150-200 λέξεις'],
 ['Σελίδα wiki','','wiki','Συνομιλία του notebook','Wiki → νέα σελίδα','σκελετό σελίδας wiki με σύνταξη !!! για τίτλο, !! για υπότιτλο, * για λίστα, για να τον συμπληρώσουν οι μαθητές','μισή σελίδα'],
 ['Θέμα συζήτησης','','syzitisi','Συνομιλία του notebook','Συζητήσεις → νέο θέμα','θέμα συζήτησης με μία ανοιχτή ερώτηση και απλούς κανόνες απάντησης','60 λέξεις'],
 ['Περιγραφή εργασίας','','ergasia','Συνομιλία του notebook','Εργασίες → νέα εργασία','περιγραφή εργασίας με βήματα, παραδοτέο και κριτήρια','μισή σελίδα'],
 ['Ανακοίνωση','','anakoinosi','Συνομιλία του notebook','Ανακοινώσεις → νέα ανακοίνωση','σύντομη ανακοίνωση προς τους μαθητές','40 λέξεις'],
 ['Λεξικό όρων','','lexiko','Συνομιλία του notebook','Γλωσσάριο του eClass','λίστα όρων, έναν ανά γραμμή, στη μορφή «όρος: ορισμός μίας πρότασης», με τους ορισμούς των πηγών','5-8 όροι'],
 ['Ερωτηματολόγιο ανατροφοδότησης','','erotimatologio','Συνομιλία του notebook','Ερωτηματολόγια → νέο','ανώνυμο ερωτηματολόγιο ανατροφοδότησης','3 ερωτήσεις'],
 ['Περιεχόμενο για H5P','','h5p','Συνομιλία του notebook','H5P → Δημιουργία (μεταφέρεις τα κείμενα)','διαφάνειες για H5P Course Presentation: 3 διαφάνειες θεωρίας και 4 ερωτήσεις (Σωστό/Λάθος, συμπλήρωση κενού) με τις απαντήσεις','7 διαφάνειες']
];
var EXTRAS = ['ένα λυμένο παράδειγμα','ένα παράδειγμα από την καθημερινότητα','πλαίσιο «Θυμάμαι» με 3 σημεία','συχνά λάθη των μαθητών','μία μικρή δραστηριότητα στον υπολογιστή','παραπομπή στις σελίδες του βιβλίου','λεξιλόγιο όρων','ερώτηση προβληματισμού στο τέλος'];
var LEVELS = ['εύκολο','μέτριο','για μαθητές που χρειάζονται στήριξη','για τους γρήγορους'];
var STYLES = ['φιλικό','σαν ιστορία','βήμα-βήμα','παιχνίδι/πρόκληση','ουδέτερο'];
function $(id){return document.getElementById(id)}
function opts(id,list){$(id).innerHTML=list.map(function(x,i){return '<option value="'+i+'">'+esc(x)+'</option>'}).join('')}

function setUnit(){var u=DATA.units[+$('unit').value];
  $('topic').value=u?u.short:'';$('goals').value=u?u.goals.join('\n'):'';$('pages').value=u?u.pages:'';$('tag').value=u?u.tag:'h00';
  render()}
function render(){var k=KINDS[+$('kind').value],tag=($('tag').value||'h00').toLowerCase().replace(/[^a-z0-9_-]/g,''),name=tag+'-'+k[2]+(k[1]?'.'+k[1]:'');
  var extras=[].slice.call(document.querySelectorAll('#extras input:checked')).map(function(c){return EXTRAS[+c.value]});
  var goals=$('goals').value.split('\n').filter(Boolean).join(' '),p;
  if(k[2]==='prosomoiosi'){p=pSim({tag:tag},DATA.simTools[+$('tool').value],goals||$('topic').value)}
  else{p='Με βάση ΜΟΝΟ τις πηγές του notebook, φτιάξε '+k[5]+', στα ελληνικά, με θέμα «'+$('topic').value+'»'+pagesRef($('pages').value)+'.\n'+
    'Κοινό: '+$('audience').value+'. Επίπεδο: '+LEVELS[+$('level').value]+'. Ύφος: '+STYLES[+$('style').value]+'.\n'+
    'Έκταση/διάρκεια: '+$('size').value+'.\n'+(goals?'Να καλύψει: '+goals+'\n':'')+
    (extras.length?'Να περιέχει: '+extras.join(', ')+'.\n':'')+
    'Σύντομες προτάσεις και '+terms()+'. Χωρίς ύλη έξω από τις πηγές και χωρίς προσωπικά δεδομένα.'+
    (k[1]?'\n'+naming(name).trim():'')}
  if($('notes').value.trim())p+='\nΕπιπλέον: '+$('notes').value.trim();
  $('out').value=p;$('fname').textContent=k[1]?name:'— (το κείμενο το επικολλάς απευθείας στο eClass)';
  $('where').textContent=k[3];$('dest').textContent=k[4].replace(/\{tag\}/g,tag)}

opts('unit',DATA.units.map(function(u){return u.title}).concat(['Άλλο θέμα (γράφω εγώ)']));
opts('kind',KINDS.map(function(k){return k[0]}));opts('level',LEVELS);opts('style',STYLES);opts('tool',DATA.simTools);
$('extras').innerHTML=EXTRAS.map(function(x,i){return '<label><input type="checkbox" value="'+i+'"> '+x+'</label>'}).join('');
$('audience').value=DATA.audience;$('size').value=KINDS[0][6];
$('unit').addEventListener('change',setUnit);
$('kind').addEventListener('change',function(){$('size').value=KINDS[+this.value][6];render()});
document.querySelector('.card').addEventListener('input',function(e){if(e.target.id!=='unit'&&e.target.id!=='kind')render()});
$('copy').addEventListener('click',function(){copy($('out').value,this)});
$('copyname').addEventListener('click',function(){copy($('fname').textContent,this)});
setUnit();
