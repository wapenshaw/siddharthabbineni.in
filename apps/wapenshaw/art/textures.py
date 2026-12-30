# Downloads the stone, wood and leather that scene.py uses from Poly Haven (CC0) into art/tex/, about 60 MB.
import json, os, urllib.request
here = os.path.dirname(os.path.abspath(__file__)) + "/tex/"
os.makedirs(here, exist_ok=True)
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})).read()
for asset, size in {"rock_wall_08": "4k", "rock_face_03": "4k", "stone_tiles_02": "2k", "dark_wooden_planks": "2k", "rough_wood": "2k", "brown_leather": "2k"}.items():
    files = json.loads(get(f"https://api.polyhaven.com/files/{asset}"))
    for kind in ("Diffuse", "Rough", "Displacement"):
        with open(f"{here}{asset}_{kind}.jpg", "wb") as f: f.write(get(files[kind][size]["jpg"]["url"]))
