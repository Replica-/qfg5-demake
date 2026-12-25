export OMP_NUM_THREADS=1; s=n_sword_; b=n_bare_
for g in ${s}1,${s}2,${s}3 ${s}4,${s}5 ${s}6,${s}7,${s}8 ${b}1,${b}2,${b}3 ${b}4,${b}5,${b}6 ${b}7,${b}8 ${b}9,${b}10,${b}11; do timeout 100 python -W ignore build/hero/finalg.py $g 2>&1 | tail -1 & done; wait
(python build/hero/sheetg.py build/hero/l1.png 330 ${s}1 ${s}2 ${s}3 ${s}4 & python build/hero/sheetg.py build/hero/l2.png 330 ${s}5 ${s}6 ${s}7 ${s}8 & python build/hero/sheetg.py build/hero/l3.png 330 ${b}1 ${b}2 ${b}3 ${b}4 ${b}5 & python build/hero/sheetg.py build/hero/l4.png 330 ${b}6 ${b}7 ${b}8 ${b}9 ${b}10 ${b}11 & wait)
