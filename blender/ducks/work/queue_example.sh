#!/bin/bash
S=${WORK:?set WORK to the working folder}; echo $$ > $S/queue_s4.pid; $S/full5.sh s4:312-375,62-125,1-61,126-311,376-546; echo "$(date -u +%H:%M:%S) QUEUE END"
