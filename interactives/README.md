# Διαδραστικά

Ένας φάκελος ανά διαδραστικό: `interactives/<όνομα>/NN-titlos.html` + `assets/{css,js,img}/`.
Ξεκίνα με αντίγραφο του `templates/interactive/` (σελίδα bg-loader + κοινό CSS + παράδειγμα JS):

```bash
cp -r templates/interactive interactives/<όνομα>
```

Το `bash build/all.sh` φτιάχνει `dist/eclass/<όνομα>-ebook.zip` για κάθε φάκελο (Ηλεκτρονικό Βιβλίο eClass).
Κανόνες: `templates/README.md` § Διαδραστικά. Ο bg-loader ΔΕΝ τροποποιείται.
