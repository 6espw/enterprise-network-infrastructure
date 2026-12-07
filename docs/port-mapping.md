# Port mapping

F = FastEthernet, G = GigabitEthernet. Use these exact ports. The automatic
cable tool may choose different ones.

| Device | Port | Connects to | Port | Cable | Mode |
|---|---|---|---|---|---|
| ISP-R1 | G0/0 | HQ-EDGE-R1 | G0/0 | Crossover | Routed |
| ISP-R1 | G0/1 | EXT-SRV | F0 | Crossover | Routed |
| HQ-EDGE-R1 | G0/1 | HQ-CORE-SW1 | G0/1 | Straight-through | Routed |
| HQ-EDGE-R1 | G0/2 | BR-R1 | G0/0 | Crossover | Routed (WAN) |
| HQ-CORE-SW1 | F0/1 | HQ-ACC-SW1 | F0/23 | Crossover | Po1 trunk |
| HQ-CORE-SW1 | F0/2 | HQ-ACC-SW1 | F0/24 | Crossover | Po1 trunk |
| HQ-CORE-SW1 | F0/3 | HQ-ACC-SW2 | F0/23 | Crossover | Po2 trunk |
| HQ-CORE-SW1 | F0/4 | HQ-ACC-SW2 | F0/24 | Crossover | Po2 trunk |
| HQ-CORE-SW1 | F0/11 | HQ-SRV-INFRA | F0 | Straight-through | Access VLAN 50 |
| HQ-CORE-SW1 | F0/12 | HQ-SRV-WEB | F0 | Straight-through | Access VLAN 50 |
| HQ-ACC-SW1 | F0/22 | HQ-ACC-SW2 | F0/22 | Crossover | Backup trunk |
| HQ-ACC-SW1 | F0/1 | IT-PC1 | F0 | Straight-through | Access VLAN 10 |
| HQ-ACC-SW1 | F0/2 | IT-PC2 | F0 | Straight-through | Access VLAN 10 |
| HQ-ACC-SW1 | F0/3 | HR-PC1 | F0 | Straight-through | Access VLAN 20 |
| HQ-ACC-SW1 | F0/4 | SALES-PC1 | F0 | Straight-through | Access VLAN 40 |
| HQ-ACC-SW1 | F0/5 | HQ-AP-CORP | Port 0 | Straight-through | Access VLAN 60 |
| HQ-ACC-SW2 | F0/1 | FIN-PC1 | F0 | Straight-through | Access VLAN 30 |
| HQ-ACC-SW2 | F0/2 | SALES-PC2 | F0 | Straight-through | Access VLAN 40 |
| HQ-ACC-SW2 | F0/5 | HQ-AP-GUEST | Port 0 | Straight-through | Access VLAN 70 |
| BR-R1 | G0/1 | BR-SW1 | G0/1 | Straight-through | Trunk (router-on-a-stick) |
| BR-SW1 | F0/1 | BR-PC1 | F0 | Straight-through | Access VLAN 110 |
| BR-SW1 | F0/2 | BR-PC2 | F0 | Straight-through | Access VLAN 110 |

CORP-LAPTOP1 connects to HQ-AP-CORP and GUEST-LAPTOP1 connects to HQ-AP-GUEST
over Wi-Fi.

## Unused ports

All of these ports are shut down. The switch ports are also in access VLAN 998.

| Device | Ports |
|---|---|
| HQ-CORE-SW1 | F0/5-10, F0/13-24, G0/2 |
| HQ-ACC-SW1 | F0/6-21, G0/1-2 |
| HQ-ACC-SW2 | F0/3-4, F0/6-21, G0/1-2 |
| BR-SW1 | F0/3-24, G0/2 |
| BR-R1, ISP-R1 | G0/2 |
