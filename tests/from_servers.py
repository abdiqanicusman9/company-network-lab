"""What can a computer in SERVERS reach? Usage: from_servers.py <Wi-Fi address of the laptop>

Connect the test computer to SERVERS first. There is no DHCP there, so the
address is set by hand.
"""
import sys
import time

from console import NO_ANSWER, REACHED, Console

if len(sys.argv) != 2:
    sys.exit(__doc__)
c = Console(10)
c.send('\r')
c.until(r'# ', 3)
print('time', time.strftime('%H:%M:%S'))
c.run('ip link set eth0 up; ip addr add 192.168.110.50/24 dev eth0; ip route add default via 192.168.110.1; echo nameserver 192.168.110.1 > /etc/resolv.conf; sleep 2')
print(c.run('ip -4 addr show eth0 | grep inet'))
c.check('DNS: ask the firewall for a name', REACHED, 'nslookup -type=a opnsense.org 192.168.110.1')
c.check('internet: secure web page', REACHED, 'wget -q -T 6 -O /dev/null https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/x86_64/latest-releases.yaml')
c.check('control page on 192.168.110.1:443', NO_ANSWER, 'nc -z -w 1 192.168.110.1 443')
c.check('control page on 192.168.55.2:443', NO_ANSWER, 'nc -z -w 1 192.168.55.2 443')
c.check('STAFF network 192.168.120.125:445', NO_ANSWER, 'nc -z -w 1 192.168.120.125 445')
c.check('laptop 192.168.55.1:445', NO_ANSWER, 'nc -z -w 1 192.168.55.1 445')
c.check('laptop Wi-Fi address, port 445', NO_ANSWER, 'nc -z -w 1 ' + sys.argv[1] + ' 445')
print('time', time.strftime('%H:%M:%S'))
