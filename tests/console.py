"""Types into the test computer through its serial port.

VMware offers that port as a named pipe on Windows, so no network is needed
to control the test computer. That way the tests don't open anything in the
firewall themselves.
"""
import ctypes
import msvcrt
import os
import re
import time
from ctypes import wintypes

# Change these three to fit your machine.
PIPE = r'\\.\pipe\staff-pc'
VMRUN = r'C:\Program Files\VMware\VMware Workstation\vmrun.exe'
VMX = r'C:\Lab\VMs\staff-pc\staff-pc.vmx'

kernel32 = ctypes.windll.kernel32

REACHED, NO_ANSWER = 'reached', 'no answer'


class Console:
    def __init__(self, wait=15):
        start = time.time()
        while True:
            try:
                self.fd = os.open(PIPE, os.O_RDWR | os.O_BINARY)
                break
            except OSError:
                if time.time() - start > wait:
                    raise
                time.sleep(0.02)
        self.handle = msvcrt.get_osfhandle(self.fd)
        self.buf = ''

    def pump(self):
        """Read what has arrived, without waiting for more."""
        n = wintypes.DWORD()
        if kernel32.PeekNamedPipe(wintypes.HANDLE(self.handle), None, 0, None, ctypes.byref(n), None) and n.value:
            self.buf += os.read(self.fd, n.value).decode('utf-8', 'replace')
            return True
        return False

    def until(self, pattern, seconds):
        """Wait for a text on the screen. Returns everything up to it, or None."""
        start = time.time()
        while time.time() - start < seconds:
            m = re.search(pattern, self.buf)
            if m:
                out = self.buf[:m.end()]
                self.buf = self.buf[m.end():]
                return out
            if not self.pump():
                time.sleep(0.02)
        return None

    def send(self, text):
        os.write(self.fd, text.encode())

    def run(self, command, seconds=20):
        """Run a command and return what it printed."""
        self.buf = ''
        self.send(command + '; echo "END"_"$?"\r')
        out = self.until(r'END_(\d+)\r?\n', seconds)
        if out is None:
            return '(no answer within %ds) %r' % (seconds, self.buf[-300:])
        out = re.sub(r'\x1b\[[0-9;?]*[a-zA-Z]', '', out).replace('\r', '')
        if '\n' not in out:
            return out
        return out.split('\n', 1)[1].rsplit('END_', 1)[0].strip()

    def check(self, name, expected, command):
        """Try one connection and compare it with what the rules should do.

        "no answer" is not proof of a block. Look for the line in the firewall log.
        """
        answer = self.run(command + ' >/tmp/o 2>&1 && echo YES || echo NO', 15)
        got = REACHED if answer.endswith('YES') else NO_ANSWER
        print('%-4s %-46s expected %-10s got %s' % ('OK' if got == expected else 'BAD', name, expected, got))
