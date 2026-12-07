# Network design

The fictional company has a headquarters (HQ) and one branch office. A private
Ethernet WAN link connects them. The branch has no internet connection of its
own, so its internet traffic goes through HQ. This keeps NAT and the internet
filter on one router.

## Device inventory

| Device | Packet Tracer model | Role |
|---|---|---|
| HQ-EDGE-R1 | 2911 | Internet edge, NAT, OSPF |
| HQ-CORE-SW1 | 3560-24PS | HQ gateways, inter-VLAN routing, ACLs, STP root |
| HQ-ACC-SW1, HQ-ACC-SW2 | 2960-24TT | HQ access switches |
| BR-R1 | 2911 | Branch gateway and OSPF |
| BR-SW1 | 2960-24TT | Branch access switch |
| ISP-R1 | 2911 | Simulated ISP |
| HQ-AP-CORP, HQ-AP-GUEST | AccessPoint-PT | One wireless network each |
| HQ-SRV-INFRA, HQ-SRV-WEB, EXT-SRV | Server-PT | Network services and web servers |
| IT-PC1, IT-PC2, HR-PC1, FIN-PC1, SALES-PC1, SALES-PC2, BR-PC1, BR-PC2 | PC-PT | Wired users |
| CORP-LAPTOP1, GUEST-LAPTOP1 | Laptop-PT with WPC300N | Wireless users |

That makes 7 routers and switches, 2 access points, 3 servers and 10 user
devices: 22 in total.

## Technologies and why they were chosen

**VLANs and trunks.** VLANs separate departments that share the same switches.
Trunks carry several VLANs between switches and use 802.1Q tags to tell them
apart. Each trunk has an explicit list of allowed VLANs. Native VLAN 999 is not
on that list and has no users, so stray untagged traffic has nowhere to go.

**Inter-VLAN routing.** At HQ, the multilayer switch routes between VLANs using
SVIs, so local traffic does not have to go through the edge router. The branch
has only two VLANs, so one router link with two subinterfaces
(router-on-a-stick) is enough.

**EtherChannel (LACP).** Two links connect the core to each access switch. LACP
bundles them into one logical link. If one link fails, the other keeps working.
Each flow normally uses one member link, so a single connection does not get
double the speed.

**Rapid PVST+.** A backup link between the two access switches creates a loop,
which spanning tree blocks. The core is the root bridge (priority 4096) because
it is also the default gateway. HQ-ACC-SW1 is the backup root (8192). The
expected blocked port is F0/22 on HQ-ACC-SW2.

The backup link is a FastEthernet link on purpose. With standard Cisco costs,
the normal path (a two-link FastEthernet bundle) costs 12, or 19 after one
member fails. The backup path costs 31 (19 + 12), so losing one member should
not move traffic to it. A Gigabit backup link would cost 16 (4 + 12). That is
less than 19, so traffic would move. Check the costs Packet Tracer uses with
`show spanning-tree`.

The HQ trunks all allow the same VLANs because the backup link must be able to
carry traffic from either access switch.

**OSPF.** Two sites could use static routes, but OSPF learns changes
automatically and makes it easier to add sites. The network is small enough
for a single area (area 0). Interfaces are passive by default, so OSPF hellos
are sent only on the two links between company routers. OSPF does not run on
the ISP link, so internal routes are not advertised there. HQ-EDGE-R1 has a
static default route to the ISP and shares it through OSPF with
`default-information originate`.

**NAT/PAT.** Internal users share 203.0.113.2. PAT uses port numbers to tell
their connections apart. Servers and management networks are not on the NAT
list. The ISP has no route back to 10.x addresses, so those networks have no
internet access.

**DHCP relay.** One server provides DHCP for both sites. Routers do not forward
DHCP broadcasts, so each user gateway uses `ip helper-address` to send requests
to the server. The gateway address in the request tells the server which pool
to use.

**Port security, PortFast and BPDU Guard.** Wired user and server ports allow
one sticky MAC address. Extra MAC addresses are dropped and counted, but the
port stays up (`restrict`). Access point ports allow 10 because wireless client
addresses also appear there. PortFast lets an endpoint connect without waiting
for spanning tree. BPDU Guard disables the port if someone connects a switch.
Unused ports are in VLAN 998 and shut down.

**Access control.** See [security-policy.md](security-policy.md).

**VTP transparent mode.** Each switch keeps its own VLAN list, so another switch
cannot change it through VTP.

## Known limitations

### Design choices

- The core switch, edge router, WAN link and ISP link are single points of
  failure. There is no second core or first-hop redundancy such as HSRP.
- The WAN link represents a private provider service. It is not encrypted.
- OSPF neighbors do not use authentication.
- The server VLAN has no inbound ACL, so a compromised server could start
  connections to internal networks. A good next step would be to allow only
  replies and required services.
- ACLs are stateless. `established` checks TCP flags and does not track
  connections, so it is weaker than a stateful firewall. The outside ACL also
  trusts any UDP packet from source port 53.
- NAT only translates the listed networks. It does not block other traffic, so
  an outbound ACL would be needed to stop untranslated packets reaching the ISP.
- The user ACLs do not check for spoofed source addresses.
- All lab devices use the same local account. A company would use individual
  accounts, usually through a central AAA server.
- DHCP snooping and Dynamic ARP Inspection are not configured.

### Packet Tracer

The lab was tested in Packet Tracer 9.0.1.0858. These points apply to this lab:

- AccessPoint-PT is a simplified device. This design uses one access point and
  one access VLAN for each SSID. A real company would usually use access points
  that support several SSIDs, managed by a controller.
- The design uses WPA2-PSK instead of WPA2-Enterprise with individual logins.
- This design does not block traffic between guests on the same Wi-Fi network.
  Routed ACLs cannot see that traffic. Real access points often offer client
  isolation for this.
- AccessPoint-PT does not have a management IP address in this design, so it
  does not appear in VLAN 99.
- NTP synchronization comes and goes for an unknown reason (T29). The full text of
  the Syslog messages was not confirmed on the server (T30).
- Every `interface range` command tried on the 3560 failed, so its ports are
  configured one at a time.
- Telnet from IT-PC1 is blocked by an ACL. With Telnet allowed for a short
  time, HQ-CORE-SW1 still closed the connection without a login prompt (T26).
- F09 did not create a confirmed duplicate address in three runs. The cause
  could be the automation tool or Packet Tracer.
- Packet Tracer is a simulator. It cannot measure real hardware performance.
