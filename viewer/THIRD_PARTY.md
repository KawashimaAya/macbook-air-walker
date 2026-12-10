# Third-party code

`vendor/` contains selected unmodified ES modules from **Three.js 0.180.0**, downloaded from the npm `three` package. Its MIT license is preserved at `vendor/THREE-LICENSE.txt`.

Bundled modules: `three.module.js`, `three.core.js`, `OrbitControls`, `GLTFLoader`, `BufferGeometryUtils`, `RoomEnvironment`. Imports use the local import map; no third-party CDN, tracking script, fonts, or external model asset is required by this viewer.

`assets/macbook_black.glb` is this project's original procedural geometry, exported by Blender using `scripts/export_viewer_model.py`. It is covered by the project's MIT license, not the Three.js license. Browser MP4 exports under `assets/ghost_terminal.mp4` are generated locally; the delivered copy lives under `media/`.
