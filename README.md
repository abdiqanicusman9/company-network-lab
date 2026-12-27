# company-network-lab

A small company network on one laptop: a firewall, a network for the servers and a network for the staff. I'm building it to practise the work that goes with it, one part at a time.

The firewall part is finished and tested. Active Directory comes next. Its server exists, but it isn't set up yet.

![The lab: fw01 connects the internet, the SERVERS network and the STAFF network](docs/network.svg)

Everything runs in VMware Workstation. The firewall is OPNsense 26.7 with 3 GB of memory. The computer I test from is Alpine Linux with 256 MB and no disk.

## The rules

STAFF and SERVERS each have the same three rules:

| | To | Port | |
|---|---|---|---|
| 1 | the firewall's address in that network | 53 | allow, so names can be looked up |
| 2 | every private address (10.x, 172.16 to 172.31, 192.168.x) | any | block and write it in the log |
| 3 | anything else | any | allow, this is the internet |

OPNsense takes the first rule that matches, so the order matters. "Anything else" in rule 3 would include the other network and the firewall's control page if rule 2 didn't come first. And rule 1 has to be above rule 2, because the firewall has a private address too.

The control page only opens from the laptop, over a network that staff and servers can't reach.

The rules as the firewall loaded them are in [firewall/rules.txt](firewall/rules.txt).

## Does it work?

I tried 17 things from the test computer, 10 from STAFF and 7 from SERVERS. The 4 that should work did, and the 13 that should be blocked were blocked. The whole list is in [results](results/2026-12-26-firewall-rules.txt).

No answer doesn't prove that something is blocked. A computer that is switched off doesn't answer either. So a connection only counts as blocked here if the firewall log has a line for it with the name of the rule.

That caught a mistake. In the first SERVERS test nothing answered, so every blocked connection looked right. But the log had no lines from SERVERS at all. The test computer was still connected to STAFF. I moved it and repeated the test, and only the repeat counts.

## Look at your own network first

The first plan had 10.10.x addresses for the lab. The Wi-Fi here uses 10.x as well, so a request from the laptop to a lab address went out over the Wi-Fi instead of into the lab. That's why the lab now uses 192.168.110.x and 192.168.120.x.

## What's missing

- Staff and servers can reach the whole internet, including other DNS servers. A company would allow a lot less, above all for servers.
- The outside address of this firewall is private, because VMware sits in front of it. With a public address, rule 2 wouldn't cover it, and the control page would need a rule of its own.
- The rules are for IPv4. I didn't test IPv6.
- All tests came from one computer, and they only show the ports I tried.
- There's no VPN yet, and the logs stay on the firewall.

## Build it yourself

1. In VMware, make two LAN segments called SERVERS and STAFF.
2. Give the firewall four network cards: host-only for the control page, NAT for the internet, and one for each segment.
3. Set the addresses from the drawing, and turn on DHCP for STAFF only (.100 to .199).
4. Make an alias with 10.0.0.0/8, 172.16.0.0/12 and 192.168.0.0/16, then add the rules in the order above.
5. Test it.

The scripts in [tests](tests) need Windows and Python, nothing else. They type into the test computer through its serial port, which VMware offers as the pipe `\\.\pipe\staff-pc`. The paths at the top of `console.py` have to fit your machine.

```
python tests/start_test_pc.py
python tests/from_staff.py <Wi-Fi address of your laptop>
```

For `from_servers.py`, connect the test computer to SERVERS first. The scripts only see whether something answered. Compare that with the firewall log (Firewall > Log Files > Live View).

MIT license. OPNsense, VMware, Alpine Linux and Windows Server belong to their owners, who have nothing to do with this project.
