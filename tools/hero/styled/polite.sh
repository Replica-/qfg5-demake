cd /e/Development/qfg5-demake; : > build/klein/wc2.log
idle(){ q=$(curl -s -m 5 http://127.0.0.1:8188/queue); [ -z "$q" ] || [ "$q" = '{"queue_running": [], "queue_pending": []}' ]; }
end=$((SECONDS+14400))
while [ $SECONDS -lt $end ]; do
 n=0; while [ $n -lt 4 ] && [ $SECONDS -lt $end ]; do idle && n=$((n+1)) || n=0; sleep 5; done
 curl -s -m 5 -X POST -H "Content-Type: application/json" -d '{"unload_models":true,"free_memory":true}' http://127.0.0.1:8188/free; sleep 4
 [ $(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits) -gt 5000 ] && { sleep 15; continue; }
 C:/development/fooocus/Fooocus_win64_2-5-0/python_embeded/python.exe -s build/klein/wc2.py >> build/klein/wc2.log 2>&1
 grep -q READY build/klein/wc2.log && { echo READY; exit 0; }
done; echo GAVE UP; exit 1
