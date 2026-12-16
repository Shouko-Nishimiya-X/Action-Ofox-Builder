#!/usr/bin/env python3
"""Deduce las opciones de compilación leyendo un device tree ya clonado."""
import os, re, sys, pathlib

tree = pathlib.Path(sys.argv[1])
env = os.environ.get
branch = env("TREE_BRANCH", "")

def read(pattern):
    out = []
    for f in sorted(tree.rglob(pattern)):
        if ".git" not in f.parts:
            text = f.read_text(errors="ignore")
            out.append(re.sub(r"(?m)^\s*#.*$", "", text))
    return "\n".join(out)

mk = read("*.mk")

def fail(msg):
    sys.exit(f"::error::{msg}")

def flag(name):
    return re.search(rf"(?m)^\s*{name}\s*[:?]?=\s*true\b", mk) is not None

def chosen(name):
    value = env(name, "").strip()
    return "" if value == "auto" else value

# Producto de lunch
makefile = chosen("IN_MK")
if not makefile:
    products = tree / "AndroidProducts.mk"
    names = re.findall(r"\$\(LOCAL_DIR\)/([\w.-]+)\.mk", products.read_text(errors="ignore")) if products.is_file() else []
    if not names:
        names = [f.stem for f in sorted(tree.glob("*.mk")) if f.stem.startswith(("twrp_", "omni_", "fox_"))]
    names.sort(key=lambda n: not n.startswith("twrp_"))
    if not names:
        fail("No se encontró el producto en AndroidProducts.mk; rellena makefile_name")
    makefile = names[0]

# Ruta y codename
path = chosen("IN_PATH")
if not path:
    m = re.search(r"(?m)^\s*DEVICE_PATH\s*:?=\s*(device/[\w.-]+/[\w.$()-]+)", mk)
    path = m.group(1) if m and "$" not in m.group(1) else ""
if not path:
    found = re.findall(r"device/[\w.-]+/[\w.-]+", mk)
    suffix = makefile.split("_", 1)[-1]
    same = [p for p in found if p.split("/")[-1] == suffix]
    path = same[0] if same else ""
if not path:
    fail("No se pudo deducir device_path; rellénalo a mano")
name = chosen("IN_NAME") or path.rstrip("/").split("/")[-1]

# Versión de OrangeFox
manifest = chosen("IN_MANIFEST")
if not manifest:
    for text in (branch, makefile):
        m = re.search(r"(?<!\d)(16|14|12)(?:\.\d)?(?!\d)", text)
        if m:
            manifest = {"16": "16.0", "14": "14.1", "12": "12.1"}[m.group(1)]
            break
if not manifest:
    manifest = "12.1"
    print("::warning::La rama no indica la versión; se usa 12.1. Elige manifest_branch si no es correcto.")

# Imagen a compilar
target = chosen("IN_TARGET")
if not target:
    if flag("BOARD_MOVE_RECOVERY_RESOURCES_TO_VENDOR_BOOT"):
        target = "vendorboot"
    elif flag("BOARD_USES_RECOVERY_AS_BOOT"):
        target = "boot"
    else:
        target = "recovery"

# Particionado
layout = chosen("IN_LAYOUT")
if not layout:
    if flag("ENABLE_VIRTUAL_AB") or "virtual_ab_ota" in mk:
        layout = "virtual_ab"
    elif flag("AB_OTA_UPDATER"):
        layout = "ab"
    else:
        layout = "a_only"

result = dict(device_path=path, device_name=name, makefile_name=makefile,
              manifest_branch=manifest, build_target=target, device_layout=layout)
for key, value in result.items():
    print(f"{key}={value}")
with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as out:
    out.writelines(f"{k}={v}\n" for k, v in result.items())
