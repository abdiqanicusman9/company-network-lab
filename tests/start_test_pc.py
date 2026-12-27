"""Starts the test computer without a window and logs in."""
import subprocess
import sys

from console import VMRUN, VMX, Console

subprocess.Popen([VMRUN, '-T', 'ws', 'start', VMX, 'nogui'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
c = Console(25)
if c.until(r'boot:', 15) is None:
    print('no boot prompt:', repr(c.buf[-300:]))
c.send('virt console=tty0 console=ttyS0,115200\r')
if c.until(r'login:', 32) is None:
    sys.exit('no login yet: %r' % c.buf[-500:])
c.send('root\r')
if c.until(r'# ', 8) is None:
    sys.exit('no shell: %r' % c.buf[-300:])
print(c.run('uname -r; cat /etc/alpine-release; ip -br link'))
