# IP addressing

| Range | Used for |
|---|---|
| 10.10.0.0/16 | Headquarters. The third octet matches the VLAN ID. |
| 10.20.0.0/16 | Branch office |
| 10.255.0.0/24 | /30 links between company routers |
| 203.0.113.0/24 | Documentation range (RFC 5737), used for the ISP link |
| 198.51.100.0/24 | Documentation range (RFC 5737), used for the external server network |

User networks are /24, which is easy to read and leaves room to grow. The server
and management networks are /27 (30 usable addresses) because they contain few
devices. Links between two routers are /30.

`scripts/validate_network.py` reads the next two tables, so keep their column
names unchanged. In the first table, `-` means "not applicable".

## Static addresses

| Device | Interface | VLAN | Subnet | IP address | Subnet mask | Default gateway | Purpose |
|---|---|---|---|---|---|---|---|
| HQ-EDGE-R1 | GigabitEthernet0/0 | - | 203.0.113.0/30 | 203.0.113.2 | 255.255.255.252 | 203.0.113.1 | Internet link and PAT address |
| HQ-EDGE-R1 | GigabitEthernet0/1 | - | 10.255.0.0/30 | 10.255.0.1 | 255.255.255.252 | - | Link to core, router management |
| HQ-EDGE-R1 | GigabitEthernet0/2 | - | 10.255.0.4/30 | 10.255.0.5 | 255.255.255.252 | - | Private WAN to branch |
| HQ-CORE-SW1 | GigabitEthernet0/1 | - | 10.255.0.0/30 | 10.255.0.2 | 255.255.255.252 | - | Routed link to edge |
| HQ-CORE-SW1 | Vlan10 | 10 | 10.10.10.0/24 | 10.10.10.1 | 255.255.255.0 | - | IT gateway |
| HQ-CORE-SW1 | Vlan20 | 20 | 10.10.20.0/24 | 10.10.20.1 | 255.255.255.0 | - | HR gateway |
| HQ-CORE-SW1 | Vlan30 | 30 | 10.10.30.0/24 | 10.10.30.1 | 255.255.255.0 | - | Finance gateway |
| HQ-CORE-SW1 | Vlan40 | 40 | 10.10.40.0/24 | 10.10.40.1 | 255.255.255.0 | - | Sales gateway |
| HQ-CORE-SW1 | Vlan50 | 50 | 10.10.50.0/27 | 10.10.50.1 | 255.255.255.224 | - | Server gateway |
| HQ-CORE-SW1 | Vlan60 | 60 | 10.10.60.0/24 | 10.10.60.1 | 255.255.255.0 | - | Corporate Wi-Fi gateway |
| HQ-CORE-SW1 | Vlan70 | 70 | 10.10.70.0/24 | 10.10.70.1 | 255.255.255.0 | - | Guest Wi-Fi gateway |
| HQ-CORE-SW1 | Vlan99 | 99 | 10.10.99.0/27 | 10.10.99.1 | 255.255.255.224 | - | HQ management gateway |
| HQ-ACC-SW1 | Vlan99 | 99 | 10.10.99.0/27 | 10.10.99.11 | 255.255.255.224 | 10.10.99.1 | Switch management |
| HQ-ACC-SW2 | Vlan99 | 99 | 10.10.99.0/27 | 10.10.99.12 | 255.255.255.224 | 10.10.99.1 | Switch management |
| HQ-SRV-INFRA | FastEthernet0 | 50 | 10.10.50.0/27 | 10.10.50.10 | 255.255.255.224 | 10.10.50.1 | DHCP, DNS, NTP and Syslog |
| HQ-SRV-WEB | FastEthernet0 | 50 | 10.10.50.0/27 | 10.10.50.20 | 255.255.255.224 | 10.10.50.1 | Intranet web server |
| BR-R1 | GigabitEthernet0/0 | - | 10.255.0.4/30 | 10.255.0.6 | 255.255.255.252 | - | Private WAN to HQ |
| BR-R1 | GigabitEthernet0/1.110 | 110 | 10.20.10.0/24 | 10.20.10.1 | 255.255.255.0 | - | Branch employee gateway |
| BR-R1 | GigabitEthernet0/1.199 | 199 | 10.20.99.0/27 | 10.20.99.1 | 255.255.255.224 | - | Branch management gateway |
| BR-SW1 | Vlan199 | 199 | 10.20.99.0/27 | 10.20.99.11 | 255.255.255.224 | 10.20.99.1 | Switch management |
| ISP-R1 | GigabitEthernet0/0 | - | 203.0.113.0/30 | 203.0.113.1 | 255.255.255.252 | - | Link to customer |
| ISP-R1 | GigabitEthernet0/1 | - | 198.51.100.0/28 | 198.51.100.1 | 255.255.255.240 | - | External server gateway |
| EXT-SRV | FastEthernet0 | - | 198.51.100.0/28 | 198.51.100.10 | 255.255.255.240 | 198.51.100.1 | External web and DNS server |

## DHCP pools

These pools are configured on HQ-SRV-INFRA. Each pool can lease 150 addresses
(.50 to .199). The other addresses stay free for static use.

| Pool | Subnet | Default gateway | DNS server | Start IP | Maximum users |
|---|---|---|---|---|---|
| VLAN10-IT | 10.10.10.0/24 | 10.10.10.1 | 10.10.50.10 | 10.10.10.50 | 150 |
| VLAN20-HR | 10.10.20.0/24 | 10.10.20.1 | 10.10.50.10 | 10.10.20.50 | 150 |
| VLAN30-FINANCE | 10.10.30.0/24 | 10.10.30.1 | 10.10.50.10 | 10.10.30.50 | 150 |
| VLAN40-SALES | 10.10.40.0/24 | 10.10.40.1 | 10.10.50.10 | 10.10.40.50 | 150 |
| VLAN60-CORP | 10.10.60.0/24 | 10.10.60.1 | 10.10.50.10 | 10.10.60.50 | 150 |
| VLAN70-GUEST | 10.10.70.0/24 | 10.10.70.1 | 198.51.100.10 | 10.10.70.50 | 150 |
| VLAN110-BRANCH | 10.20.10.0/24 | 10.20.10.1 | 10.10.50.10 | 10.20.10.50 | 150 |

## DHCP clients

| Devices | VLAN |
|---|---|
| IT-PC1, IT-PC2 | 10 |
| HR-PC1 | 20 |
| FIN-PC1 | 30 |
| SALES-PC1, SALES-PC2 | 40 |
| CORP-LAPTOP1 | 60 |
| GUEST-LAPTOP1 | 70 |
| BR-PC1, BR-PC2 | 110 |
