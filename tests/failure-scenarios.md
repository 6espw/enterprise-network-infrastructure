# Failure scenarios

**Current status:** F01–F08 caused the expected problem. F09 did not work as
designed. All nine scenarios passed their recovery checks. They were run in
Packet Tracer 9.0.1.0858 on 2026-11-29. The symptoms and impacts below are what
the design predicts. The table at the end has the actual results.

Before each scenario, check that the network works and save the main `.pkt`
file. Enter fault and fix commands in configuration mode. Do not run
`write memory` while a fault is active. After each fix, run the recovery check
and repeat T01, T08 and T12. Then record the actual result in the table at the
end.

## F01: Disconnected access link

- **Cause the fault:** Remove the cable between SALES-PC1 and HQ-ACC-SW1 F0/4.
- **Symptom:** SALES-PC1 has no network connection.
- **Expected impact:** Only SALES-PC1 is affected.
- **Diagnose:** Run `show interfaces f0/4` and `show interfaces status` on
  HQ-ACC-SW1.
- **Root cause:** The physical link is down.
- **Fix:** Reconnect the same PC to F0/4 with a straight-through cable.
- **Recovery check:** F0/4 is connected. SALES-PC1 can renew its address and open
  the intranet.

## F02: Failed EtherChannel member

- **Cause the fault:** On HQ-CORE-SW1, run `interface f0/1`, then `shutdown`.
- **Symptom:** One member is down, but users should stay connected.
- **Expected impact:** Po1 loses some capacity and redundancy. A few packets may
  be lost. Traffic should not move to the F0/22 backup link.
- **Diagnose:** Run `show etherchannel summary`, `show interfaces port-channel 1`
  and `show spanning-tree vlan 40` on HQ-CORE-SW1 and HQ-ACC-SW1. Start a longer
  ping from SALES-PC1 before the fault with `ping -n 50 10.10.50.20`.
- **Root cause:** Core port F0/1 is administratively down.
- **Fix:** Run `interface f0/1`, then `no shutdown`.
- **Recovery check:** Both Po1 members show (P), and T17 and T19 pass.

## F03: Incorrect access VLAN

- **Cause the fault:** On HQ-ACC-SW2, run `interface f0/2`, then
  `switchport access vlan 30`. Run `ipconfig /renew` on SALES-PC2.
- **Symptom:** SALES-PC2 gets a Finance address (10.10.30.x).
- **Expected impact:** SALES-PC2 can reach Finance devices directly, so this is
  also a security problem. The Layer 3 ACL cannot block traffic within a VLAN.
- **Diagnose:** Run `ipconfig` on the PC. On the switch, run `show vlan brief`,
  `show interfaces f0/2 switchport` and `show port-security interface f0/2`. If
  SALES-PC2 does not get an address, check for a port security violation.
- **Root cause:** F0/2 is in VLAN 30 instead of VLAN 40.
- **Fix:** Run `interface f0/2`, then `switchport access vlan 40`. Renew the PC's
  address.
- **Recovery check:** SALES-PC2 gets a 10.10.40.x address, T02 passes, and
  SALES-PC2 cannot ping FIN-PC1.

## F04: Incorrect trunk configuration

- **Cause the fault:** On BR-SW1, run `interface g0/1`, then
  `switchport trunk allowed vlan 199`.
- **Symptom:** Branch PCs cannot reach their gateway or renew their addresses.
  IT can still use SSH to BR-SW1.
- **Expected impact:** Branch users lose access to HQ and the internet. VLAN 199
  still works.
- **Diagnose:** Run `show interfaces trunk` and `show vlan brief` on BR-SW1. On
  BR-R1, run `show ip interface brief`. The router subinterface may still be up,
  so this output alone does not show that the trunk is correct.
- **Root cause:** VLAN 110 is missing from the trunk's allowed list.
- **Fix:** Run `interface g0/1`, then `switchport trunk allowed vlan 110,199`.
- **Recovery check:** Both VLANs are allowed, and BR-PC1 can renew its address
  and open the intranet.

This scenario uses the branch because it has only one trunk. At HQ, removing a
VLAN from one bundle may not cause an outage because the backup link can still
carry that VLAN.

## F05: DHCP failure

