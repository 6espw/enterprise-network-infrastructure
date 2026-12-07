# Enterprise Network Infrastructure

A network design for a fictional medium-sized company with a headquarters and
one branch office, built and tested in Cisco Packet Tracer.

> **Status: built and tested in Packet Tracer 9.0.1.0858, with known issues.**
> Of 34 connectivity tests, 30 passed, 2 failed and 2 are partly confirmed. Eight
> of nine failure scenarios caused the expected problem, and all nine passed
> their recovery checks. **NTP synchronization is not reliable.** See
> [Results](#results).

![Packet Tracer topology with Greek labels](screenshots/topology.png)

Screenshot from Packet Tracer, taken after the final tests. It shows both
laptops on Wi-Fi. Labels are in Greek, and device names are in English.

## Objectives

- Separate departments, servers, guests and device management.
- Connect HQ, the branch and a simulated internet.
- Give users only the access they need.
- Keep the network working if one HQ switch-to-switch link fails.
- Practice testing and troubleshooting with a repeatable process.

## Architecture

```mermaid
flowchart TB
    EXT["EXT-SRV<br/>198.51.100.10"] --- ISP["ISP-R1"]
    ISP ---|"203.0.113.0/30"| EDGE["HQ-EDGE-R1<br/>NAT, OSPF"]

    subgraph HQ["Headquarters: 10.10.0.0/16"]
        EDGE ---|"10.255.0.0/30"| CORE["HQ-CORE-SW1<br/>SVIs, ACLs, STP root"]
        CORE --- INFRA["HQ-SRV-INFRA<br/>DHCP, DNS, NTP, Syslog"]
        CORE --- WEB["HQ-SRV-WEB<br/>Intranet"]
        CORE ===|"Po1: 2 links"| ACC1["HQ-ACC-SW1"]
        CORE ===|"Po2: 2 links"| ACC2["HQ-ACC-SW2"]
        ACC1 -.-|"backup link"| ACC2
        ACC1 --- U1["IT-PC1, IT-PC2<br/>HR-PC1, SALES-PC1"]
        ACC1 --- AP1["HQ-AP-CORP"]
        AP1 -.-|"Wi-Fi"| L1["CORP-LAPTOP1"]
        ACC2 --- U2["FIN-PC1, SALES-PC2"]
        ACC2 --- AP2["HQ-AP-GUEST"]
        AP2 -.-|"Wi-Fi"| L2["GUEST-LAPTOP1"]
    end

    EDGE ---|"Private WAN<br/>10.255.0.4/30"| BR["BR-R1<br/>Router-on-a-stick"]

    subgraph BRANCH["Branch: 10.20.0.0/16"]
        BR ---|"Trunk"| BSW["BR-SW1"]
        BSW --- U3["BR-PC1, BR-PC2"]
    end
```

This diagram is a simplified view of the topology.
The design has 22 devices. See the
[full inventory](docs/network-design.md#device-inventory).

## Technologies

| Area | Design |
|---|---|
| Switching | VLANs, 802.1Q trunks, LACP EtherChannel, Rapid PVST+ |
| Port protection | Port security, PortFast, BPDU Guard, unused ports shut down |
| Routing | SVIs, router-on-a-stick, single-area OSPF, shared default route |
| Internet | Static default route, PAT, inbound ACL |
| Services | Central DHCP with relay, DNS, HTTP, NTP, Syslog |
| Security | Extended ACLs, SSHv2, local accounts, separate management VLANs |
| Wi-Fi | Separate WPA2-PSK networks for employees and guests |

[network-design.md](docs/network-design.md) explains why each one was chosen.

## Addressing and VLANs

| VLAN | Purpose | Subnet |
|---|---|---|
| 10 | IT | 10.10.10.0/24 |
| 20 | HR | 10.10.20.0/24 |
| 30 | Finance | 10.10.30.0/24 |
| 40 | Sales | 10.10.40.0/24 |
| 50 | Servers | 10.10.50.0/27 |
| 60 | Corporate Wi-Fi | 10.10.60.0/24 |
| 70 | Guest Wi-Fi | 10.10.70.0/24 |
| 99 | HQ management | 10.10.99.0/27 |
| 110 | Branch employees | 10.20.10.0/24 |
| 199 | Branch management | 10.20.99.0/27 |

VLAN 998 is for unused ports. VLAN 999 is the native VLAN. Neither has an IP
network. The company router links use 10.255.0.0/30 and 10.255.0.4/30.

## Open the lab

1. Install Cisco Packet Tracer 9.0.1 or newer from Cisco Networking Academy.
2. Open `topology/enterprise-network.pkt` with **File > Open**. Keep
   `enterprise-network-baseline.pkt` as an unchanged backup. The two files are
   identical. A third identical copy passed the
   [reopening check](evidence/reopen-check.txt).
3. Wait for the links, OSPF and Wi-Fi to come up before testing. Do not save
   test changes to either file.

To build it yourself, follow the [build guide](docs/build-guide.md). Then run the
[connectivity tests](tests/connectivity-tests.md) and
[failure scenarios](tests/failure-scenarios.md).

## Check the configuration files

You need Python 3.9 or newer. No other packages are required. Run these commands
from the project folder:

```powershell
python scripts/validate_network.py
python scripts/validate_network.py exported-configs
python -m unittest discover -s tests -v
```

The validator compares the configurations with the tables in
[ip-addressing.md](docs/ip-addressing.md). It is a small checker for this
project, not a full Cisco configuration parser. It does not check ACL behavior
or live connectivity.

## Verification commands

| Area | Commands |
|---|---|
| Routing | `show ip route`, `show ip ospf neighbor`, `show ip protocols` |
| VLANs and trunks | `show vlan brief`, `show interfaces trunk` |
| EtherChannel and STP | `show etherchannel summary`, `show spanning-tree` |
| ACLs and NAT | `show access-lists`, `show ip nat translations` |
| SSH and port security | `show ip ssh`, `show port-security` |
| Time and logs | `show ntp status`, `show logging` |

## Results

| Check | Actual result |
|---|---|
| Configuration validator | Passed: 0 errors in both `configs/` and `exported-configs/` |
| Validator unit tests | Passed: 16 of 16 |
| Packet Tracer connectivity tests | 30 passed, 2 failed, 2 partial |
| Failure scenarios: expected problem | 8 of 9 (F09 did not work as designed) |
| Failure scenarios: recovery checks | 9 of 9 passed |

The first two checks are offline. They do not show that the network works. Real
command output is in [evidence/](evidence/).

**Open issues:**

- **NTP (T29, failed):** devices lose and regain synchronization with no fault
  active. Missed replies also happened between two routers that were not
  connected to the lab, so the lab's design is not needed to cause them. The
  cause inside Packet Tracer is unknown. See the
  [evidence](evidence/T29-investigation.txt). This also made the final
  recovery check (T34) fail.
- **Guest Wi-Fi (T28, partial):** a wrong password was not confirmed to be
  rejected.
- **Syslog (T30, partial):** messages reached the server from the right switch
  at the right times, but their full text was not confirmed.
- **Duplicate IP (F09):** none of the three runs created a confirmed conflict.
  The cause could be the automation tool or Packet Tracer.
- **Evidence:** the manual SSH, Wi-Fi password and Syslog server checks have no
  screenshots.

## Security

The main rules are:

- Only IT can use SSH to manage the company routers and switches.
- Other networks cannot connect to HR or Finance, including IT.
- Employees can use DNS, the intranet and the internet.
- Guests can use DHCP, external DNS and the internet, but cannot reach other
  internal networks.

[security-policy.md](docs/security-policy.md) has the full policy matrix and the
ACL locations. All passwords in this project are public, lab-only examples.
**Never use them on real equipment.**

## Troubleshooting example

In scenario F07, HQ's WAN interface was made passive in OSPF. BR-R1 lost its OSPF
neighbor and routes, and BR-PC1 could not open the intranet. BR-R1 could still
ping 10.255.0.5, so the link was working and the problem was with OSPF. Making
the interface active again restored the neighbor, routes and branch connection.

See the [command output](evidence/F07.txt) and the
[troubleshooting guide](docs/troubleshooting.md).

## Known limitations

- NTP synchronization is not reliable in this lab, so log times may be wrong if
  device clocks drift.
- Packet Tracer is a simulator. These results do not prove that the network would
  work the same way on real equipment.
- The core switch, edge router, WAN link and ISP link have no backup.
- The WAN is not encrypted, and the ACLs are stateless.
- Server traffic is not restricted by an inbound ACL.
- Wi-Fi uses shared passwords, and guests are not isolated from each other on
  the same Wi-Fi network.

See [all known limitations](docs/network-design.md#known-limitations).

## Project files

```text
configs/routers/    Router configurations
configs/switches/   Switch configurations
docs/               Design, reference, build and Q&A guides
scripts/            Configuration validator
topology/           Packet Tracer file and baseline copy
exported-configs/   Running configurations from the simulated devices
evidence/           Real test output
screenshots/        Topology image
tests/              Unit tests, connectivity tests and failure scenarios
```

More guides: [VLAN plan](docs/vlan-plan.md),
[port mapping](docs/port-mapping.md), [network services](docs/services.md) and
[design questions and answers](docs/design-qa.md).

## How the tests were run

Most connectivity tests and failure scenarios were run by scripts that
configured and tested the simulated network through a third-party Packet Tracer
automation tool. These automation files are not included. The remaining checks
were done by hand in Packet Tracer. Results from scripts and manual checks are
labeled separately in the test results.

## License

The original project material in this repository is released under the
[MIT License](LICENSE). Cisco, Cisco IOS and Packet Tracer are trademarks of
Cisco Systems, Inc. Third-party software, trademarks and tools remain the
property of their respective owners and are not covered by this license.
