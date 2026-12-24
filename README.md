# Kindness Comes Back Around: source

53 s, 1920x1080, 30 fps. Everything is generated in code: no 3D models, image files or audio samples. The only assets are the two Poppins font files.

## Files

| File | What it does |
|---|---|
| `film.js` | The film: environments, lighting, camera, the six scenes and their timing, titles, final compositing |
| `cast.js` | Characters, cat, dog, umbrella, bags, gift, medal; body posing |
| `kit.js` | Helpers: noise, textures, shape modelling, bendable limbs, easing |
| `audio.py` | Synthesises the music and sound effects to `a.wav` |
| `run.mjs` | Steps headless Chrome frame by frame and pipes the frames to ffmpeg |
| `build.sh` | Runs the whole thing |
| `2d-version/film.py` | The first, flat version (Python + Cairo) |

## Needs

Node 18+, Google Chrome, ffmpeg, bash, Python 3 with `numpy` and `scipy`.
The 2D version also needs `cairocffi` and `opencv-python-headless`.

## Run

    ./build.sh

On macOS, point it at Chrome first:

    export CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

Rendering uses the CPU (SwiftShader), at roughly 1-2 s per frame on 2 cores. Finished sections (`v0.mp4` to `v9.mp4`) are reused, so delete the ones you change.

## Preview single frames

    npm install
    python3 -m http.server 8123 &
    node run.mjs still 3:4.9 6:6.8     # scene:seconds, saved as s_<scene>_<seconds>.jpg

## Where to edit

- Clothes, skin, hair, sizes: `CAST` at the end of `cast.js`
- Scene action and camera: the `S` array in `film.js` (camera is the `shot(...)` call)
- Scene lengths: `LEN` in `film.js`. Sound cues in `audio.py` use fixed times, so shift them too.
- Titles: the `txt(...)` calls in `window.frame`

## Font

Poppins, by Indian Type Foundry, is licensed under the SIL Open Font License 1.1 (https://openfontlicense.org).