- **Cause the fault:** On HQ-CORE-SW1, run `interface vlan 40`, then
  `no ip helper-address 10.10.50.10`. Run `ipconfig /release`, then
  `ipconfig /renew` on SALES-PC1.
- **Symptom:** SALES-PC1 does not get a valid address. It may use 169.254.x.x.
- **Expected impact:** Sales clients cannot get new addresses. Clients with a
  current address can keep using it. Other VLANs are not affected.
- **Diagnose:** Run `ipconfig /all` on the PC and
  `show running-config` on the core, then check the Vlan40 section. Check that a
  client in another VLAN can renew its address, which shows that the server is
  working.
- **Root cause:** The relay is missing from Vlan40.
- **Fix:** Run `interface vlan 40`, then `ip helper-address 10.10.50.10`.
- **Recovery check:** SALES-PC1 gets a 10.10.40.x address, gateway 10.10.40.1 and
  DNS server 10.10.50.10.

## F06: Incorrect default gateway

- **Cause the fault:** Run `ipconfig` on SALES-PC1 and note its settings. Change
  it to a static configuration with the same address and mask, but use
  10.10.40.254 as the gateway.
- **Symptom:** SALES-PC1 can ping SALES-PC2 but cannot open the intranet or the
  internet.
- **Expected impact:** SALES-PC1 can communicate only within its VLAN.
- **Diagnose:** Run `ipconfig /all` and `arp -a`. Then ping SALES-PC2,
  10.10.40.254 and 10.10.50.20.
- **Root cause:** No device uses 10.10.40.254, so the PC has no working gateway.
- **Fix:** Set SALES-PC1 back to DHCP.
- **Recovery check:** The gateway is 10.10.40.1, and T02 and T08 pass.

## F07: OSPF adjacency failure

- **Cause the fault:** On HQ-EDGE-R1, run `router ospf 1`, then
  `passive-interface GigabitEthernet0/2`. Wait at least 40 seconds for the dead
  timer on BR-R1.
- **Symptom:** The branch cannot reach HQ or the internet, although the WAN link
  is still up.
- **Expected impact:** BR-R1 loses its HQ and default routes. HQ loses its branch
  routes. HQ users can still use the internet.
- **Diagnose:** On both routers, run `show ip ospf neighbor`,
  `show ip protocols`, `show ip route` and `show ip interface brief`. Ping
  10.255.0.5 from BR-R1. This should work because the link is up.
- **Root cause:** G0/2 is passive, so HQ-EDGE-R1 does not exchange OSPF hellos
  with BR-R1.
- **Fix:** Run `router ospf 1`, then
  `no passive-interface GigabitEthernet0/2`.
- **Recovery check:** The neighbor is FULL, and T04, T05, T12 and T13 pass.

## F08: ACL blocks legitimate traffic

- **Cause the fault:** On HQ-CORE-SW1, run
  `ip access-list extended EMPLOYEE-IN`, then
  `5 deny tcp any host 10.10.50.20 eq 80`. Open the intranet on SALES-PC1.
- **Symptom:** The intranet does not open, but DNS works and the server responds
  to ping.
- **Expected impact:** HR, Finance, Sales and corporate Wi-Fi lose the intranet.
  IT and branch users use different ACLs, so they can still open it.
- **Diagnose:** Test DNS, ping and HTTP separately. Run
  `show access-lists EMPLOYEE-IN` and `show ip interface vlan 40` on the core.
  Compare the result with IT-PC1.
- **Root cause:** The new deny rule comes before the rule that allows HTTP.
- **Fix:** Run `ip access-list extended EMPLOYEE-IN`, then `no 5`.
- **Recovery check:** Rule 5 is gone, and T08 and T21 pass.

If Packet Tracer does not support sequence numbers, record that. Do not add the
rule without a number. It would go after `permit ip any any` and would not cause
the fault.

## F09: Duplicate IP address

- **Cause the fault:** Run `ipconfig` on SALES-PC1 and note its address. Set
  SALES-PC2 to static with the same address, mask 255.255.255.0, gateway
  10.10.40.1 and DNS server 10.10.50.10. If Packet Tracer rejects the address,
  save the message and mark the scenario as not reproducible in this version.
