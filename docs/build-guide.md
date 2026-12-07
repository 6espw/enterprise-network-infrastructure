# Build guide

The finished lab is in `topology/enterprise-network.pkt`. Use these steps only to
build it again by hand. Save a rebuild under a different name so that you do not
replace the finished lab or baseline. This lab was built with automation in
Packet Tracer 9.0.1.0858, so these manual steps have not been tested from start
to finish.

## 1. Install Packet Tracer

Download Cisco Packet Tracer only from Cisco Networking Academy or a page linked
from its website. Cisco may ask you to create an account. Write down the version
you use (**Help > About**) because features vary.

## 2. Add and connect the devices

1. Add the devices from [network-design.md](network-design.md), using the exact
   names and models. The 2911 routers and 3560 switch need no extra modules.
2. Set each device's display name.
3. Power on any router that is off.
4. Connect the wired devices using [port-mapping.md](port-mapping.md), but **do
   not connect the F0/22 backup link yet**. Add it after spanning tree is
   working.
5. Use **File > Save As** to save the rebuild under a new name, such as
   `topology/my-rebuild.pkt`. Check that the title bar shows the project folder.
   Packet Tracer may open its own `saves` folder first.

## 3. Configure the routers and switches

Configure the devices in this order: ISP-R1, HQ-EDGE-R1, HQ-CORE-SW1,
HQ-ACC-SW1, HQ-ACC-SW2, BR-R1, BR-SW1. The files are in `configs/`.

On each device:

1. Open the CLI. If it offers the initial setup, answer `no`.
2. Enter `enable`, then `configure terminal`.
3. Paste the file one section at a time and check for errors. Pasting a long
   file at once can lose lines. Wait for the RSA key to finish before
   continuing.
4. Enter `end`, then `write memory`.

If a command is rejected, do not ignore it. Find out whether it is a typing
error, the wrong device model or a Packet Tracer limit. Write down the command,
the error and the Packet Tracer version. If you need a different command, update
the configuration file and the documentation.

When all devices are configured, check both bundles with
`show etherchannel summary` and both trunks with `show interfaces trunk`. Then
connect HQ-ACC-SW1 F0/22 to HQ-ACC-SW2 F0/22, and check the blocked port with
`show spanning-tree vlan 40`.

Problems found while building this lab:

- **3560 port ranges:** every `interface range` command tried on HQ-CORE-SW1
  failed, so its ports are configured one at a time.
- **LACP:** after changing trunk settings, shut down the member ports on both
  ends, then turn them on again. VLAN 1 does not need to be allowed.
- **NTP:** the device clocks started in 1993. They synchronized after being set
  close to the server's time with `clock set`. Later, synchronization came and
  went for an unknown reason. See T29 in
  [connectivity-tests.md](../tests/connectivity-tests.md#notes).

## 4. Configure the servers, Wi-Fi and clients

1. Set up the servers and Wi-Fi using [services.md](services.md).
2. Select **DHCP** on every PC and laptop.
3. Generate some traffic from each wired device so its switch port learns the
   MAC address. Check it with `show port-security address`, then run
   `write memory` on the switches to keep the sticky addresses.

## 5. Test the network and save a baseline

1. Run the tests in
   [connectivity-tests.md](../tests/connectivity-tests.md). Record what actually
   happens, including failures.
2. Fix any problems and repeat the affected tests.
3. Save the working network. Make a copy called
   `topology/my-rebuild-baseline.pkt` and do not change that copy.
4. Work through [failure-scenarios.md](../tests/failure-scenarios.md) using the
   main file. Undo each fault and check that the network has recovered before
   starting the next one. If you cannot undo a fault, use a new copy of the
   baseline.

## 6. Save the evidence

1. Create `evidence/` when you have real CLI output to save. Use one text file
   for each test, such as `evidence/T12.txt`.
2. Create `screenshots/` when you have real screenshots. Useful ones are the
   full topology, a web page opened by name, a blocked guest connection and the
   Syslog server.
3. Run `show running-config` on each device. Save the full output, without
   prompts or `--More--` lines, as `exported-configs/<device>.cfg`. Use a
   different folder for a rebuild.
4. Check the exports:

   ```powershell
   python scripts/validate_network.py exported-configs
   ```

   A PT export may leave out VLAN definitions. If the validator then reports
   missing VLANs, compare them with `show vlan brief`. Do not add lines to an
   export to make the check pass.
5. Compare the exports with `configs/` and explain any differences. Expect
   expanded port ranges, password hashes and sticky MAC addresses. Defaults may
   be missing, and RSA keys are not shown.
6. Add the screenshots and actual test results to the README.

The current exports are the full `show running-config` output, including the
"Building configuration..." lines. They passed the validator without any edits.
They include hashes of the public lab passwords.
