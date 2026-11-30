#!/bin/sh
# Back to attempt zero: no script, no figure, no record. Run before the session and before any
# re-run, because a finished figure passes on the first Stop and the room sees no loop at all.
set -eu
rm -f plot.py figure.png LOOP.md .loop-attempts
echo "reset: no plot.py, no figure.png, no attempts recorded"
