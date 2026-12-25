import subprocess
import tempfile
import unittest
from pathlib import Path

from scripts.prepare_x50 import ROOT, restrict_to_ram
from scripts.x50_stable import DTS, PATCHES


class Ethernet(unittest.TestCase):
    def check_links(self, source):
        port = source.split('&switch {')[1].split('\n};')[0]
        self.assertIn('switch_mac_mode = <MAC_MODE_SGMII_PLUS>;', port)
        cpu = port.split('port_id = <2>;')[1].split('};')[0]
        self.assertIn('forced-speed = <2500>;', cpu)
        self.assertIn('forced-duplex = <1>;', cpu)
        dp = source.split('&dp2 {')[1].split('\n};')[0]
        self.assertIn('phy-mode = "2500base-x";', dp)
        fixed = dp.split('fixed-link {')[1].split('};')[0]
        self.assertIn('speed = <1000>;', fixed)
        self.assertIn('full-duplex;', fixed)

    def test_full_and_ram_links(self):
        board = (PATCHES / DTS.name).read_text()
        self.check_links(board)
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp)
            (tree / DTS).parent.mkdir(parents=True)
            (tree / DTS).write_text(board)
            profile = tree / 'target/linux/qualcommax/image/ipq50xx.mk'
            profile.parent.mkdir()
            profile.write_text('define Device/tplink_deco-x50-v1\n$(call Device/UbiFit)\n'
                               'DEVICE_PACKAGES := example\nendef\n')
            restrict_to_ram(tree)
            self.check_links((tree / DTS).read_text())

    def test_trial_markers(self):
        script = (ROOT / 'config/x50/x50-netcheck').read_text()
        for directory in ('/etc/', '/proc/', '/sys/'):
            script = script.replace(directory, '.' + directory)
        stubs = """
extra_command() { :; }
sleep() { :; }
sync() { :; }
ip() { echo 'inet example scope global'; }
dmesg() { echo 'RTL8367S-VB chip found'; }
"""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ('etc', 'proc', 'sys/class/net/eth0', 'sys/class/net/eth0.1',
                         'sys/class/net/br-lan/brif/eth0.1'):
                (root / name).mkdir(parents=True)
            (root / 'sys/class/net/eth0/carrier').write_text('1\n')
            cmd = root / 'proc/cmdline'
            mounts = root / 'proc/mounts'

            def run():
                subprocess.run(['sh', '-c', stubs + script + '\nsample'], cwd=root, check=True)
                return sorted(p.name for p in (root / 'etc').glob('x50-net-*'))

            cmd.write_text('ubi.mtd=rootfs root=test')
            mounts.write_text('root /rom squashfs ro\ndata /overlay ubifs rw\n')
            self.assertEqual(run(), [])
            (root / 'etc/x50-trial').touch()
            cmd.write_text('ubi.mtd=rootfs_1')
            self.assertEqual(run(), [])
            cmd.write_text('ubi.mtd=rootfs')
            mounts.write_text('rootfs / rootfs rw')
            self.assertEqual(run(), [])
            mounts.write_text('root /rom squashfs ro\ndata /overlay ubifs rw\n')
            self.assertEqual(run(), ['x50-net-v1-ECVBIS'])
            stubs += "ip() { :; }\ndmesg() { echo 'swphy: unknown speed'; }\n"
            (root / 'sys/class/net').rename(root / 'sys/class/absent')
            self.assertIn('x50-net-v1-F', run())
