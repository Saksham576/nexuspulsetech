#!/bin/bash
# fetch frames rendered for the current render commit
cd /tmp/c; sha=$(git rev-parse HEAD); git fetch -q --depth 1 -f origin 'refs/heads/frames-*:refs/remotes/origin/frames-*' 2>/dev/null
n=0; for i in $(seq 0 19); do r=origin/frames-$i
 [ "$(git log -1 --format=%s $r 2>/dev/null)" = "$sha" ] && { n=$((n+1)); git archive $r out 2>/dev/null | tar x -C /tmp/c; }; done; echo "$n of 20 machines done"
