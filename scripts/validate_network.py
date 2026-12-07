"""Check the address plan and the Cisco configuration files for common mistakes.

This only reads text files. It cannot prove that the network works.

Usage: python scripts/validate_network.py [config_directory]
"""

import re
import sys
from ipaddress import ip_address, ip_network
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

MANAGED_DEVICES = {
    "HQ-EDGE-R1", "BR-R1", "HQ-CORE-SW1", "HQ-ACC-SW1", "HQ-ACC-SW2", "BR-SW1",
}
EXPECTED_DEVICES = MANAGED_DEVICES | {"ISP-R1"}

# Each entry is the start of a line that must appear in the configuration.
REQUIRED_ON_MANAGED = [
    "enable secret", "username netadmin", "ip ssh version 2",
    "ntp server 10.10.50.10",
]
REQUIRED_BY_DEVICE = {
    "HQ-EDGE-R1": ["router ospf 1", "default-information originate",
                   "ip nat inside source", "ip route 0.0.0.0 0.0.0.0 203.0.113.1"],
    "HQ-CORE-SW1": ["ip routing", "router ospf 1", "spanning-tree mode rapid-pvst"],
    "BR-R1": ["router ospf 1"],
    "HQ-ACC-SW1": ["spanning-tree mode rapid-pvst"],
    "HQ-ACC-SW2": ["spanning-tree mode rapid-pvst"],
    "BR-SW1": ["spanning-tree mode rapid-pvst"],
}


def read_table(text, first_column):
    """Return the Markdown table whose first heading is first_column."""
    rows = []
    headings = None
    for line in text.splitlines():
        if not line.startswith("|"):
            if headings:
                break
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if headings is None:
            if cells[0] == first_column:
                headings = cells
        # Skip the separator row under the headings, such as |---|---|.
        elif not set(cells[0]) <= set("-:"):
            rows.append(dict(zip(headings, cells)))
    return rows


def check_addresses(rows):
    """Check static addresses, masks, gateways and subnet overlaps."""
    errors = []
    owners = {}
    subnets = set()
    all_addresses = {row["IP address"] for row in rows}

    for row in rows:
        name = f"{row['Device']} {row['Interface']}"
        address = row["IP address"]
        subnet = ip_network(row["Subnet"])
        subnets.add(subnet)

        if address in owners:
            errors.append(f"Duplicate IP {address}: {owners[address]} and {name}")
        owners[address] = name

        if ip_address(address) not in subnet:
            errors.append(f"{name}: {address} is outside {subnet}")
        elif ip_address(address) in (subnet.network_address, subnet.broadcast_address):
            errors.append(f"{name}: {address} is not a usable host address")
        if row["Subnet mask"] != str(subnet.netmask):
            errors.append(f"{name}: mask does not match {subnet}")

        gateway = row["Default gateway"]
        if gateway != "-":
            if ip_address(gateway) not in subnet:
                errors.append(f"{name}: gateway {gateway} is outside {subnet}")
            elif gateway not in all_addresses or gateway == address:
                errors.append(f"{name}: gateway {gateway} does not belong to another device")

    ordered = sorted(subnets)
    for i, first in enumerate(ordered):
        for second in ordered[i + 1:]:
            if first.overlaps(second):
                errors.append(f"Overlapping subnets: {first} and {second}")
    return errors


def check_dhcp_pools(pools, rows):
    """Check that each pool fits its subnet and avoids static addresses."""
    errors = []
    static = {ip_address(row["IP address"]) for row in rows}
    gateways = {(row["Subnet"], row["IP address"]) for row in rows}

    for pool in pools:
        name = pool["Pool"]
        subnet = ip_network(pool["Subnet"])
        start = ip_address(pool["Start IP"])
        end = start + int(pool["Maximum users"]) - 1

        if (pool["Subnet"], pool["Default gateway"]) not in gateways:
            errors.append(f"{name}: no device has gateway {pool['Default gateway']} in {subnet}")
        if start <= subnet.network_address or end >= subnet.broadcast_address:
            errors.append(f"{name}: lease range does not fit inside {subnet}")
        if any(start <= address <= end for address in static):
            errors.append(f"{name}: lease range includes a static address")
        if ip_address(pool["DNS server"]) not in static:
            errors.append(f"{name}: unknown DNS server {pool['DNS server']}")
    return errors


def parse_config(text):
    """Return (global lines, sections). A section maps its header to its lines."""
    global_lines = []
    sections = {}
    current = None
    for line in text.splitlines():
        if not line.strip() or line.startswith("!"):
            continue
        if line.startswith(" "):
            if current is not None and line.strip() != "exit":
                current.append(line.strip())
        else:
            header = line.strip()
            global_lines.append(header)
            current = sections.setdefault(header, [])
    return global_lines, sections


def expand_vlans(text):
    """Turn a VLAN list such as '10,20-22' into a set of numbers."""
    vlans = set()
    for part in text.replace(" ", "").split(","):
        first, _, last = part.partition("-")
        vlans.update(range(int(first), int(last or first) + 1))
    return vlans


