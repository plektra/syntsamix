# SPDX-FileCopyrightText: 2026 Lari Mahlio
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Bambu Studio project (button-cap.3mf) for the printed button cap, shroud and fit coupon.

    python3 make_3mf.py

Needs the STL files of button_cap.py and Bambu Studio (its command line builds the project, so the
file is in Bambu Studio's own format). Printer: P1S, 0.4 mm nozzle, 0.20 mm layers. Filaments:

    1  Bambu PETG Translucent   cap window and socket post, fit coupon
    2  Bambu PETG HF, black     cap walls and border
    3  Bambu PETG HF, white     shroud

What this script adds to the command line's output: the two cap STLs become one object with two
parts, each part gets its filament, and the filament colours, flush volumes, prime tower and plate
type are set. Bambu Studio's command line does not follow a profile's "inherits" chain, so the
profiles are flattened here first.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
APP = "/Applications/BambuStudio.app/Contents"
PROFILES = os.path.join(APP, "Resources/profiles/BBL")
MACHINE = "Bambu Lab P1S 0.4 nozzle"
PROCESS = "0.20mm Standard @BBL X1C"          # the P1S uses the X1C process profiles
FILAMENTS = [("Bambu PETG Translucent @BBL X1C", "#E6F0F0"),
             ("Bambu PETG HF @BBL P1S 0.4 nozzle", "#101010"),
             ("Bambu PETG HF @BBL P1S 0.4 nozzle", "#FFFFFF")]
# object name -> [(stl, part name, filament number)]
OBJECTS = {"cap (two materials)": [("cap-two-material-body.stl", "walls and border", 2),
                                   ("cap-two-material-window.stl", "window and socket post", 1)],
           "shroud": [("shroud.stl", "shroud", 3)],
           "fit coupon": [("fit-coupon.stl", "fit coupon", 1)]}
# purge volume in mm3 when changing from filament (row) to filament (column): generous into the
# translucent and the white, small into black
FLUSH = [[0, 150, 250],
         [700, 0, 600],
         [300, 150, 0]]
PLATE = "Textured PEI Plate"


def flatten(kind, name, seen=()):
    """A profile with its "inherits" chain and "include" templates merged in."""
    path = os.path.join(PROFILES, kind, name + ".json")
    with open(path) as f:
        d = json.load(f)
    out = {}
    if d.get("inherits"):
        out.update(flatten(kind, d["inherits"], seen + (name,)))
    for inc in d.get("include", []):
        out.update(flatten(kind, inc, seen + (name,)))
    out.update(d)
    out.pop("include", None)
    if not seen:
        out["inherits"] = ""
    return out


def main():
    tmp = tempfile.mkdtemp(prefix="button-cap-3mf-")
    settings = []
    for kind, name in (("machine", MACHINE), ("process", PROCESS)):
        p = os.path.join(tmp, kind + ".json")
        with open(p, "w") as f:
            json.dump(flatten(kind, name), f)
        settings.append(p)
    fils = []
    for i, (name, _) in enumerate(FILAMENTS):
        p = os.path.join(tmp, f"filament{i + 1}.json")
        with open(p, "w") as f:
            json.dump(flatten("filament", name), f)
        fils.append(p)
    stls = [os.path.join(HERE, stl) for parts in OBJECTS.values() for stl, _, _ in parts]
    base = os.path.join(tmp, "base.3mf")
    r = subprocess.run([os.path.join(APP, "MacOS/BambuStudio"), "--load-settings", ";".join(settings), "--load-filaments", ";".join(fils),
                        "--arrange", "1", "--export-3mf", base] + stls, cwd=tmp, capture_output=True, text=True)
    if r.returncode or not os.path.exists(base):
        sys.exit(f"Bambu Studio's command line failed ({r.returncode}):\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
    x = os.path.join(tmp, "x")
    with zipfile.ZipFile(base) as z:
        z.extractall(x)

    # --- objects, parts and filaments ---
    cfg_path = os.path.join(x, "Metadata/model_settings.config")
    tree = ET.parse(cfg_path)
    root = tree.getroot()
    by_file = {}
    for obj in root.findall("object"):
        part = obj.find("part")
        src = [m.get("value") for m in part.findall("metadata") if m.get("key") == "source_file"][0]
        by_file[os.path.basename(src)] = (obj, part)

    def setmeta(el, key, value):
        for m in el.findall("metadata"):
            if m.get("key") == key:
                m.set("value", str(value))
                return
        ET.SubElement(el, "metadata", {"key": key, "value": str(value)})

    model_path = os.path.join(x, "3D/3dmodel.model")
    with open(model_path) as f:
        model = f.read()
    for oname, parts in OBJECTS.items():
        obj, part = by_file[parts[0][0]]
        setmeta(obj, "name", oname)
        setmeta(obj, "extruder", parts[0][2])
        setmeta(part, "name", parts[0][1])
        setmeta(part, "extruder", parts[0][2])
        for stl, pname, fil in parts[1:]:                       # further parts: move them into the first part's object
            obj2, part2 = by_file[stl]
            a, b = obj.get("id"), obj2.get("id")
            setmeta(part2, "name", pname)
            setmeta(part2, "extruder", fil)
            obj2.remove(part2)
            obj.insert(list(obj).index(part) + 1, part2)
            root.remove(obj2)
            for plate in root.findall("plate"):
                for inst in plate.findall("model_instance"):
                    if any(m.get("key") == "object_id" and m.get("value") == b for m in inst.findall("metadata")):
                        plate.remove(inst)
            block = re.search(rf'  <object id="{b}" .*?</object>\n', model, re.S).group(0)
            comp = re.search(r'    <component .*?/>\n', block).group(0)
            model = model.replace(block, "")
            model = re.sub(rf'(  <object id="{a}" .*?<components>\n.*?)(   </components>)', lambda m: m.group(1) + comp + m.group(2), model, count=1, flags=re.S)
            model = re.sub(rf'  <item objectid="{b}" .*?/>\n', "", model)
    for obj in root.findall("object"):
        faces = sum(int(p.find("mesh_stat").get("face_count")) for p in obj.findall("part"))
        for m in obj.findall("metadata"):
            if m.get("face_count"):
                m.set("face_count", str(faces))
    model = model.replace('<metadata name="Title"></metadata>', '<metadata name="Title">Syntsamix button cap, shroud and fit coupon (example)</metadata>')
    with open(model_path, "w") as f:
        f.write(model)
    tree.write(cfg_path, encoding="UTF-8", xml_declaration=True)

    # --- project settings ---
    ps_path = os.path.join(x, "Metadata/project_settings.config")
    with open(ps_path) as f:
        ps = json.load(f)
    n = len(FILAMENTS)
    ps["filament_colour"] = [c for _, c in FILAMENTS]
    ps["flush_volumes_matrix"] = [str(FLUSH[i][j]) for i in range(n) for j in range(n)]
    ps["flush_volumes_vector"] = ["140"] * (2 * n)
    ps["enable_prime_tower"] = "1"
    ps["curr_bed_type"] = PLATE
    with open(ps_path, "w") as f:
        json.dump(ps, f, indent=4)

    out = os.path.join(HERE, "button-cap.3mf")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        names = []
        for d, _, files in os.walk(x):
            names += [os.path.relpath(os.path.join(d, fn), x) for fn in files]
        for nme in sorted(names, key=lambda s: (s != "[Content_Types].xml", s)):
            z.write(os.path.join(x, nme), nme)
    print("wrote", out)
    print("printer", ps.get("printer_settings_id"), "| process", ps.get("print_settings_id"), "| bed", ps.get("printable_area"))
    print("filaments", list(zip(ps.get("filament_settings_id"), ps.get("filament_type"), ps["filament_colour"])))
    shutil.rmtree(tmp)


main()
