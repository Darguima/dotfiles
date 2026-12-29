#!/usr/bin/python3
# -*- coding: utf-8 -*-

DOCUMENTATION = r"""
---
module: tailscale_info
short_description: Returns the tailnet info of this device (its IPs, the tailnet domain and the other devices)
description:
  - Runs C(tailscale status --json) with the Tailscale CLI of the host.
  - Fails if Tailscale is not running or this device is not logged in / has no tailnet IP.
  - Read only, it never changes anything, and it runs the command again on every call (no caching).
options: {}
"""

EXAMPLES = r"""
- name: Getting tailnet info
  tailscale_info:
  register: tailnet

- debug:
    msg: "{{ tailnet.me.ipv4 }} {{ tailnet.domain }} {{ tailnet.devices.server.ipv4 }}"
"""

RETURN = r"""
me:
  description: This device on the tailnet.
  type: dict
  sample: {"name": "archlaptop", "ipv4": "100.x.x.x", "ipv6": "fd7a:115c:a1e0::2"}
domain:
  description: MagicDNS domain of the tailnet.
  type: str
  sample: your-tailnet.ts.net
devices:
  description: Other devices of the tailnet, keyed by device name (lowercase, as used by MagicDNS).
  type: dict
  sample: {"server": {"ipv4": "100.x.x.x", "ipv6": "fd7a:115c:a1e0::1"}}
"""

import ipaddress
import json

from ansible.module_utils.basic import AnsibleModule


def device_name(node):
    """Device name as shown in the admin console / MagicDNS: first label of DNSName."""
    dns_name = (node.get("DNSName") or "").rstrip(".")
    if dns_name:
        return dns_name.split(".")[0].lower()
    return (node.get("HostName") or "").lower()


def split_ips(node):
    ipv4 = ipv6 = None
    for ip in node.get("TailscaleIPs") or []:
        version = ipaddress.ip_address(ip).version
        if version == 4 and ipv4 is None:
            ipv4 = ip
        elif version == 6 and ipv6 is None:
            ipv6 = ip
    return ipv4, ipv6


def main():
    module = AnsibleModule(
        argument_spec=dict(),
        supports_check_mode=True,
    )

    rc, stdout, stderr = module.run_command(["tailscale", "status", "--json"])
    if rc != 0:
        module.fail_json(
            msg="Could not run `tailscale status`. Is tailscaled running?",
            rc=rc, stderr=stderr,
        )

    try:
        status = json.loads(stdout)
    except ValueError as e:
        module.fail_json(msg=f"Invalid JSON from `tailscale status`: {e}", stdout=stdout)

    backend_state = status.get("BackendState")
    if backend_state != "Running":
        module.fail_json(
            msg=f"Tailscale is not connected to the tailnet (BackendState: {backend_state}). "
                "Log in with `tailscale up`."
        )

    me = status.get("Self") or {}
    me_ipv4, me_ipv6 = split_ips(me)
    if not me_ipv4 and not me_ipv6:
        module.fail_json(msg="This device has no tailnet IP.")

    domain = status.get("MagicDNSSuffix") or (status.get("CurrentTailnet") or {}).get("MagicDNSSuffix")

    devices = {}
    for peer in (status.get("Peer") or {}).values():
        ipv4, ipv6 = split_ips(peer)
        devices[device_name(peer)] = {"ipv4": ipv4, "ipv6": ipv6}

    module.exit_json(
        changed=False,
        me={"name": device_name(me), "ipv4": me_ipv4, "ipv6": me_ipv6},
        domain=domain,
        devices=devices,
    )


if __name__ == "__main__":
    main()
