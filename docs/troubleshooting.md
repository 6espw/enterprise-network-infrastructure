# Troubleshooting

## Method

1. Find out who is affected: one device, one VLAN, one site or everyone.
2. Check the physical link, then the VLAN and trunk.
3. Check the client's address, mask, gateway and DNS server.
4. Ping the gateway if the policy allows it, then check the routes.
5. Check that routes exist in both directions.
6. Test the service by IP address, then by name. This separates connection
   problems from DNS problems.
7. Compare the traffic with the security policy and ACL counters.
8. Change one thing at a time, then test again.

A failed ping does not always mean the network is broken because some pings are
blocked on purpose. Guests, for example, cannot ping their gateway. Check
[security-policy.md](security-policy.md) first.

## Where to start

| Symptom | Check first | Useful commands |
|---|---|---|
| One wired user is offline | Cable, port, VLAN and port security | `show interfaces status`, `show vlan brief`, `show port-security interface <port>` |
| One VLAN is offline | SVI, trunk and STP | `show ip interface brief`, `show interfaces trunk`, `show spanning-tree vlan <id>` |
| Client has a 169.254.x.x address | VLAN, relay, DHCP pool and path to the server | `ipconfig /all`, `show running-config` |
| Client can reach only its own VLAN | Default gateway and ACL | `ipconfig`, `arp -a`, `show access-lists` |
| Names do not work, but IP addresses do | DNS setting and record | `ipconfig /all`, `nslookup <name>` |
| Branch cannot reach HQ | WAN link and OSPF | `show ip ospf neighbor`, `show ip route`, `show ip protocols` |
| Internal access works, but the internet does not | Default route, NAT and OUTSIDE-IN | `show ip route`, `show ip nat translations`, `show ip nat statistics`, `show access-lists` |
| EtherChannel does not form | Matching mode, speed, duplex and trunk settings | `show etherchannel summary`, `show interfaces trunk` |
| IT cannot use SSH | Address, route, ACLs, RSA key and VTY settings | `show ip ssh`, `show access-lists`, `show running-config` |

## Problems found in this lab

| Problem | What the evidence showed | Result |
|---|---|---|
| LACP bundles did not form after trunk changes | VLAN 1 was suspected first, but a fair test showed that every allowed VLAN list worked | Fixed by shutting down the ports on both ends, then turning them on |
| Devices would not synchronize with NTP at first | Their clocks started in 1993 | Synchronized after the clocks were set close to the server's time |
| NTP synchronization came and went later | Reach values fell to 0, but the clocks matched and HQ-ACC-SW1 could ping the server | **Not solved.** Two routers outside the lab also missed replies. The cause inside Packet Tracer is unknown. See [the evidence](../evidence/T29-investigation.txt). |
| SALES-PC2 did not get an address right after its VLAN changed (F03) | The first DHCP request failed, then an address arrived | The request was repeated |

## BPDU Guard

If BPDU Guard disables a port, it appears as `err-disabled`. Remove the switch
connected to that port, then run `shutdown` and `no shutdown` on the interface.

## Practice faults

[failure-scenarios.md](../tests/failure-scenarios.md) has nine practice faults,
with steps to create, diagnose and fix each one, and the actual results. F09 did
not work as designed.
