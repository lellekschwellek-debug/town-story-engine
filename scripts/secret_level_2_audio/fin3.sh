cd /home/user/town-story-engine/bounce/clips/secret_level_2; T=/tmp/claude-0/s/706690698919/scratchpad
cp timings_v1.json timings.json; python $T/joinN2.py; [ $(ls raw | wc -l) = $(cat n.txt) ] || { echo MISSING; exit 1; }
python /tmp/claude-0/s/706690698919/scratchpad/sfx3.py; sed 's#/timings.json#/timings_v2.json#' $T/finN2.py > $T/finE.py
for w in 0 1 2 3; do OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python $T/finE.py $w & done; wait
cp timings_v2.json timings.json
MUSIC_DB=17 python ../../../audio_tools/mix.py 165.31
ffmpeg -v error -y -f concat -i l.txt -i audio/final_audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart out.mp4 && ls -la out.mp4 && date
