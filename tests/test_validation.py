"""Run from the project root with: python -m unittest discover -s tests -v"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import validate_network as vn


def make_row(device, address, subnet="10.0.0.0/24", mask="255.255.255.0", gateway="-"):
    return {"Device": device, "Interface": "Vlan10", "Subnet": subnet,
            "IP address": address, "Subnet mask": mask, "Default gateway": gateway}


def make_pool():
    return {"Pool": "TEST", "Subnet": "10.0.0.0/24", "Default gateway": "10.0.0.1",
            "DNS server": "10.0.0.1", "Start IP": "10.0.0.50", "Maximum users": "100"}


class AddressTests(unittest.TestCase):
    def test_valid_addresses(self):
        rows = [make_row("R1", "10.0.0.1"), make_row("PC1", "10.0.0.2", gateway="10.0.0.1")]
        self.assertEqual(vn.check_addresses(rows), [])

    def test_duplicate_ip(self):
        rows = [make_row("R1", "10.0.0.1"), make_row("R2", "10.0.0.1")]
        self.assertIn("Duplicate IP 10.0.0.1", vn.check_addresses(rows)[0])

    def test_overlapping_subnets(self):
        rows = [make_row("R1", "10.0.0.1"),
                make_row("R2", "10.0.0.129", "10.0.0.128/25", "255.255.255.128")]
        self.assertEqual(vn.check_addresses(rows),
                         ["Overlapping subnets: 10.0.0.0/24 and 10.0.0.128/25"])

    def test_wrong_mask(self):
        errors = vn.check_addresses([make_row("R1", "10.0.0.1", mask="255.255.0.0")])
        self.assertIn("mask does not match", errors[0])

    def test_gateway_outside_subnet(self):
        errors = vn.check_addresses([make_row("PC1", "10.0.0.2", gateway="10.0.1.1")])
        self.assertIn("gateway 10.0.1.1 is outside", errors[0])

    def test_gateway_that_no_device_uses(self):
        errors = vn.check_addresses([make_row("PC1", "10.0.0.2", gateway="10.0.0.254")])
        self.assertIn("does not belong to another device", errors[0])


class DhcpTests(unittest.TestCase):
    rows = [make_row("R1", "10.0.0.1")]

    def test_valid_pool(self):
        self.assertEqual(vn.check_dhcp_pools([make_pool()], self.rows), [])

    def test_wrong_gateway(self):
        pool = make_pool()
        pool["Default gateway"] = "10.0.0.2"
        errors = vn.check_dhcp_pools([pool], self.rows)
        self.assertIn("no device has gateway", errors[0])

    def test_range_includes_static_address(self):
        pool = make_pool()
        pool["Start IP"] = "10.0.0.1"
        errors = vn.check_dhcp_pools([pool], self.rows)
        self.assertEqual(errors, ["TEST: lease range includes a static address"])

    def test_missing_relay(self):
        config = "interface Vlan10\n ip address 10.0.0.1 255.255.255.0\n"
        self.assertEqual(len(vn.check_relays({"R1": config}, [make_pool()])), 1)
        config += " ip helper-address 10.10.50.10\n"
        self.assertEqual(vn.check_relays({"R1": config}, [make_pool()]), [])


class ConfigTests(unittest.TestCase):
    def test_vlan_ranges(self):
        self.assertEqual(vn.expand_vlans("10,20-22"), {10, 20, 21, 22})

    def test_undefined_and_invalid_vlans(self):
        config = ("vlan 10\n name IT\ninterface FastEthernet0/1\n"
                  " switchport access vlan 20\ninterface FastEthernet0/2\n"
                  " switchport access vlan 5000\n")
        self.assertEqual(vn.check_vlans("SW1", vn.parse_config(config)[1]), [
            "SW1 interface FastEthernet0/1: VLAN 20 is not defined",
            "SW1 interface FastEthernet0/2: invalid VLAN 5000",
        ])

    def test_trunk_without_allowed_list(self):
        config = "interface FastEthernet0/1\n switchport mode trunk\n"
        errors = vn.check_vlans("SW1", vn.parse_config(config)[1])
        self.assertEqual(errors, ["SW1 interface FastEthernet0/1: trunk has no allowed VLAN list"])

    def test_address_different_from_plan(self):
        config = "hostname R1\ninterface Vlan10\n ip address 10.0.0.9 255.255.255.0\n"
        errors = vn.check_config("R1", config, [make_row("R1", "10.0.0.1")])
        self.assertEqual(errors, [
            "R1 Vlan10: plan has 10.0.0.1 255.255.255.0, "
            "configuration has 10.0.0.9 255.255.255.0",
        ])

    def test_undefined_acl(self):
        config = "hostname R1\ninterface Vlan10\n ip access-group MISSING in\n"
        errors = vn.check_config("R1", config, [])
        self.assertEqual(errors, ["R1 interface Vlan10: ACL MISSING is not defined"])

    def test_telnet_is_reported(self):
        config = ("hostname BR-R1\nline vty 0 4\n access-class 10 in\n"
                  " login local\n transport input telnet\n")
        errors = vn.check_config("BR-R1", config, [])
        self.assertIn("BR-R1: VTY lines are missing 'transport input ssh'", errors)
        self.assertIn("BR-R1: missing 'enable secret'", errors)


if __name__ == "__main__":
    unittest.main()
