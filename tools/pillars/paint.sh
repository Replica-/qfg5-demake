cd /e/Development/qfg5-demake
P="Repaint this sheet of three game panels as a soft detailed gouache painting, keeping every shape, size and place exactly as it is and the plain bright blue background. Ancient Greek temple style: cream white marble tablets, round fluted white marble columns with carved gilded corinthian capitals of acanthus leaves, gilded mouldings, a small temple with pediment over a deep crimson niche with a steel sword with golden hilt, in the four golden corners dark red warriors like on a greek vase. The black slots stay plain black. No letters, no text."
for i in $(seq 1 110); do
  u=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | tr -d '\r ')
  if [ "$u" -lt 3500 ] || curl -s -m 3 http://127.0.0.1:8188/queue >/dev/null; then
    for s in 6 11; do bash build/folk/kw.sh pillars_$s pillars.png "$P" $s; done; echo DONE; exit; fi
  sleep 20
done
echo STILL BUSY
