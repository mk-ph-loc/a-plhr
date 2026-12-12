# a-plhr · Πληροφορική Α΄ Γυμνασίου 2026-27

Αποθετήριο υλικού του μαθήματος (δομή του manolis-eclass-course-kit, όπως η Πληροφορική Β΄ Γυμνασίου).
Δημόσιο: δεν μπαίνει εδώ αυτούσιο το σχολικό βιβλίο. Το βιβλίο ανά κεφάλαιο είναι στο ιδιωτικό `mk-ph-loc/a-plhr-piges`.

## Δομή (manolis-eclass-course-kit)

- `course.yaml` · μεταδεδομένα, 10 ενότητες, ώρες 1-45 και E1-E5 ↔ σελίδες βιβλίου, χρώματα/κεφαλίδα (ίδια με τη Β΄), ρυθμίσεις eClass
- `bank/questions.yaml` · τράπεζα ερωτήσεων (`A-E{ενότητα}-H{ώρα}-Q{αα}`)
- `content/eN-…/hNN/` · πακέτα ωρών· ώρες επανάληψης `heN/` στην τελευταία ενότητα που καλύπτουν
- `templates/`, `build/`, `ebook-src/` · πρότυπα και scripts του κιτ (δεν αλλάζουν χωρίς λόγο)
- `plan/` · ετήσιος προγραμματισμός v3 και οδηγίες ΙΕΠ

Μία ώρα στη δουλειά: `bash build/fast.sh content/e1-psifiakos-kosmos/h01 [--pdf]`
Τέλος ενότητας: `bash build/all.sh` → `dist/paradosi/eclass-…zip` και `kathigitis-…zip`
Python: πάντα `python3 build/…`. Απαιτήσεις: `python3 build/requirements_check.py`.
