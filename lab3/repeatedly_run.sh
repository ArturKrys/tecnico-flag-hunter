#!/bin/bash

TMPDIR="/tmp/apple"
SYM_LINK="$TMPDIR/sym_link"

mkdir -p "$TMPDIR"

while true; do
    #echo "[RUN] Launching challenge"

    # Run program, send filename into stdin, collect stdout & stderr
    OUTPUT=$(echo "$SYM_LINK" | /challenge/challenge 2>&1)

    #echo "----- OUTPUT -----"
    #echo "$OUTPUT"
    #echo "------------------"

    # Check if OUTPUT contains "SSof"
    if [[ "$OUTPUT" == *SSof* ]]; then
        echo "[INFO] 'SSof' found in output. Stopping loop."
        echo "----- OUTPUT -----"
        echo "$OUTPUT"
        echo "------------------"
        break
    fi

    #sleep 0.2
done
