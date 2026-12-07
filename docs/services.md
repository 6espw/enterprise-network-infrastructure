# Network services

These services are set up in the **Services** tab of each Packet Tracer server.
They do not appear in the IOS configuration files.

| Service | Server | Address | Depends on |
|---|---|---|---|
| DHCP | HQ-SRV-INFRA | 10.10.50.10 | Relay on each user gateway, OSPF for branch clients |
| Internal DNS | HQ-SRV-INFRA | 10.10.50.10 | Routing and UDP/TCP port 53 |
| NTP | HQ-SRV-INFRA | 10.10.50.10 | Routing and UDP port 123 |
| Syslog | HQ-SRV-INFRA | 10.10.50.10 | Routing and UDP port 514; NTP for correct timestamps |
| Intranet | HQ-SRV-WEB | 10.10.50.20 | TCP port 80; DNS when using its name |
| External web and DNS | EXT-SRV | 198.51.100.10 | Default route, NAT and the ISP |

NTP synchronization was not reliable during testing (T29). The Syslog server
received messages, but their full text was not confirmed (T30). See the
[test notes](../tests/connectivity-tests.md#notes).

## DNS A records

Domain names ending in `.example` are reserved for examples.

| Server | Name | Address |
|---|---|---|
| HQ-SRV-INFRA | infra.corp.example | 10.10.50.10 |
| HQ-SRV-INFRA | intranet.corp.example | 10.10.50.20 |
| HQ-SRV-INFRA | www.internet.example | 198.51.100.10 |
| EXT-SRV | www.internet.example | 198.51.100.10 |

Employees use the internal DNS server. It has its own record for the external
website, so this lab does not need DNS forwarding. Guests use EXT-SRV for DNS,
so internal names are not visible to them.

## Server setup

**HQ-SRV-INFRA**

1. Set the static address from [ip-addressing.md](ip-addressing.md). Use
   10.10.50.10 as its DNS server.
2. In DHCP, turn the service on and add the seven pools from the DHCP table.
   Packet Tracer creates a default pool called `serverPool`. If it cannot be
   deleted, leave it. VLAN 50 has no DHCP clients. Check that each test client
   gets an address from its own pool.
3. In DNS, turn the service on and add the three internal records.
4. Turn on NTP with authentication disabled, and set the date and time.
5. Turn on Syslog. Turn off HTTP and HTTPS.

**HQ-SRV-WEB**

1. Set its static address and use 10.10.50.10 as its DNS server.
2. Turn on HTTP and turn off HTTPS. Change the page title to
   `Intranet test page`.
3. Turn off services that are not needed.

**EXT-SRV**

1. Set its static address and use 198.51.100.10 as its DNS server.
2. Turn on HTTP and change the page title to `Internet test page`.
3. Turn on DNS and add the external record.
4. Turn off services that are not needed.

## Wireless setup

| Access point | SSID | Channel | Security | Switch port |
|---|---|---|---|---|
| HQ-AP-CORP | CORP-WIFI | 1 | WPA2-PSK, AES | HQ-ACC-SW1 F0/5 |
| HQ-AP-GUEST | GUEST-WIFI | 11 | WPA2-PSK, AES | HQ-ACC-SW2 F0/5 |

Channels 1 and 11 do not overlap. The passwords are in
[security-policy.md](security-policy.md). On each laptop, turn the power off,
replace the Ethernet module with a WPC300N, and turn the power back on. Then
connect it to the correct SSID and select DHCP.

Set the access point passwords before connecting any laptops. During the build,
both laptops joined HQ-AP-GUEST before its password was set, using their open
`Default` settings. They stayed connected after passwords were added, but no
longer had those connections after the network was reopened. The final Wi-Fi
connections were then set up by hand. T28 lists what was and was not
confirmed.
