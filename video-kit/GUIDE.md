# HB AI short videos

Branch `media` holds the video tools and finished videos. Never merge it into `main` (the live blog).

Published so far (add a line after each upload; never repeat a topic):
- 2026-12-24 | Meta Muse | https://youtube.com/shorts/06AKmvOGl2k | videos/2026-12-24-muse.mp4
- 2026-12-24 | Higgsfield (affiliate) | https://youtube.com/shorts/krVpe1CoWxI | videos/2026-12-24-higgsfield.mp4 | scenes in video-kit/example-higgsfield
- 2026-12-26 | Suno v6.1 | https://youtube.com/shorts/ucmvKUX_YZY | videos/2026-12-26-suno.mp4 | scenes in video-kit/example-suno
- 2026-12-28 | Ideogram Layerize | https://youtube.com/shorts/WAopbMvReHc | videos/2026-12-28-ideogram-layerize.mp4 | scenes in video-kit/example-layerize
- 2026-12-31 | ChatGPT sound generation | https://youtube.com/shorts/9h3APa8mLeg | videos/2026-12-31-chatgpt-sound.mp4 | scenes in video-kit/example-chatgpt-sound

## Make a video (1080x1920, 30 fps, 30 to 45 seconds)
1. Copy `video-kit` to a work folder. The files there are the finished Muse video: a worked example, not a fill-in template.
2. Voice: `pip install --break-system-packages kokoro-onnx soundfile`, then download kokoro-v1.0.onnx and voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/ into `tts/`.
3. `audio.py`: replace the lines in L (7 to 9 short spoken sentences) and the CAP replacements, and run it. It writes mix.wav and t.json. Spell numbers and web addresses the way they are spoken.
4. `page.html`: write new scenes in SC and matching animation in F, one per line of speech. Keep the background, fonts, captions, colors and logo. Change the pictures and layout so videos do not look alike. word(line, 'text') gives the time a word is spoken. Keep the right 180 px and the bottom 400 px clear near the captions.
5. Look first: `python3 film.py still 3 8 13 ...`, one frame per scene, and open the images. Fix overlaps, clipped text and wrong wraps.
6. Render: `python3 film.py film 0 2 & python3 film.py film 1 2 & wait`, join part0.mp4 and part1.mp4 with the ffmpeg concat demuxer (-c copy), then add mix.wav with `-af loudnorm=I=-14:TP=-1.5 -ar 48000 -c:a aac -b:a 192k -movflags +faststart`.

Rules: facts from the official page plus one independent source, checked that day. Say one real downside. No logos, no copied footage, music or voices, no real people, no claim of hands-on testing. Last scene: hbcomputer.com, "Independent blog, not affiliated with X. Screens shown are illustrations. Checked DATE."

## Upload (YouTube Studio, channel HB AI, @hbaiapps, id UC0uZpiocXv9y3AgJ2xJUd9g)
Commit the mp4 to `videos/` on this branch and push. In the built-in browser open
https://studio.youtube.com/channel/UC0uZpiocXv9y3AgJ2xJUd9g/videos/upload?d=ud
and, with the page's script tool, fetch the file from raw.githubusercontent.com (it allows this), check its size, wrap it in a File, set it on the `input[type=file]` found through the shadow roots, and dispatch a bubbling `change` event.
Title (end with a space after #shorts so the tag menu closes), description with https://hbcomputer.com, not made for kids, no paid promotion (yes if the video itself promotes an affiliate link), AI use: yes. Continue only if the checks find no problem, then Public, then publish. Wait for the "video published" dialog and copy the link.
