#!/bin/bash
# tells me about: a scene finished, a scene incomplete, nothing new, little disk, queue ended
S=${WORK:?set WORK to the working folder}; declare -A n
for q in queue queue_s1 queue_x queue_s4; do n[$q]=$( [ -e $S/$q.log ] && wc -l < $S/$q.log || echo 0 ); done
while :; do for q in queue queue_s1 queue_x queue_s4; do [ -e $S/$q.log ] || continue; m=$(wc -l < $S/$q.log); [ $m -gt ${n[$q]} ] && sed -n "$((n[$q] + 1)),${m}p" $S/$q.log | grep -E "DONE|NOT COMPLETE|nothing new|QUEUE END|rror" | grep -v EGL | sed "s/^/$q: /"; n[$q]=$m; done
 a=$(df -BG --output=avail /tmp | tail -1 | tr -dc 0-9); [ $a -lt 6 ] && { echo "only $a GB disk left"; sleep 600; }; sleep 15; done
