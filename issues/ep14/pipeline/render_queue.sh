#!/bin/bash
cd /home/claude/ep14
r(){ # script fmt lang gap chgap kind
  id=$(python3 -c "import json;print(json.load(open('scripts/$1.json'))['id'])")
  [ -f out/video2/$id.mp4 ] && return
  echo "START $id $(date +%T)"
  GAP=$4 CH_GAP=$5 python3 tools/render2.py scripts/$1.json out/audio/$id/timing.json $2 out/thumbs/issue-ep14-$6-$3-thumb.jpg out/video2/$id.mp4 > /tmp/render_$id.log 2>&1 || echo "FAIL $id"
  echo "END $id $(date +%T)"
}
r en_shorts short en 0.4 1.4 shorts
r jp_shorts short jp 0.45 1.4 shorts
r ko_feed feed ko 0.45 1.4 threads
r en_feed feed en 0.4 1.4 threads
r jp_feed feed jp 0.4 1.4 threads
r ko_longform long ko 0.6 1.6 youtube
r en_longform long en 0.7 1.6 youtube
r jp_longform long jp 0.6 1.6 youtube
echo ALLDONE
