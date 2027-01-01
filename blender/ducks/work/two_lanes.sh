#!/bin/bash
# two_lanes.sh "first lane" "second lane" ["heavy scenes, alone at the end"] : two renders side by side. Arguments of a lane are those of full5.sh
# Why: one render used only 2.2 of 4 cores, two together gave a picture every 6 seconds and not every 11 (pictures with much foam or spray: every 10).
# The second lane needs its own temp folder, because the kit allows one Blender per temp folder. Never put a scene that needs more than half of the memory in a lane.
S=${WORK:?set WORK to the working folder}; mkdir -p $S/tmpB
( $S/full5.sh $1; echo "$(date -u +%H:%M:%S) LANE A QUEUE END" ) >> $S/queue.log 2>&1 & A=$!
( export TMPDIR=$S/tmpB; $S/full5.sh $2; echo "$(date -u +%H:%M:%S) LANE B QUEUE END" ) >> $S/queue_s4.log 2>&1 & B=$!
wait $A $B; [ -n "$3" ] && $S/full5.sh $3 >> $S/queue_s4.log 2>&1; echo "$(date -u +%H:%M:%S) QUEUE END" >> $S/queue_s4.log
