# openHASP + Sonos – Home Assistant YAML example

This repository contains a **sanitized** (no personal network data) example configuration for:
- openHASP plates (MQTT)
- Sonos “master/slaves” logic (favorites-based source & playlist dropdowns)
- Helper sensors/binary_sensors (modern `template:` syntax, HA 2026.6+ safe)

## Folder structure
- `homeassistant/` → YAML to place in your HA config folder
- `openhasp/` → openHASP JSONL pages + example device config

## Quick start (Home Assistant)
1. Copy files from `homeassistant/` into your HA config folder:
   - `configuration.yaml`
   - `automations.yaml`
   - `groups.yaml`
2. Create `homeassistant/secrets.yaml` by copying `homeassistant/secrets.example.yaml`
   - Fill in `ha_base_url` (example: `http://192.168.1.10:8123`)
3. In HA: **Settings → System → Check configuration** → Restart

## Quick start (openHASP)
1. Copy `openhasp/pages.jsonl` and `openhasp/gs-t3e.jsonl` to your openHASP device filesystem (usually `L:/`).
2. Create your device config:
   - Copy `openhasp/config.example.json` → `openhasp/config.json`
   - Fill in WiFi + MQTT credentials and your node name
3. Reboot the openHASP device.

> **Security note:** the example enables Telnet in the device config. Consider disabling it in your own setup.

## What you must adapt (search & replace)
### 1) openHASP node name
The examples use `smartcontrol` as the node name:
- HA entity: `openhasp.smartcontrol`
- MQTT topics: `hasp/smartcontrol/...`

If your node is different, replace **everywhere**:
- `smartcontrol` → `YOUR_NODE`

### 2) Sonos master entity
In `groups.yaml` set your initial Sonos master:
- Replace `media_player.your_sonos_master` with your real Sonos entity (e.g. `media_player.living_room`).

The automation/templates use `group.sonos_all` (master is always the first entity).

### 3) Favorites sensor
The dropdown logic expects a sensor named:
- `sensor.sonos_favorites` with attribute `items` (a dict of favorites)

If your sensor name differs, update it in `homeassistant/configuration.yaml`.

### 4) Optional devices
If you don’t have these, remove or adapt the related template sensors/automations:
- TV: `media_player.sony_kd_65a85`

## Keeping your data private
- Put **all** private values into `homeassistant/secrets.yaml` and keep it out of Git via `.gitignore`.
- Do **not** commit `openhasp/config.json` (WiFi/MQTT creds). Commit only `config.example.json`.

## Troubleshooting
- If dropdowns are empty: verify `sensor.sonos_favorites` exists and has the `items` attribute.
- If images (map/album art) don’t show: verify `ha_base_url` is reachable from the openHASP device.

---
If you want, I can also provide a small redaction script that scans your HA YAML and replaces IPs/SSIDs/usernames automatically (so you can export updates safely).
