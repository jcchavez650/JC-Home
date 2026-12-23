#!/bin/bash
# frames/ + mix.wav -> jaguar-survival.mp4  (needs every frame except the rewind, 569-598, which post.py makes itself)
cd "$(dirname "$0")"; . venv/bin/activate; mkdir -p seg; export STRICT=1
miss=$(python - <<'P'
import os; print(*[i for i in range(1440) if not 569<=i<599 and not os.path.exists(f'frames/{i:05d}.png')][:20])
P
); [ -n "$miss" ] && { echo "missing frames: $miss"; exit 1; }
for k in 0 1 2 3; do python post.py part $((k*360)) $((k*360+360)) seg/$k.mp4 & done; wait
printf "file '%s'\n" 0.mp4 1.mp4 2.mp4 3.mp4 > seg/list.txt
ffmpeg -y -loglevel error -f concat -safe 0 -i seg/list.txt -i mix.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 20 -maxrate 11M -bufsize 16M -profile:v high -g 48 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 60 -movflags +faststart jaguar-survival.mp4
ls -la jaguar-survival.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,duration -of compact jaguar-survival.mp4
