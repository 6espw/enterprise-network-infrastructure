# Design questions and answers

Common questions about the design and what happened during testing. Results
from the automated tests and from manual checks are described separately.

## Design and switching

**Can you describe the network?**
There is an HQ and one branch, connected by a private WAN link. At HQ, a
multilayer switch routes between VLANs, and an edge router handles NAT and the
internet connection. The branch uses router-on-a-stick. OSPF shares routes
between the sites, and all internet traffic leaves through HQ.

**Why does HQ use SVIs while the branch uses router-on-a-stick?**
HQ has many VLANs, so it makes sense to route between them on the multilayer
switch. The branch has only two VLANs and an access switch that works at Layer
2, so one router link with subinterfaces is enough. Both VLANs share that link's
bandwidth.

**What happens if one EtherChannel link fails?**
The other link keeps the bundle up, with less capacity. In automated test F02,
a 50-packet ping was still running when the link was down. All 50 replies
arrived, and the backup link stayed blocked. With one link, the spanning tree
cost may rise from 12 to 19. The backup path costs 31 by design, so traffic
should stay on the bundle. That is why the backup link is FastEthernet. With a
Gigabit backup link, the path would cost only 16 and traffic would move to it.

**If EtherChannel already provides redundancy, why do you need spanning tree?**
EtherChannel protects against one link in a bundle failing. The separate link
between the access switches helps if a whole bundle fails, but it also creates a
loop. Spanning tree blocks the loop until the backup path is needed.

**Why is the core switch the root bridge?**
It is the gateway for the HQ VLANs, so traffic already needs to go there.
Without a set priority, the switch with the lowest bridge ID becomes the root.
With default priorities, that depends on the MAC address.

**What is the difference between PortFast and BPDU Guard?**
PortFast lets an endpoint port start forwarding immediately. BPDU Guard disables
the port if it receives a BPDU, which usually means a switch was connected.

**Why use VLAN 999 as the native VLAN?**
No users are in VLAN 999, and trunks do not allow it. This reduces the risk from
untagged traffic. Both ends of each switch-to-switch trunk must use the same
native VLAN.

**Why does port security use `restrict`?**
It drops traffic from extra MAC addresses and counts violations, but the known
device can keep working. `shutdown` is stricter, but someone must recover the
port or automatic recovery must be configured.

## Routing and services

**How does the branch reach the internet?**
HQ-EDGE-R1 has a static default route to the ISP and shares it through OSPF.
BR-R1 sends internet traffic to HQ, where PAT changes the source address to
203.0.113.2.

**Why use passive interfaces?**
OSPF still advertises the user networks but does not send hellos to them. This
stops user devices from becoming OSPF neighbors on those interfaces.

**How do you know that the ISP does not learn internal routes?**
OSPF does not run on the ISP link, and the ISP has no static routes to 10.x
networks. The automated test T11 ran `show ip route` on ISP-R1 and found no
10.x routes.

**Is NAT a security feature?**
Not by itself. It translates addresses. The ACLs decide which traffic is
allowed.

**How does DHCP work for branch clients?**
The client sends a broadcast. BR-R1 forwards it to 10.10.50.10 as unicast and
adds its VLAN 110 address, 10.20.10.1. The server uses that address to choose
the branch pool. If the WAN link fails, the branch cannot get new leases. Local
DHCP would make the branch less dependent on HQ.

**Why do employees and guests use different DNS servers?**
Employees need internal names. Guests use an external DNS server, so they do not
need access to an internal DNS server and cannot look up internal names there.

## Security

**Why are the user ACLs inbound at the gateways?**
They block unwanted traffic near its source and make each group's rules easy to
find. Any new user network also needs an ACL. Otherwise, it could reach HR or
Finance.

**Why does rule order matter?**
The first matching rule is used. Required internal services come first, then a
rule that denies the rest of 10.0.0.0/8, then the internet rule.

**Why do employee ACLs allow echo replies to IT?**
ACLs are stateless, so they do not know that IT sent the ping. Without this
rule, the ACL would drop the reply. Employees still cannot start a ping to IT.

**Is OUTSIDE-IN a firewall?**
No. It is a basic packet filter. `established` only checks TCP flags, and the DNS
rule only checks the UDP source port. A stateful firewall would track each
connection.

**How is SSH protected?**
User ACLs stop non-IT users from reaching the management addresses. VTY ACL 10
allows only the IT network, and the lines accept only SSH. Users need a local
login, and administrative commands also need the enable secret.

**Can the guest ACL stop guests from reaching each other?**
No. Traffic within one VLAN does not go through the gateway. This needs client
isolation on the access point or another Layer 2 feature.

**What would you improve first in a real company?**
I would add a stateful firewall, encrypt the WAN traffic, use individual accounts
through AAA and replace shared Wi-Fi passwords with WPA2/WPA3-Enterprise. I would
also restrict traffic from the server VLAN, authenticate OSPF neighbors, and add
DHCP snooping and Dynamic ARP Inspection. For better availability, I would add a
second core switch, a second internet link and HSRP.

## Troubleshooting and validation

**The branch is offline, but its WAN interface is up. What do you check?**
I would ping the other end of the WAN link, then check OSPF neighbors, passive
interfaces and routes. If OSPF is working, I would check the branch trunk, ACL
and DHCP. Scenario F07 covers an OSPF failure.

**A user can open the intranet by IP address but not by name. What do you check?**
The HTTP path works, so I would check the client's DNS server, the DNS record,
and whether UDP port 53 can reach the server.

**Why can an HQ trunk mistake be hard to notice?**
The backup link may still carry the missing VLAN. Users stay online, but the
network has less redundancy. I would check every trunk with
`show interfaces trunk`.

**What does the Python validator check?**
It compares the addressing tables with the configuration files. It looks for
duplicate addresses, overlapping subnets, incorrect gateways, missing VLANs and
missing settings. It does not check whether an ACL allows the right traffic or
whether the network works.

**What problem was found while building the lab?**
The EtherChannel bundles did not form after the trunk settings were changed. VLAN
1 seemed to be the cause at first. A fair test showed that every allowed VLAN list
worked, including the original one. The fix was to shut down the member ports on
both ends, then turn them on again. VLAN 1 was removed from the trunks.

**What doesn't work, or isn't fully confirmed?**
NTP synchronization comes and goes. Devices missed NTP replies, but their clocks
matched, and HQ-ACC-SW1 could still ping the server. Two routers that were not
connected to the lab also missed several replies, so the lab's design is not
needed to cause the problem. The cause inside Packet Tracer is unknown, so T29
and T34 are marked as failed. Guest Wi-Fi was not confirmed to reject a wrong
password, and the full Syslog messages were not confirmed. F09 did not create a
confirmed duplicate address.

**Why did some tests have to be corrected?**
Some checks in the test scripts were wrong. For example, F02 also counted
EtherChannel output from before the recovery. The network output was checked
first, then the script was corrected and the test was run again. F09 still
failed after its script was corrected, so it is not marked as passed.