- **Symptom:** A warning may appear, or one or both PCs may have unreliable
  connections.
- **Expected impact:** Both Sales PCs may be affected, depending on which MAC
  address other devices have learned.
- **Diagnose:** Run `ipconfig /all` on both PCs. From each PC, ping 10.10.40.1.
  On the core, run `show ip arp` after each ping and compare the MAC address for
  the shared IP. Run `show mac address-table` on the access switches to find the
  ports.
- **Root cause:** SALES-PC2 uses the address leased to SALES-PC1.
- **Fix:** Set SALES-PC2 back to DHCP, then run `ipconfig /renew`. If the core
  still shows the wrong MAC address, run `clear arp-cache` if it is supported.
- **Recovery check:** Each PC has its own address, and T02 and T08 pass.

## Results

| ID | Actual symptom | Fault status | Recovery status | Evidence |
|---|---|---|---|---|
| F01 | F0/4 was down. SALES-PC1 could not open the intranet, but SALES-PC2 could. | Passed | Passed | [F01](../evidence/F01.txt) |
| F02 | Po1 stayed up with one member. All 50 replies to a ping running during the fault arrived, and F0/22 stayed blocked. | Passed | Passed | [F02](../evidence/F02.txt) |
| F03 | SALES-PC2 got 10.10.30.51 and could ping FIN-PC1. | Passed | Passed | [F03](../evidence/F03.txt) |
| F04 | BR-PC1 could not reach its gateway or renew its address. IT-PC1 could still ping BR-SW1 and log in with SSH, so VLAN 199 worked. | Passed | Passed | [F04](../evidence/F04.txt) |
| F05 | SALES-PC1 could not get an address (0.0.0.0). HR-PC1 could still renew its address. | Passed | Passed | [F05](../evidence/F05.txt) |
| F06 | SALES-PC1 could ping SALES-PC2, but could not open the intranet or internet. | Passed | Passed | [F06](../evidence/F06.txt) |
| F07 | BR-R1 lost its OSPF neighbor and routes, but could still ping across the WAN. BR-PC1 could not open the intranet. HQ internet access still worked. | Passed | Passed | [F07](../evidence/F07.txt) |
| F08 | SALES-PC1 could not open the intranet, but DNS and ping worked. IT-PC1 could still open it. Packet Tracer accepted rule number 5. | Passed | Passed | [F08](../evidence/F08.txt) |
| F09 | **Not reproduced as designed.** See the notes. | Failed | Passed | [Final run](../evidence/F09.txt), [earlier run](../evidence/F09-earlier-run.txt) |

**Notes**

- **F09:** This failed in all three runs.
  - **First two runs:** SALES-PC2 was set to SALES-PC1's address (10.10.40.50),
    but still showed 10.10.40.51. The core's ARP table listed SALES-PC2's MAC
    address for 10.10.40.50, and SALES-PC1 could not ping its gateway. This looked
    like a conflict, but the PCs never showed the same address at the same time.
    The earlier run linked in the table is the second run.
  - **Final run:** SALES-PC2's switch port was off when the address was set.
    SALES-PC2 then showed 10.10.40.50, but went back to 10.10.40.51 after the port
    was turned on. Both PCs could ping the gateway, and the core's MAC address
    for 10.10.40.50 did not change.
  - **Conclusion:** The cause could be how the automation tool sets a static
    address, or Packet Tracer itself. Setting the address by hand in Packet Tracer
    was not tested. **This does not prove a Packet Tracer limitation.**
- **F02:** The first two runs failed one recovery check because the test script
  also counted EtherChannel output from the fault. The network had recovered.
  Later, the long ping stopped after 3 packets because of a time limit, so the
  new check failed. The method was corrected so that the ping and link change ran
  at the same time. F02 then passed.
- **F03:** In the first run, the first DHCP request failed and the address arrived
  after it was checked. The script now tries up to four times. F03 then passed.
- **F09 script:** The first run also read the MAC address incorrectly because two
  ARP table columns ran together. This was corrected before the second run.
- After each scenario, T01, T08 and T12 were repeated. Two final checks also
  found NTP problems. See T29 and T34 in
  [connectivity-tests.md](connectivity-tests.md#notes).
