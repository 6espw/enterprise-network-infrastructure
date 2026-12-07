# Connectivity tests

**Current status: 30 passed, 2 failed, 2 partial, 0 untested.** Tested in Cisco
Packet Tracer 9.0.1.0858 on 2026-11-29.

- **Failed:** T29 (NTP sync comes and goes) and T34 (the final recovery check
  found the NTP problem).
- **Partial:** T28 (wrong-password check on the guest network) and T30 (full
  Syslog message text).

Each test has one of these statuses:

- **Passed:** the actual result matched, and evidence was recorded.
- **Failed:** the result did not match. The notes explain what happened.
- **Partial:** some checks worked, but at least one was not confirmed.
- **Untested:** the test has not been run, or Packet Tracer does not support it.

Scripts ran most tests on the simulated devices and saved the real output in
`evidence/`. **Manual** means that the project owner did the check in Packet
Tracer and reported the result. There are no screenshots of the manual checks.
The scripts and Packet Tracer automation tool are not included in this project.

Replace names such as SALES-PC2 with the address that device received from DHCP.
Use `ipconfig` to find it. The first ping may time out while ARP runs, so repeat
it before recording a failure.

## Test matrix

| ID | Area | Steps | Expected result | Status | Evidence |
|---|---|---|---|---|---|
| T01 | DHCP | Run `ipconfig /renew` on every wired client. Check the IP settings on both laptops. | Each client gets an address from its own pool (.50 to .199), with the correct gateway and DNS server | Passed | [T01](../evidence/T01.txt) |
| T02 | Same VLAN | Ping SALES-PC2 from SALES-PC1 | Replies. The devices use different access switches. | Passed | [T02](../evidence/T02.txt) |
| T03 | Inter-VLAN routing | From IT-PC1, ping SALES-PC1 and 10.10.50.20 | Replies from both | Passed | [T03](../evidence/T03.txt) |
| T04 | HQ to branch | Ping BR-PC1 from IT-PC1 | Replies | Passed | [T04](../evidence/T04.txt) |
| T05 | Branch to HQ | Ping 10.10.50.20 from BR-PC1 | Replies | Passed | [T05](../evidence/T05.txt) |
| T06 | Internal DNS | On SALES-PC1 and BR-PC1, run `nslookup intranet.corp.example` | 10.10.50.20 | Passed | [T06](../evidence/T06.txt), [note 1](#notes) |
| T07 | Guest DNS | On GUEST-LAPTOP1, run `nslookup www.internet.example`, then `nslookup intranet.corp.example` | 198.51.100.10 for the first name. The second name is not found. | Passed | [T07](../evidence/T07.txt), [note 1](#notes) |
| T08 | Internal HTTP | Open `http://intranet.corp.example` on SALES-PC1, HR-PC1, CORP-LAPTOP1 and BR-PC1 | Intranet test page | Passed | [T08](../evidence/T08.txt) |
| T09 | External HTTP | Open `http://www.internet.example` on IT-PC1, SALES-PC1, CORP-LAPTOP1, GUEST-LAPTOP1 and BR-PC1 | Internet test page | Passed | [T09](../evidence/T09.txt) |
| T10 | NAT/PAT | Open the external page on two clients, then immediately run `show ip nat translations` and `show ip nat statistics` on HQ-EDGE-R1 | Both clients use 203.0.113.2 with different port mappings | Passed | [T10](../evidence/T10.txt) |
| T11 | No internal routes at the ISP | Run `show ip route` on ISP-R1 | No 10.x routes | Passed | [T11](../evidence/T11.txt) |
| T12 | OSPF neighbors | Run `show ip ospf neighbor` on HQ-EDGE-R1, HQ-CORE-SW1 and BR-R1 | All neighbors are FULL. HQ-EDGE-R1 has 2 and the others have 1. | Passed | [T12](../evidence/T12.txt) |
| T13 | OSPF routes | Run `show ip route` on HQ-CORE-SW1 and BR-R1 | Each shows the other site's networks and an O*E2 default route | Passed | [T13](../evidence/T13.txt) |
| T14 | Passive interfaces | Run `show ip protocols` on the three OSPF devices | Only the links between company routers are not passive | Passed | [T14](../evidence/T14.txt) |
| T15 | VLANs | Run `show vlan brief` on all four switches | VLANs and access ports match the plan | Passed | [T15](../evidence/T15.txt) |
| T16 | Trunks | Run `show interfaces trunk` on all four switches | Native VLAN is 999 and the allowed VLAN lists match the plan | Passed | [T16](../evidence/T16.txt) |
| T17 | EtherChannel | Run `show etherchannel summary` on the three HQ switches | Each bundle is (SU), uses LACP, and has both ports marked (P) | Passed | [T17](../evidence/T17.txt) |
| T18 | EtherChannel failure | Run scenario F02 | The bundle stays up with one member and traffic continues | Passed | [F02](../evidence/F02.txt), [note 2](#notes) |
| T19 | STP | Run `show spanning-tree vlan 40` on the three HQ switches. Then run `show spanning-tree vlan 50` on the core and `show spanning-tree vlan 110` on BR-SW1. | Core is root for VLANs 40 and 50. HQ-ACC-SW1 is the backup root for VLAN 40, and F0/22 on HQ-ACC-SW2 is blocked. BR-SW1 is root for VLAN 110. | Passed | [T19](../evidence/T19.txt) |
| T20 | Backup path | Shut down Port-channel1 on the core. Wait for STP, then ping 10.10.50.20 from SALES-PC1. Afterwards, run `no shutdown` on the bundle. | Traffic uses F0/22. Both bundles return to normal and F0/22 on HQ-ACC-SW2 is blocked again. | Passed | [T20](../evidence/T20.txt) |
| T21 | HR and Finance protection | From SALES-PC1, IT-PC1, CORP-LAPTOP1, GUEST-LAPTOP1 and BR-PC1, ping HR-PC1 and FIN-PC1. Also ping FIN-PC1 from HR-PC1, and HR-PC1 from FIN-PC1. | All blocked | Passed | [T21](../evidence/T21.txt) |
| T22 | Permitted and denied traffic | From SALES-PC1, open the intranet, then ping BR-PC1 and IT-PC1. Run `show access-lists` on the core before and after. | The intranet opens and both pings are blocked. The matching rule counters increase if the model supports counters. | Passed | [T22](../evidence/T22.txt) |
| T23 | SSH from IT | On IT-PC1, run `ssh -l netadmin <address>` for all six SSH addresses, then run `enable` | Login and `enable` work on all six devices | Passed | Manual, [note 3](#notes) |
| T24 | SSH from other users | Try SSH to 10.10.99.1 from SALES-PC1, CORP-LAPTOP1 and GUEST-LAPTOP1. Try 10.20.99.1 and 10.20.99.11 from BR-PC1. | All blocked | Passed | [T24](../evidence/T24.txt) |
| T25 | Gateway and public address SSH | From SALES-PC1, try SSH to 10.10.40.1 and 203.0.113.2. From GUEST-LAPTOP1, try 10.10.70.1 and 203.0.113.2. | All blocked | Passed | [T25](../evidence/T25.txt) |
| T26 | Telnet | On IT-PC1, run `telnet 10.10.99.1` | Blocked | Passed | [T26](../evidence/T26.txt), [note 4](#notes) |
| T27 | Guest isolation | From GUEST-LAPTOP1, ping 10.10.50.10, 10.10.50.20, 10.10.10.1, 10.10.99.1 and BR-PC1. Open `http://10.10.50.20`. | All blocked, while T09 still works | Passed | [T27](../evidence/T27.txt) |
| T28 | Wi-Fi security | Check the security settings on both access points. Try each SSID with the wrong password, then the correct one. | WPA2-PSK is used. The wrong password fails. The correct one connects to VLAN 60 or 70. | Partial | Manual, [note 5](#notes) |
| T29 | NTP | Run `show ntp status` and `show ntp associations` on each company device | Clock is synchronized with 10.10.50.10, if supported | Failed | [T29](../evidence/T29.txt), [observation](../evidence/T29-observation.txt), [note 6](#notes) |
| T30 | Syslog | Create a link event, such as scenario F01, and check the Syslog page on HQ-SRV-INFRA | The event appears with the correct time, if supported | Partial | Manual, [note 7](#notes) |
| T31 | Port security | On HQ-ACC-SW2, confirm that F0/2 has learned SALES-PC2. Move SALES-PC1 to that port, try a ping, and run `show port-security interface f0/2`. Return both cables. | Traffic is blocked, the violation count increases and the port stays up. Both PCs work again after the cables are returned. | Passed | [T31](../evidence/T31.txt) |
| T32 | Unused ports | Run `show ip interface brief` on all four switches | All unused ports are administratively down | Passed | [T32](../evidence/T32.txt) |
| T33 | Outside access | On ISP-R1, ping 203.0.113.2. On EXT-SRV, run `ssh -l netadmin 203.0.113.2`. | Both blocked | Passed | [T33](../evidence/T33.txt) |
| T34 | Recovery | After each failure scenario, repeat its recovery check | Every scenario returns to normal | Failed | [T34](../evidence/T34.txt), [note 8](#notes) |

## Notes

1. **T06 and T07:** `nslookup` returned no output through the automation tool, so
   known names were tested with a ping by name. This also uses DNS. An unknown
   name gives a blank ping result, so T07 uses the web browser, which returned
   `host_not_found`. The first version of T07 expected ping to show an error
   and failed. The check was corrected and run again.
2. **T18:** Scenario F02 covers this test. A 50-packet ping was still running when
   F0/1 was down. All 50 replies arrived.
3. **T23:** Login and `enable` worked on all six devices.
4. **T26:** With the normal ACL, Telnet from IT-PC1 timed out. A temporary rule
   then allowed it through the ACL. The connection opened, but HQ-CORE-SW1 closed
   it with no login prompt. The rule recorded matching traffic, and
   `access-class 10` allows the IT network. This points to the SSH-only VTY
   setting. The temporary rule was removed and checked.
5. **T28:** The automation tool showed WPA2-PSK on both access points and both
   connected laptops. The manual check showed that CORP-WIFI rejected a wrong
   password, and that both networks accepted the correct one. CORP-LAPTOP1 got
   10.10.60.50, and GUEST-LAPTOP1 got 10.10.70.50. **GUEST-WIFI was not confirmed
   to reject a wrong password.**
6. **T29:** All six devices were synchronized when this test first ran, so T29.txt
   says "Passed". Later, with no fault active, devices lost and regained
   synchronization. The reach values fell to 0, so NTP replies were being missed.
   HQ-ACC-SW1 could still ping the server, all six clocks showed the same time,
   and the two synchronized devices had an offset of 0. Removing and re-adding
   the NTP server line on HQ-ACC-SW1 did not prove a fix, because other devices
   recovered with no changes. **The final status is Failed.** A later
   [investigation](../evidence/T29-investigation.txt) found that:
   - Replies were missed with no automation session open, when HQ-CORE-SW1 was the
     only client, and after Packet Tracer restarted. The restart check used an
     older copy of the lab with matching running configurations.
   - Pings from HQ-CORE-SW1 worked while it missed NTP replies. It also missed
     replies when HQ-EDGE-R1 was the time source instead of the server.
   - Two separate 2911 routers, with default clocks and no connection to the lab,
     also missed several replies in a row. The test ended before it could show a
     full loss of synchronization. Another separate pair missed only one poll in
     about seven minutes. A 3560 pair missed only one, its first, in about six.

   So the lab's design is not needed to cause missed replies in this Packet Tracer
   installation. The cause inside Packet Tracer is unknown. Other installations
   were not tested, and the lab could still make the problem worse.
7. **T30:** HQ-ACC-SW1 F0/4 was turned off and on again. The switch log showed the
   events at 01:59:38 and 01:59:44 lab time. In the manual check, the Syslog
   server showed messages from 10.10.99.11 at the same times. **Some text appeared
   as "...", so the full messages were not confirmed on the server.**
8. **T34:** All nine scenarios passed their own recovery checks. The final check
   on the reopened network confirmed that the devices, cables, labels,
   EtherChannel, STP and unused ports were normal. It failed because HQ-EDGE-R1,
   HQ-CORE-SW1, HQ-ACC-SW1 and HQ-ACC-SW2 were not synchronized with NTP. An
   earlier check also failed because of NTP.

**Saved file:** A copy with the same SHA-256 hash as the baseline was reopened.
All 22 devices, 22 cables and 46 labels were there. Both laptops were connected
to the correct WPA2 access points, and all 10 clients had addresses in the
correct networks. All seven running configurations were the same as the exports.
The project owner also checked the Greek labels and colors. The main file was
then replaced with the baseline, so both have the same hash. See the
[reopening check](../evidence/reopen-check.txt). **The main file itself was not
opened after this, but it is identical to the copy that was checked.**

**Final regression check:** T26, F02, F04 and F09 were run on the reopened copy.
F02 was corrected and run again. Every scenario run repeated T01, T08 and T12 in
its recovery check. T09, T21, T27 and T34 were also run. Other tests keep their
earlier results. At the end, all seven running configurations still matched the
exports.

## Offline checks

These checks read the configuration files. They do not test a running network.

| Check | Command | Result |
|---|---|---|
| Configuration files match the plan | `python scripts/validate_network.py` | Passed: 23 addresses, 7 DHCP pools, 7 configurations, 0 errors |
| Exported running configurations match the plan | `python scripts/validate_network.py exported-configs` | Passed: 0 errors in 7 configurations |
| Validator unit tests | `python -m unittest discover -s tests -v` | Passed: 16 of 16 |

These checks were last run on 2026-11-29. Run the commands again
after making changes.
