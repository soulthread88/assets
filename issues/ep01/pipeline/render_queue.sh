#!/bin/bash
cd /home/claude/ep14
mkdir -p out/video3
r(){
  id=$(python3 -c "import json;print(json.load(open('scripts/$1.json'))['id'])")
  out=out/video3/issues-ep01-$7-$3.mp4
  [ -f $out ] && return
  th=out/thumbs_user/issues-ep01-$7-$3-thumb.jpg; [ -f $th ] || th=out/thumbs/issues-ep01-$6-$3-thumb.jpg
  echo "START $out $(date +%T) $th"
  GAP=$4 CH_GAP=$5 python3 tools/render2.py scripts/$1.json out/audio/$id/timing.json $2 $th $out > /tmp/render_$7_$3.log 2>&1 || echo "FAIL $out"
  echo "END $out $(date +%T)"
}
for L in $LANGS; do
  case $L in ko) g=0.45; gl=0.6;; en) g=0.55; gl=0.7;; *) g=0.4; gl=0.6;; esac
  gs=$g; cs=1.4; [ $L = jp ] && gs=0.2 && cs=1.0
  r ${L}_shorts short $L $gs $cs shorts shorts
  gf=$g; cf=1.4; [ $L = jp ] && gf=0.3 && cf=1.2
  r ${L}_feed feed $L $gf $cf threads threads
  r ${L}_longform long $L $gl 1.6 youtube long
done
echo ALLDONE
