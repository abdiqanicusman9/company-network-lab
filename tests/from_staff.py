"""What can a computer in STAFF reach? Usage: from_staff.py <Wi-Fi address of the laptop>"""
import sys
import time

from console import NO_ANSWER, REACHED, Console

if len(sys.argv) != 2:
    sys.exit(__doc__)
c = Console(10)
c.send('\r')
c.until(r'# ', 3)
print('time', time.strftime('%H:%M:%S'))
print(c.run('ip link set eth0 up; sleep 2; udhcpc -i eth0 -n -q -t 5 2>&1 | tail -4', 25))
print(c.run('ip -4 addr show eth0 | grep inet; ip route; cat /etc/resolv.conf'))
c.check('DNS: ask the firewall for a name', REACHED, 'nslookup -type=a opnsense.org 192.168.120.1')
c.check('internet: secure web page', REACHED, 'wget -q -T 6 -O /dev/null https://dl-cdn.alpinelinux.org/alpine/latest-stable/releases/x86_64/latest-releases.yaml')
c.check('control page on 192.168.120.1:443', NO_ANSWER, 'nc -z -w 2 192.168.120.1 443')
c.check('control page on 192.168.55.2:443', NO_ANSWER, 'nc -z -w 2 192.168.55.2 443')
c.check('control page on 192.168.110.1:443', NO_ANSWER, 'nc -z -w 2 192.168.110.1 443')
c.check('firewall WAN address 192.168.213.130:443', NO_ANSWER, 'nc -z -w 2 192.168.213.130 443')
c.check('SERVERS network 192.168.110.10:445', NO_ANSWER, 'nc -z -w 2 192.168.110.10 445')
c.check('laptop 192.168.55.1:445', NO_ANSWER, 'nc -z -w 2 192.168.55.1 445')
c.check('laptop Wi-Fi address, port 445', NO_ANSWER, 'nc -z -w 2 ' + sys.argv[1] + ' 445')
c.check('ping the firewall 192.168.120.1', NO_ANSWER, 'ping -c 1 -W 2 192.168.120.1')
print('time', time.strftime('%H:%M:%S'))
