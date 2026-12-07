# Security policy

## Policy matrix

This table shows who can **start** a connection. "Employees" means HR, Finance,
Sales, corporate Wi-Fi and branch users. The rules apply to traffic routed
between networks. They do not apply to traffic within one VLAN.

| Destination | IT | Employees | Guests |
|---|---|---|---|
| DHCP on HQ-SRV-INFRA | Yes | Yes | Yes |
| DNS on HQ-SRV-INFRA | Yes | Yes | No |
| HTTP on HQ-SRV-WEB | Yes | Yes | No |
| Ping the servers | Yes | Yes | No |
| All other server access | Yes | No | No |
| Ping the gateway | Own gateway | HQ: the four HQ employee gateways; branch: own gateway | No |
| SSH to routers and switches | Yes | No | No |
| HR and Finance (from another network) | No | No | No |
| Sales, corporate Wi-Fi and branch users (from another network) | Ping only | No | No |
| IT computers (from another network) | - | No (ping replies only) | No |
| Guest network | No | No | Within the same VLAN only |
| Company public address (203.0.113.2) | No | No | No |
| DNS on EXT-SRV | Yes | Yes | Yes |
| Other external DNS servers | Yes | Yes | No |
| Other internet traffic | Yes | Yes | Yes |

IT can also ping the transit and management networks. IT connects to network
devices using SSH to these addresses:

| Device | SSH address |
|---|---|
| HQ-EDGE-R1 | 10.255.0.1 |
| HQ-CORE-SW1 | 10.10.99.1 |
| HQ-ACC-SW1 | 10.10.99.11 |
| HQ-ACC-SW2 | 10.10.99.12 |
| BR-R1 | 10.20.99.1 |
| BR-SW1 | 10.20.99.11 |

IT-IN also allows SSH to every 10.255.0.0/29 address because those addresses
belong only to company routers. ISP-R1 has no remote management.

## Where the ACLs are applied

| ACL | Device and interface | Direction |
|---|---|---|
| IT-IN | HQ-CORE-SW1, Vlan10 | In |
| EMPLOYEE-IN | HQ-CORE-SW1, Vlan20, 30, 40 and 60 | In |
| GUEST-IN | HQ-CORE-SW1, Vlan70 | In |
| BRANCH-USERS-IN | BR-R1, G0/1.110 | In |
| OUTSIDE-IN | HQ-EDGE-R1, G0/0 | In |
| 10 | VTY lines on all six company routers and switches | In |

User ACLs are extended ACLs placed at the source gateway. Unwanted traffic is
dropped before it crosses the network. Every user network has an inbound ACL, so
each one is blocked from HR and Finance at its own gateway.

## Rule order

ACLs stop at the first matching rule. The user ACLs follow this order:

1. Allow the required internal services.
2. Allow limited ping traffic.
3. Deny everything else in 10.0.0.0/8.
4. Deny the company's public address.
5. Allow the remaining traffic to the internet.

If rule 5 came first, it would also allow all internal traffic. If rule 3 came
first, it would block DNS and the intranet. GUEST-IN has no ping rules. It
allows DNS to EXT-SRV and blocks all other DNS before the internet rule.

ACLs do not remember connections. If IT pings Sales, the Sales ACL must allow
the reply. That is why EMPLOYEE-IN and BRANCH-USERS-IN allow `echo-reply` to the
IT network.

A DHCP client without an address sends from 0.0.0.0, so the DHCP rule cannot
require a source address in the local subnet. Every user ACL allows DHCP only
to the broadcast address (first request) or HQ-SRV-INFRA (renewal).

## Device access

- SSH version 2 only. The VTY lines do not accept Telnet.
- Users log in with a local account, and its password is stored as a hash
  (`secret`).
- The account starts without full privileges. Administrative commands also
  require the `enable secret` password.
- ACL 10 allows VTY connections only from 10.10.10.0/24. This is a second layer
  of protection behind the user ACLs.
- Console and VTY sessions time out after 10 minutes.

`service password-encryption` only hides simple passwords and is easy to
reverse. The important passwords use `secret` instead.

## Lab credentials

These passwords are made up for this lab and are public. Never use them on real
equipment.

| Use | Value |
|---|---|
| Local account on company devices | `netadmin` / `LabOnly-Admin1` |
| Enable secret on company devices | `LabOnly-Enable1` |
| Enable secret on ISP-R1 | `LabOnly-Isp1` |
| CORP-WIFI password | `LabOnly-CorpWiFi` |
| GUEST-WIFI password | `LabOnly-GuestWiFi` |
