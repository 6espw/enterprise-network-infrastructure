# VLAN plan

| VLAN | Name | Site | Subnet | Gateway | Inbound ACL |
|---|---|---|---|---|---|
| 10 | IT | HQ | 10.10.10.0/24 | HQ-CORE-SW1 | IT-IN |
| 20 | HR | HQ | 10.10.20.0/24 | HQ-CORE-SW1 | EMPLOYEE-IN |
| 30 | FINANCE | HQ | 10.10.30.0/24 | HQ-CORE-SW1 | EMPLOYEE-IN |
| 40 | SALES | HQ | 10.10.40.0/24 | HQ-CORE-SW1 | EMPLOYEE-IN |
| 50 | SERVERS | HQ | 10.10.50.0/27 | HQ-CORE-SW1 | None |
| 60 | CORP-WIFI | HQ | 10.10.60.0/24 | HQ-CORE-SW1 | EMPLOYEE-IN |
| 70 | GUEST-WIFI | HQ | 10.10.70.0/24 | HQ-CORE-SW1 | GUEST-IN |
| 99 | MANAGEMENT | HQ | 10.10.99.0/27 | HQ-CORE-SW1 | None (no user ports) |
| 110 | BRANCH-USERS | Branch | 10.20.10.0/24 | BR-R1 | BRANCH-USERS-IN |
| 199 | BRANCH-MGMT | Branch | 10.20.99.0/27 | BR-R1 | None (no user ports) |
| 998 | UNUSED | Both | None | None | Not used (ports are shut down) |
| 999 | NATIVE | Both | None | None | Not used |

- VLAN 50 exists only on the core switch because both servers connect there.
- VLAN 1 is not used for users or management, and its SVI is shut down.
- The sites are connected by a routed link, so VLANs do not extend between them.
- HQ trunks allow VLANs 10, 20, 30, 40, 60, 70 and 99. The branch trunk allows
  VLANs 110 and 199.
