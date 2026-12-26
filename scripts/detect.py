#!/usr/bin/env python3
"""Deduce todas las opciones de compilación leyendo un device tree ya clonado."""
import os
import pathlib
import re
import sys

tree = pathlib.Path(sys.argv[1])
env = os.environ.get
branch = env("TREE_BRANCH", "")


def read_files(pattern):
    out = []
    for f in sorted(tree.rglob(pattern)):
        if ".git" not in f.parts:
            text = f.read_text(errors="ignore")
            out.append(re.sub(r"(?m)^\s*#.*$", "", text))
    return "\n".join(out)


mk = read_files("*.mk")
vendorsetup_path = tree / "vendorsetup.sh"
vs = ""
if vendorsetup_path.is_file():
    vs = re.sub(r"(?m)^\s*#.*$", "", vendorsetup_path.read_text(errors="ignore"))
all_cfg = f"{mk}\n{vs}"


def fail(msg):
    sys.exit(f"::error::{msg}")


def flag(name, text=None):
    src = all_cfg if text is None else text
    return (
        re.search(rf"(?m)^\s*(?:export\s+)?{name}\s*[:?]?=\s*(?:true|1)\b", src)
        is not None
    )


def get_var(name, text=None):
    src = all_cfg if text is None else text
    m = re.search(rf"""(?m)^\s*(?:export\s+)?{name}\s*[:?]?=\s*["']?([^"'\r\n#]+?)["']?\s*$""", src)
    if m:
        val = m.group(1).strip()
        if val and "$" not in val:
            return val
    return ""


def chosen(name):
    value = env(name, "").strip()
    return "" if value == "auto" else value


# Producto de lunch
makefile = chosen("IN_MK")
products_path = tree / "AndroidProducts.mk"
products_text = products_path.read_text(errors="ignore") if products_path.is_file() else ""
if not makefile:
    names = re.findall(r"\$\(LOCAL_DIR\)/([\w.-]+)\.mk", products_text)
    if not names:
        names = [
            f.stem
            for f in sorted(tree.glob("*.mk"))
            if f.stem.startswith(("twrp_", "omni_", "fox_"))
        ]
    names.sort(key=lambda n: not n.startswith("twrp_"))
    if not names:
        fail("No se encontró el producto en AndroidProducts.mk; rellena makefile_name")
    makefile = names[0]

if products_text and f"{makefile}-user" not in products_text:
    print(
        f"::warning::'{makefile}-user' no figura en COMMON_LUNCH_CHOICES de AndroidProducts.mk; "
        "la build igualmente usará variante 'user' real."
    )

# Ruta y codename
def expand_mk_vars(value):
    for _ in range(3):
        def repl(match):
            return get_var(match.group(1), mk) or match.group(0)
        updated = re.sub(r"\$\(([A-Za-z0-9_]+)\)", repl, value)
        if updated == value:
            break
        value = updated
    return value


path = chosen("IN_PATH")
if not path:
    m = re.search(r"(?m)^\s*DEVICE_PATH\s*:?=\s*(device/[\w.-]+/[\w.$()-]+)", mk)
    if m:
        candidate = expand_mk_vars(m.group(1))
        path = candidate if "$" not in candidate else ""
if not path:
    found = re.findall(r"device/[\w.-]+/[\w.-]+", mk)
    suffix = makefile.split("_", 1)[-1]
    same = [p for p in found if p.split("/")[-1] == suffix]
    path = same[0] if same else ""
if not path:
    fail("No se pudo deducir device_path; rellénalo a mano")
name = chosen("IN_NAME") or get_var("FOX_BUILD_DEVICE", vs) or path.rstrip("/").split("/")[-1]

# Versión de OrangeFox
manifest = chosen("IN_MANIFEST")
if not manifest:
    for text in (branch, makefile):
        m = re.search(r"(?<!\d)(16|14|12)(?:\.\d)?(?!\d)", text)
        if m:
            manifest = {"16": "16.0", "14": "14.1", "12": "12.1"}[m.group(1)]
            break
if not manifest:
    m = re.search(r"(?i)(?:fox|twrp|ofox|android)[_-](16\.0|14\.1|12\.1)(?!\d)", all_cfg)
    if m:
        manifest = m.group(1)
if not manifest:
    manifest = "12.1"
    print("::warning::No se detectó versión en la rama ni en el tree; se usa 12.1.")

# Imagen a compilar
target = chosen("IN_TARGET")
if not target:
    if flag("BOARD_MOVE_RECOVERY_RESOURCES_TO_VENDOR_BOOT", mk):
        target = "vendorboot"
    elif flag("BOARD_USES_RECOVERY_AS_BOOT", mk):
        target = "boot"
    else:
        target = "recovery"

# Particionado (lee *.mk y vendorsetup.sh)
layout = chosen("IN_LAYOUT")
if not layout:
    if (
        flag("ENABLE_VIRTUAL_AB")
        or flag("FOX_VIRTUAL_AB_DEVICE")
        or "virtual_ab_ota" in mk
    ):
        layout = "virtual_ab"
    elif flag("AB_OTA_UPDATER") or flag("FOX_AB_DEVICE"):
        layout = "ab"
    else:
        layout = "a_only"

# Metadatos del mantenedor y variante desde el device tree
maintainer = chosen("IN_MAINTAINER") or get_var("OF_MAINTAINER")
fox_variant = chosen("IN_FOXVAR") or get_var("FOX_VARIANT")
build_type = chosen("IN_TYPE") or get_var("FOX_BUILD_TYPE") or "Unofficial"

result = dict(
    device_path=path,
    device_name=name,
    makefile_name=makefile,
    manifest_branch=manifest,
    build_target=target,
    device_layout=layout,
    maintainer=maintainer,
    fox_variant=fox_variant,
    build_type=build_type,
)
for key, value in result.items():
    print(f"{key}={value}")
with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a") as out:
    out.writelines(f"{k}={v}\n" for k, v in result.items())
