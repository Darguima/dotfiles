# audio

PipeWire audio stack (no PulseAudio daemon), Intel SOF sound card and
Bluetooth headphones/speakers.

## Apps

| App | What for |
|---|---|
| `wiremix` | TUI: volume, default output/input, per app volume |
| `pwvucontrol` | GUI: same, pavucontrol made for PipeWire |
| `easyeffects` | Equalizer and effects (great for Bluetooth headphones) |
| `qpwgraph` | See and change which app is connected to which device |
| `alsamixer` | Low level sound card mixer (when PipeWire looks fine but there is no sound) |

## Debug

### What is playing where

```sh
wpctl status                 # devices, default output (*) and app streams
wpctl inspect @DEFAULT_AUDIO_SINK@
pw-top                       # live: latency, CPU, ERR column = dropouts
```

### Bluetooth

```sh
wpctl status                                  # headphones should show as a sink
pactl list cards | grep -iE "bluez|active profile"
#   a2dp-sink-*       = music profile (good quality, no mic)
#   headset-head-unit = call profile (mic on, lower quality)
wpctl inspect <sink id> | grep -i codec       # LDAC / AAC / aptX / SBC
```

WirePlumber switches to the call profile when an app opens the mic and back
to music after (`wpctl settings | grep autoswitch`).

### Is it all PipeWire?

```sh
pactl info | grep "Server Name"     # "PulseAudio (on PipeWire x.y.z)"
pacman -Q pulseaudio jack2          # both should be "not found"
```

### Logs and restart

```sh
journalctl --user -u wireplumber -u pipewire -b
systemctl --user restart wireplumber pipewire pipewire-pulse
```
