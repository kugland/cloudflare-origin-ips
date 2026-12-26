#!/usr/bin/env python3
"""Check a list of IP ranges from stdin and print it sorted, one per line.

Usage: cidr-list.py 4|6

Exits with an error, printing nothing to stdout, if the list is empty or if
any line is not a plausible Cloudflare range. People use these lists as
firewall allowlists, so a bad list must never be published.
"""

import ipaddress
import sys

# Broader ranges than these are refused: 0.0.0.0/0 is valid, but would allow
# everyone. Cloudflare's broadest are currently a /13 and a /29.
NETWORK_TYPES = {
    "4": (ipaddress.IPv4Network, 8),
    "6": (ipaddress.IPv6Network, 20),
}


def parse(text, version):
    network_type, min_prefix = NETWORK_TYPES[version]
    networks = set()
    for line in text.split("\n"):
        if not line.strip():
            continue
        if "/" not in line:
            raise ValueError(f"not a CIDR range: {line[:80]!r}")
        network = network_type(line)
        if network.prefixlen < min_prefix:
            raise ValueError(f"range is too broad: {network}")
        if not network.is_global:
            raise ValueError(f"range is not public: {network}")
        networks.add(network)
    if not networks:
        raise ValueError("the list is empty")
    return sorted(networks)


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in NETWORK_TYPES:
        sys.exit("usage: cidr-list.py 4|6")
    try:
        networks = parse(sys.stdin.read(), sys.argv[1])
    except ValueError as error:
        sys.exit(f"bad IPv{sys.argv[1]} list: {error}")
    for network in networks:
        print(network)


if __name__ == "__main__":
    main()
