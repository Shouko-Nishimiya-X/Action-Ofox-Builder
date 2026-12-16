# ⚙️ Todas las opciones del builder

## Detección automática

Basta con `device_tree_url`. La rama, la ruta, el codename, el producto, la versión, la imagen y el particionado se deducen del árbol. Si rellenas un campo, se usa tu valor. La versión se deduce de la rama o del nombre del producto; si no lo indican, se usa 12.1.

## Opciones del formulario (Actions → 🦊 Recovery Build → Run workflow)

| Opción | Qué hace | Por defecto (BG7) |
|---|---|---|
| `device_tree_url` | URL https del device tree (repo público). | recovery_device_tecno_BG7 |
| `device_tree_branch` | Rama del árbol. Debe estar adaptada al manifest elegido. | `fox_16.0` |
| `device_path` | Dónde se coloca el árbol: `device/marca/codename`. | `device/tecno/BG7` |
| `device_name` | Codename; define la carpeta de salida. | `BG7` |
| `makefile_name` | Producto de `lunch`. Vacío = `twrp_CODENAME`. | vacío |
| `common_tree` | Common tree opcional con el formato `URL\|rama\|device/marca/common`. | vacío |
| `manifest_branch` | Fuentes OrangeFox: `16.0`, `14.1` o `12.1`. Con 12.1 usa Ubuntu 22.04. | `16.0` |
| `build_target` | `vendorboot` (recovery dentro de vendor_boot), `recovery` (partición propia) o `boot` (recovery dentro de boot). | `vendorboot` |
| `device_layout` | `virtual_ab`, `ab` o `a_only`. Activa `FOX_AB_DEVICE` y `FOX_VIRTUAL_AB_DEVICE`. | `virtual_ab` |
| `build_variant` | `eng` (más depuración), `userdebug` o `user`. | `eng` |
| `force_user_build` | Solo con `user`: parchea sepolicy. Si está apagado se usa `userdebug`. | no |
| `build_type` | Etiqueta: Unofficial, Beta, Alpha o Stable. Solo Stable no se marca como prerelease. | Unofficial |
| `fox_variant` | Sufijo en el nombre del archivo. | `FBEv2` |
| `patch_version` | Número entero de revisión del mantenedor. | vacío |
| `maintainer` | Nombre que muestra el recovery. | `Ryuu` |
| `extra_binaries` | Añade bash, tar, sed, lz4, zstd, xz, date, fsck.erofs y busybox. Apágalo si la imagen no cabe. | sí |
| `app_manager` | Gestor de aplicaciones. | sí |
| `delete_aromafm` | Quita el explorador AromaFM. | sí |
| `vanilla_build` | Build sin extras específicos de MIUI. | sí |
| `extra_flags` | Cualquier `FOX_*`, `OF_*` o `TW_*`, separados por espacio. | vacío |
| `sync_jobs` | Paralelismo de la descarga. Baja a 4 si falla la sincronización. | 8 |
| `create_release` | Publica en Releases. Los Artifacts se suben siempre (14 días). | sí |
| `send_to_telegram` | Envía estado y archivos (límite del bot: 50 MB). Secrets `TELEGRAM_BOT_TOKEN` y `TELEGRAM_CHAT_ID`. | no |

## Flags para `extra_flags`

Ejemplo: `OF_SCREEN_H=2418 OF_STATUS_H=100 FOX_USE_NANO_EDITOR=1`

Los valores no pueden llevar espacios. Si el árbol fija una variable con `:=`, gana el árbol (con `?=` gana el builder).
Las `TW_*` casi siempre van en `BoardConfig.mk`, donde suelen estar fijadas.

La lista oficial y completa está en `orangefox_build_vars.txt` (repo `OrangeFox/vendor/recovery` en GitLab). Estas son las más usadas:

| Flag | Efecto |
|---|---|
| `OF_SCREEN_H` | Alto de pantalla escalado a 1080 de ancho. |
| `OF_STATUS_H` | Alto de la barra de estado. |
| `OF_STATUS_INDENT_LEFT` / `_RIGHT` | Margen lateral de la barra de estado. |
| `OF_HIDE_NOTCH` | Oculta el notch. |
| `OF_CLOCK_POS` | Posición del reloj. |
| `OF_ALLOW_DISABLE_NAVBAR` | Permite ocultar la barra de navegación (`0` lo impide). |
| `OF_FLASHLIGHT_ENABLE` | Activa o desactiva la linterna. |
| `OF_USE_GREEN_LED` | Usa el LED verde. |
| `OF_OPTIONS_LIST_NUM` | Número de opciones visibles en listas. |
| `OF_QUICK_BACKUP_LIST` | Particiones del respaldo rápido, ej. `/boot;/data;`. |
| `OF_ENABLE_LPTOOLS` | Herramientas para particiones lógicas. |
| `OF_ENABLE_ALL_PARTITION_TOOLS` | Todas las herramientas de particiones. |
| `OF_DEFAULT_KEYMASTER_VERSION` | Versión de keymaster (ej. `4.1`). |
| `OF_DONT_PATCH_ENCRYPTED_DEVICE` | No parchea el cifrado forzado. |
| `OF_NO_TREBLE_COMPATIBILITY_CHECK` | Omite la comprobación de Treble. |
| `OF_NO_ADDITIONAL_MIUI_PROPS_CHECK` | Omite comprobaciones de propiedades MIUI. |
| `OF_DISABLE_MIUI_SPECIFIC_FEATURES` | Desactiva funciones de MIUI. |
| `FOX_USE_NANO_EDITOR` | Incluye el editor nano. |
| `FOX_DELETE_AROMAFM` | Quita AromaFM. |
| `FOX_ENABLE_APP_MANAGER` | Gestor de apps. |
| `FOX_RECOVERY_SYSTEM_PARTITION` | Ruta del bloque de system. |
| `FOX_RECOVERY_VENDOR_PARTITION` | Ruta del bloque de vendor. |
| `FOX_SETTINGS_ROOT_DIRECTORY` | Dónde guarda sus ajustes. |
| `TARGET_DEVICE_ALT` | Codenames alternativos (se define en `vendorsetup.sh`, no en `extra_flags`). |
