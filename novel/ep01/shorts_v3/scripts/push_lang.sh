#!/bin/sh
# push final MP4 + shorts thumbnail + narration mix for one language
set -e; L=$1; W=/home/claude/work
P=$L; [ "$L" = ko ] && P=ko
MSG="EP01 shorts v3 $L: final 4K MP4 (Shorts/Reels/TikTok), thumbnail, narration mix

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01PY7NmqDwzCuAhE3rYQ6raa"
cd /home/claude/videos; mkdir -p novel/ep01/platform_$L; cp $W/out/epic_fury_ep01_shorts_$L.mp4 novel/ep01/platform_$L/
git add --sparse novel/ep01/platform_$L/epic_fury_ep01_shorts_$L.mp4; git commit -qm "$MSG"; git -c push.negotiate=true push origin HEAD:main 2>&1|tail -1
cd /home/claude/imgs; cp $W/out/epic_fury_ep01_shorts_${L}_thumb_shorts.jpg novel/ep01/shorts_v3/; git add --sparse novel/ep01/shorts_v3; git commit -qm "$MSG"; git -c push.negotiate=true push origin HEAD:main 2>&1|tail -1
cd /home/claude/audio; git sparse-checkout set --no-cone /novel/ep01/ko_v2/ /novel/ep01/en_v2/ /novel/ep01/jp_v2/ /novel/ep01/shorts_v3/ >/dev/null; mkdir -p novel/ep01/shorts_v3; cp $W/seg/$L/narration.m4a novel/ep01/shorts_v3/epic_fury_ep01_shorts_${L}_narration.m4a; git add --sparse novel/ep01/shorts_v3; git commit -qm "$MSG"; git -c push.negotiate=true push origin HEAD:main 2>&1|tail -1
