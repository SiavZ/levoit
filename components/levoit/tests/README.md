# Compile tests

Self-contained ESPHome configs that build the `levoit` component without a
`secrets.yaml`. The Wi-Fi and API credentials are inline dummies. The configs
use `../..` as the external component source, so they always build the working
copy.

[`.github/workflows/compile-tests.yml`](../../../.github/workflows/compile-tests.yml)
runs them on every pull request that touches `components/`. To run them locally:

```bash
cd components/levoit/tests
esphome compile test-all-entities.yaml
```

## What each one is for

| Config | Catches |
|--------|---------|
| `test-all-entities.yaml` | Codegen for **every entity type on every platform**. If you add an entry to a `TYPE_MAP` without working codegen, this config fails. |
| `test-fan-only.yaml` | Sources that include a platform header **without guarding on `USE_LEVOIT_*`**. With only a fan configured, ESPHome copies no `number/`, `sensor/`, `select/` … directories. Thus an unguarded include cannot resolve. |
| `test-foreign-platforms.yaml` | The subtler variant. `template` entities supply the platforms, so the **generic** `USE_SWITCH` / `USE_SELECT` / … macros are defined. But ESPHome copies no levoit platform directory. A guard on those generic macros instead of `USE_LEVOIT_*` breaks exactly here. |
| `test-ethernet.yaml` | **Ethernet instead of Wi-Fi.** There is no `wifi` component. Code that includes `wifi/wifi_component.h` or uses `wifi::global_wifi_component` fails to build. Network state must come from `network::is_connected()`. levoit only; Philips has no wired variant here. |

The two guard tests exist because that bug was real. Before them, a levoit
config with only a fan did not build at all. A config with an unrelated
`template` switch failed the same way.

## Why not one config per model

`model:` is a runtime enum. The C++ branch of every model compiles, whichever
model a config selects. Thus, configs for each model would add build time, but
no compile coverage. At compile time, only *which platforms are present*
changes. These three configs cover that.

These tests do not cover the runtime behaviour of each model. That still needs
hardware.

## The fan entity test

`test_fan_entity.py` checks what a turn-on sends. It builds the real fan entity
for the ESPHome `host` platform (`fan-host.yaml`), plays the MCU with captured
status frames and compares the power and level commands. It needs ESPHome and a
C++ compiler, on Linux or macOS, and no device. From the repo root:

```bash
python components/levoit/tests/test_fan_entity.py
```

It uses the `esphome` on `PATH`, or the program named in `ESPHOME`. The build
goes to a temporary folder; set `ESPHOME_DATA_DIR` to a folder of your own to
keep it for the next run.
[`.github/workflows/host-tests.yml`](../../../.github/workflows/host-tests.yml)
runs it on the newest and the oldest supported ESPHome.

## Adding a type

1. Add the type to the `TYPE_MAP` of the platform.
2. Add the same entry to `test-all-entities.yaml`.

The file lists types in `TYPE_MAP` order. When the two lists stay aligned, a
missing type is easy to find.
