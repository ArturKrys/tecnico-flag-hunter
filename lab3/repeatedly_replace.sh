#!/bin/bash

TMPDIR="/tmp/apple"
SYM_LINK="$TMPDIR/sym_link"
FLAG="/challenge/flag"
NORMAL_FILE="$TMPDIR/file"

mkdir -p "$TMPDIR"

# 1. Write normal file
rm -f "$NORMAL_FILE"
echo "nothing" > "$NORMAL_FILE"
chmod 644 "$NORMAL_FILE"
#echo "[WRITE] wrote normal file"

while true; do
    # 1. normal symlink
    #rm -f "$SYM_LINK"
    ln -sf "$NORMAL_FILE" "$SYM_LINK"
    #echo "[SYMLINK] $SYM_LINK -> $NORMAL_FILE"

    #sleep 0.05

    # 2. flag symlink
    #rm -f "$SYM_LINK"
    ln -sf "$FLAG" "$SYM_LINK"
    #echo "[SYMLINK] $SYM_LINK -> $FLAG"

    #sleep 0.05
done