def check_vlans(device, sections):
    """Check that every VLAN a switch uses is defined on that switch."""
    defined = {1}
    for header in sections:
        match = re.fullmatch(r"vlan ([\d,\-]+)", header)
        if match:
            defined |= expand_vlans(match.group(1))

    errors = []
    for header, lines in sections.items():
        used = set()
        svi = re.fullmatch(r"interface Vlan(\d+)", header)
        if svi:
            used.add(int(svi.group(1)))
        for line in lines:
            match = re.fullmatch(
                r"switchport (?:access vlan|trunk native vlan|trunk allowed vlan) ([\d,\-]+)",
                line)
            if match:
                used |= expand_vlans(match.group(1))
        if "switchport mode trunk" in lines and not any(
                line.startswith("switchport trunk allowed vlan") for line in lines):
            errors.append(f"{device} {header}: trunk has no allowed VLAN list")
        for vlan in sorted(used):
            if not 1 <= vlan <= 4094:
                errors.append(f"{device} {header}: invalid VLAN {vlan}")
            elif vlan not in defined:
                errors.append(f"{device} {header}: VLAN {vlan} is not defined")
    return errors


def check_config(device, text, rows):
    """Compare one device configuration with the plan and expected settings."""
    errors = []
    global_lines, sections = parse_config(text)
    all_lines = global_lines + [line for lines in sections.values() for line in lines]

    if f"hostname {device}" not in global_lines:
        errors.append(f"{device}: hostname does not match the file name")

    # Compare addresses in both directions, so extra addresses are also reported.
    planned = {row["Interface"]: f"{row['IP address']} {row['Subnet mask']}"
               for row in rows if row["Device"] == device}
    configured = {}
    for header, lines in sections.items():
        for line in lines:
            if header.startswith("interface ") and line.startswith("ip address "):
                configured[header.removeprefix("interface ")] = line.removeprefix("ip address ")
    for interface in sorted(planned.keys() | configured.keys()):
        plan, actual = planned.get(interface), configured.get(interface)
        if plan != actual:
            errors.append(f"{device} {interface}: plan has {plan}, configuration has {actual}")

    # Layer 2 switches need a default gateway for management traffic.
    if device in {"HQ-ACC-SW1", "HQ-ACC-SW2", "BR-SW1"}:
        expected = [f"ip default-gateway {row['Default gateway']}"
                    for row in rows if row["Device"] == device]
        actual = [line for line in global_lines if line.startswith("ip default-gateway")]
        if actual != expected:
            errors.append(f"{device}: expected {expected}, configuration has {actual}")

    # Every ACL applied to an interface must exist.
    acl_names = {h.split()[-1] for h in sections if h.startswith("ip access-list ")}
    for header, lines in sections.items():
        for line in lines:
            match = re.fullmatch(r"ip access-group (\S+) (?:in|out)", line)
            if match and match.group(1) not in acl_names:
                errors.append(f"{device} {header}: ACL {match.group(1)} is not defined")

    required = list(REQUIRED_BY_DEVICE.get(device, []))
    if device in MANAGED_DEVICES:
        required += REQUIRED_ON_MANAGED
        vty = [lines for header, lines in sections.items() if header.startswith("line vty")]
        if not vty:
            errors.append(f"{device}: no VTY configuration")
        for lines in vty:
            for setting in ("transport input ssh", "login local", "access-class 10 in"):
                if setting not in lines:
                    errors.append(f"{device}: VTY lines are missing '{setting}'")
        if "access-list 10 permit 10.10.10.0 0.0.0.255" not in global_lines:
            errors.append(f"{device}: SSH access list 10 does not permit the IT subnet")
        # Some exports write "logging 10.10.50.10" without the word "host".
        if ("logging host 10.10.50.10" not in global_lines
                and "logging 10.10.50.10" not in global_lines):
            errors.append(f"{device}: missing Syslog server")
    for setting in required:
        if not any(line.startswith(setting) for line in all_lines):
            errors.append(f"{device}: missing '{setting}'")

    if "SW" in device:
        errors += check_vlans(device, sections)
    return errors


def check_relays(configs, pools):
    """Check that the gateway interface of each DHCP pool relays to the server."""
    relayed = set()
    for text in configs.values():
        for lines in parse_config(text)[1].values():
            if "ip helper-address 10.10.50.10" in lines:
                relayed |= {line.split()[2] for line in lines if line.startswith("ip address ")}
    return [f"{pool['Pool']}: gateway {pool['Default gateway']} has no DHCP relay"
            for pool in pools if pool["Default gateway"] not in relayed]


def main():
    config_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "configs"
    plan = (ROOT / "docs" / "ip-addressing.md").read_text(encoding="utf-8")
    rows = read_table(plan, "Device")
    pools = read_table(plan, "Pool")
    configs = {path.stem: path.read_text(encoding="utf-8-sig")
               for path in sorted(config_dir.rglob("*.cfg"))}

    errors = []
    if not rows or not pools:
        errors.append("Could not read the address or DHCP table in docs/ip-addressing.md")
    errors += check_addresses(rows)
    errors += check_dhcp_pools(pools, rows)
    for device in sorted(EXPECTED_DEVICES - configs.keys()):
        errors.append(f"{device}: configuration file is missing")
    for device, text in configs.items():
        errors += check_config(device, text, rows)
    errors += check_relays(configs, pools)

    for error in errors:
        print(f"ERROR: {error}")
    print(f"Checked {len(rows)} addresses, {len(pools)} DHCP pools and "
          f"{len(configs)} configurations: {len(errors)} error(s).")
    print("These are static checks only. They do not test live connectivity.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
