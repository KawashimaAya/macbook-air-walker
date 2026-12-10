#!/bin/zsh
cd "${0:A:h}"
if [[ -d .tools/Blender.app ]]; then
  open -a "$PWD/.tools/Blender.app" "$PWD/models/macbook_air_detailed.blend"
else
  open "$PWD/models/macbook_air_detailed.blend"
fi
