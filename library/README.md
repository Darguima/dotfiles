# Custom modules

## tailscale_info

Tailnet info of this device, from the `tailscale` CLI of the host. Fails if Tailscale is not running or not logged in.
Adapted from `dotfiles_server` (there Tailscale runs in a docker container).

```yaml
- name: Getting tailnet info
  tailscale_info:
  register: tailnet
```

```yaml
tailnet.me.name                 # archlaptop
tailnet.me.ipv4                 # 100.x.x.x
tailnet.me.ipv6                 # fd7a:115c:a1e0::x
tailnet.domain                  # xxx.ts.net
tailnet.devices.server.ipv4
tailnet.devices.server.ipv6
```
