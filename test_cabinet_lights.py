"""Game state, individual rings and serial framing, without physical controllers."""
import importlib.util
import os
import select
import unittest
from game import App, Match, COLORS, PALETTES
from cabinet_lights import CabinetLights, lighting_state, render, validate, adalight

LAYOUT = [['P1',8],['P2',8],['P3',8],['P4',8],['case',20]]


class LightingTests(unittest.TestCase):
    def test_giant_and_overlapping_expiry(self):
        app = App.__new__(App)
        app.palette_override = 4
        app.match = g = Match(4,0)
        normal = b''.join(bytes(c)*8 for c in COLORS[:4]) + bytes(PALETTES[4])*20

        def frame(t=0):
            return render(LAYOUT, COLORS, lighting_state(app), t, 2)

        self.assertEqual(frame(), normal)
        g.collect(g.players[2],'Crown')
        self.assertEqual(frame(), normal)
        g.collect(g.players[1],'Titan')
        active = frame()
        self.assertEqual(active[:24],normal[:24])
        self.assertNotEqual(active[24:48],frame(.1)[24:48])
        self.assertEqual(active[48:96],normal[48:96])
        self.assertEqual(active[96:],bytes(COLORS[1])*20)
        g.collect(g.players[3],'Titan')
        g.elapsed = 1.3
        self.assertEqual(frame()[96:],bytes(COLORS[3])*20)
        self.assertNotEqual(frame()[72:96],normal[72:96])
        g.players[1].effects['Titan'] = 1/60
        g.update(1/60)
        self.assertEqual(frame()[:72],normal[:72])
        self.assertEqual(frame()[96:],bytes(COLORS[3])*20)
        g.players[3].effects['Titan'] = 1/60
        g.update(1/60)
        self.assertEqual(frame(), normal)
        g.collect(g.players[0],'Titan')
        g.over = True
        self.assertEqual(frame(),normal)
        app.match = None
        self.assertEqual(frame(),normal)

    def test_custom_order_and_invalid_config(self):
        config = dict(port='/dev/serial/by-id/board',layout=LAYOUT[::-1])
        _,_,layout,speed = validate(config)
        rgb = render(layout,COLORS,(PALETTES[4],()),0,speed)
        self.assertEqual(rgb[:60],bytes(PALETTES[4])*20)
        self.assertEqual(rgb[60:84],bytes(COLORS[3])*8)
        self.assertEqual(adalight(bytes(300*3))[:6],b'Ada\x01\x2b\x7f')
        for change in [dict(port=''),dict(baud=0),dict(layout=LAYOUT[:-1]),
                       dict(layout=LAYOUT[:4]+[['case',None]])]:
            with self.assertRaises(ValueError):
                validate({**config,**change})

    @unittest.skipUnless(hasattr(os,'openpty') and importlib.util.find_spec('serial'),
                         'Linux serial test requires pyserial')
    def test_serial_pixels_and_reconnect(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'controller'
            master,slave = os.openpty()
            path.symlink_to(os.ttyname(slave))
            lights = CabinetLights((str(path),115200,LAYOUT,2),COLORS)
            def read_frame():
                data = b''
                while len(data)<162:
                    self.assertTrue(select.select([master],[],[],4)[0])
                    data += os.read(master,162-len(data))
                self.assertEqual(data[:6],b'Ada\x00\x33\x66')
                return data[6:]
            try:
                lights.update((COLORS[2],(2,)))
                a,b = read_frame(),read_frame()
                self.assertNotEqual(a[48:72],b[48:72])
                self.assertEqual(a[96:],bytes(COLORS[2])*20)
                path.unlink()
                os.close(master)
                os.close(slave)
                master,slave = os.openpty()
                path.symlink_to(os.ttyname(slave))
                lights.update((PALETTES[4],()))
                normal = read_frame()
                self.assertEqual(normal[48:72],bytes(COLORS[2])*8)
                self.assertEqual(normal[96:],bytes(PALETTES[4])*20)
            finally:
                lights.close()
                os.close(master)
                os.close(slave)
