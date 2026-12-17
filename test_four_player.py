"""Four real SDL virtual inputs through the dedicated cabinet session."""
import ctypes
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import pygame as pg
from cabinet import CabinetStore
from four_player import FourPlayer


class CabinetPlay(unittest.TestCase):
    def test_start_play_unplug_continue_initials_and_replay(self):
        with tempfile.TemporaryDirectory() as data:
            self.addCleanup(pg.quit)
            app = FourPlayer(CabinetStore(data))
            if app.pads:
                self.skipTest('Use an isolated session without physical joysticks')
            package = Path(pg.__file__).resolve().parent
            lib = (package/'SDL2.dll' if os.name=='nt' else
                   next(package.parent.glob('pygame*.libs/libSDL2-2*.so*'), None))
            if not lib or not lib.exists():
                self.skipTest('Bundled SDL2 unavailable')
            sdl = ctypes.CDLL(str(lib))
            ptr = ctypes.c_void_p
            sdl.SDL_JoystickOpen.restype = ptr
            sdl.SDL_JoystickClose.argtypes = [ptr]
            sdl.SDL_JoystickSetVirtualButton.argtypes = [ptr, ctypes.c_int, ctypes.c_uint8]
            sdl.SDL_JoystickSetVirtualAxis.argtypes = [ptr, ctypes.c_int, ctypes.c_int16]
            handles = []

            def attach():
                index = sdl.SDL_JoystickAttachVirtual(1,2,1,1)
                self.assertGreaterEqual(index,0)
                handle = sdl.SDL_JoystickOpen(index)
                self.assertTrue(handle)
                handles.append(handle)
                app.events()

            def detach():
                sdl.SDL_JoystickClose(handles.pop())
                self.assertEqual(sdl.SDL_JoystickDetachVirtual(len(handles)),0)
                app.events()

            def button(slot, value):
                self.assertEqual(sdl.SDL_JoystickSetVirtualButton(handles[slot],0,value),0)
                sdl.SDL_JoystickUpdate()
                app.events()

            def press(slot):
                button(slot,1)
                button(slot,0)

            def steer(slot, value):
                self.assertEqual(sdl.SDL_JoystickSetVirtualAxis(handles[slot],1,value),0)
                sdl.SDL_JoystickUpdate()
                app.events()

            try:
                app.draw()
                for _ in range(3):
                    attach()
                press(0)
                self.assertIsNone(app.match)
                attach()
                for i in range(4):
                    press(i)
                self.assertFalse(app.missing)
                app.draw()
                press(2)
                g = app.match
                self.assertEqual([p.idx for p in g.players if p.joined and not p.bot],list(range(4)))
                self.assertFalse(any(p.bot for p in g.players))
                for i in range(4):
                    steer(i,-32768 if i<2 else 32767)
                app.inputs()
                app.advance(1/60)
                self.assertEqual([p.pos for p in g.players[:4]],list(g.arena.entries[:4]))
                app.draw()
                detach()
                elapsed = g.elapsed
                app.advance(.2)
                app.draw()
                self.assertEqual(g.elapsed,elapsed)
                attach()
                press(3)
                self.assertFalse(app.missing)
                for i in range(4):
                    steer(i,0)
                p = g.players[1]
                p.lives,p.safe = 1,0
                self.assertTrue(g.hurt(p))
                app.advance(1.1)
                press(1)
                self.assertEqual(g.players[1].lives,g.rules['starting_lives'])
                for p in g.players[:4]:
                    p.lives,p.safe = 1,0
                    p.score = (4-p.idx)*100
                    self.assertTrue(g.hurt(p))
                app.advance(11.2)
                self.assertTrue(g.over)
                app.draw()
                self.assertIsNotNone(app.name_entry)
                steer(0,-32768)
                press(0)
                self.assertIn('BAA', str(app.cabinet.high_scores))
                app.advance(16)
                app.draw()
                press(0)
                self.assertIsNot(app.match,g)
                self.assertFalse(app.match.over)
                button(0,1)
                button(1,1)
                app.advance(3.1)
                app.events()
                self.assertIsNone(app.match)
                # Linux can provide identical boards in a different order at boot.
                ids = list(app.pads)
                with patch('four_player.usb_ports', return_value=dict(zip(ids,'dcba'))):
                    app.assigned.clear()
                    app.refresh_pads()
                    self.assertEqual([app.assigned[i] for i in ids],[3,2,1,0])
            finally:
                while handles:
                    detach()
