#!/bin/bash
# Microsoft Rocketbox avatars (MIT licence, github.com/microsoft/Microsoft-Rocketbox): FBX + colour/normal/opacity textures, shrunk to 1024 px.
# bash sealed/blender/fetch_rocketbox.sh  -> sealed/blender/rbx/<name>/   (not committed: download on every machine / runner)
cd "$(dirname "$0")"; mkdir -p rbx; cd rbx; B=https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/Assets/Avatars/Adults
for n in Male_Adult_01 Male_Adult_02 Male_Adult_05 Male_Adult_08 Male_Adult_12 Female_Adult_01 Female_Adult_03 Female_Adult_06 Female_Adult_10 Female_Adult_12; do
  mkdir -p $n; [ -s $n/$n.fbx ] || curl -sL -m 180 -o $n/$n.fbx $B/$n/Export/$n.fbx
  for t in $(strings $n/$n.fbx | grep -oE "[A-Za-z0-9_]+_(color|normal)\.tga" | sort -u); do b=${t%.tga}; ls $n/$b.* >/dev/null 2>&1 || curl -sL -m 180 -o $n/$t "$B/$n/Textures/$t"; done
done
python3 - <<'PY'
from PIL import Image; import glob, os
for f in glob.glob('*/*.tga'):
    im = Image.open(f); im = im.resize((1024, 1024)) if im.width > 1024 else im
    (im if 'opacity' in f else im.convert('RGB')).save(f[:-4] + ('.png' if 'opacity' in f else '.jpg'), quality=90); os.remove(f)
PY
