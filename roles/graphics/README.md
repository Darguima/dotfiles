# graphics

Drivers and debug tools for the Intel integrated GPU (Iris Xe, Tiger Lake).

## Is the GPU being used?

### Live usage

```sh
sudo intel_gpu_top   # "Render/3D" = drawing, "Video" = hardware video decode/encode
nvtop           # which process is using the GPU
```

Play a video: if the **Video** bar in `intel_gpu_top` goes up, it is being
decoded by the GPU. If only the CPU goes up, it is software decoding.

### Drivers loaded

```sh
vainfo | grep Driver              # should say "Intel iHD driver"
eglinfo -B | grep -i renderer     # "Mesa Intel(R) Iris(R) Xe" (llvmpipe = software, bad)
vulkaninfo --summary | grep -i devicename
clinfo -l                         # OpenCL device
```

### HuC firmware (needs a reboot after the role runs)

```sh
sudo cat /sys/kernel/debug/dri/0/gt/uc/huc_info   # "status: RUNNING"
journalctl -k -b | grep -i huc
```

### Inside apps

| App | Where to look |
|---|---|
| Zen / Firefox | `about:support` → *Media* (HARDWARE_VIDEO_DECODING) and *Graphics* |
| Chrome / Electron | `chrome://gpu` (Electron: `--enable-logging` or `nvtop`) |
| mpv | `mpv -v video.mp4 \| grep -i hwdec` → "Using hardware decoding" |
| OBS | Settings → Output → encoder "QuickSync" or "VAAPI" |
