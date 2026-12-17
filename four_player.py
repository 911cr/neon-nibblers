"""Dedicated four-station arcade session. No desktop menus or synthetic players."""
import argparse
import ctypes
from pathlib import Path
import pygame as pg
from cabinet import cabinet_session
from cabinet_lights import CabinetLights, lighting_state
from game import App, COLORS, W, H, muncher, load_tuning, Match, TOP, OX

SLOTS = set(range(4))
MINT = (92, 244, 204)
ICE = (183, 207, 240)


def usb_ports():
    """Match SDL IDs to physical USB sockets. Model GUIDs cannot identify twins."""
    libs = Path(pg.__file__).resolve().parent.parent.glob('pygame*.libs/libSDL2-2*.so*')
    ports = {}
    try:
        sdl = ctypes.CDLL(str(next(libs)))
        path_for = sdl.SDL_JoystickPathForIndex
        path_for.restype = ctypes.c_char_p
        for index in range(pg.joystick.get_count()):
            iid = sdl.SDL_JoystickGetDeviceInstanceID(index)
            path = path_for(index)
            if not path or not path.startswith(b'/dev/input/event'):
                continue
            node = Path('/sys/class/input') / Path(path.decode()).name / 'device'
            for parent in node.resolve().parents:
                if (parent / 'idVendor').exists() and (parent / 'devpath').exists():
                    ports[iid] = str(parent)
                    break
    except (AttributeError, OSError, StopIteration):
        pass  # The on-screen Start sequence also works with non-USB devices.
    return ports


class FourPlayer(App):
    def __init__(self, cabinet):
        self.ports = {}
        self.assigned = {}
        self.held = set()
        self.reset_time = 0
        self.entry_left = 15
        self.results_time = 0
        super().__init__(cabinet=cabinet, cabinet_mode=True)
        self.count = 4
        self.theme = 0
        self.palette_override = 4
        self.untimed = True
        self.cabinet.settings.update(free_play=True, fill_bots=False, match_seconds=0,
                                     attract_sound=False)
        self.tuning = load_tuning(Path(__file__).with_name('tuning.keyboard-playtest.json'))
        self.title = pg.font.Font(None, 108)
        self.medium = pg.font.Font(None, 38)
        self.match = Match(4, self.theme, rules=self.match_rules(), tuning=self.tuning)
        self.prepare_mazes()
        self.match = None
        self.backdrop = pg.Surface((W, H))
        self.backdrop.blit(next(iter(self.backgrounds.values())), (OX, TOP))
        self.backdrop.fill((58, 72, 96), special_flags=pg.BLEND_RGB_MULT)
        self.lights = CabinetLights.load(cabinet.directory, COLORS)

    def run(self, frames=0):
        try:
            super().run(frames)
        finally:
            if self.lights:
                self.lights.close()

    @property
    def missing(self):
        return SLOTS - set(self.assigned.values())

    def refresh_pads(self):
        super().refresh_pads()
        self.held.clear()
        self.reset_time = 0
        self.assigned = {i:s for i,s in self.assigned.items() if i in self.pads}
        paths = usb_ports()
        # Wait for all four before ordering sockets so discovery order is irrelevant.
        if not self.ports and not self.assigned and len(self.pads) == 4:
            if len({paths[i] for i in self.pads if i in paths}) == 4:
                self.ports = {port:s for s,port in enumerate(sorted(paths[i] for i in self.pads))}
        for i in self.pads:
            slot = self.ports.get(paths.get(i))
            if slot in self.missing:
                self.assigned[i] = slot
        self.bindings.by_instance = self.assigned.copy()
        if self.missing and hasattr(self, 'pending_turns'):
            self.pending_turns.clear()

    def controller_status(self):
        return dict(actual=len(self.assigned), expected=4, missing=len(self.missing),
                    disconnected=bool(self.missing), simulated=False)

    def prompt(self):
        if len(self.pads) < 4:
            return f'Connect four USB controllers   /   {len(self.pads)} of 4 detected'
        if self.missing:
            return f'Press START on P{min(self.missing)+1} to assign that joystick'
        return 'Press any START to play'

    def inputs(self):
        if self.missing or not self.input_focused or self.match.over:
            return
        for iid, slot in self.assigned.items():
            joy = self.pads[iid]
            try:
                direction = self.controller_directions.poll(
                    iid, joy, self.controller_mappings.for_device(joy, slot))
            except pg.error:
                self.refresh_pads()
                return
            if direction:
                self.match.players[slot].wanted = direction

    def events(self, events=None):
        if self.match and (self.reset_time >= 3 or self.results_time >= 12):
            self.save_result()
            self.match = self.name_entry = None
            self.held.clear()
            self.reset_time = self.results_time = self.idle_time = 0
        for e in pg.event.get() if events is None else events:
            # A keyboard-free Wayland seat may never receive keyboard focus.
            # This single-app session exclusively uses joystick events.
            if e.type in (pg.QUIT, pg.JOYDEVICEADDED, pg.JOYDEVICEREMOVED):
                super().events([e])
                continue
            iid = getattr(e, 'instance_id', None)
            if not self.input_focused or iid not in self.pads:
                continue
            slot = self.assigned.get(iid)
            mapping = self.controller_mappings.for_device(
                self.pads[iid], slot if slot is not None else min(self.missing, default=0))
            start = e.type in (pg.JOYBUTTONDOWN, pg.JOYBUTTONUP) and e.button == mapping['start_button']
            if self.missing:
                if start and e.type == pg.JOYBUTTONDOWN and slot is None and len(self.pads) >= 4:
                    self.assigned[iid] = min(self.missing)
                    self.bindings.by_instance = self.assigned.copy()
                continue
            if slot is None:
                continue
            if start and e.type == pg.JOYBUTTONUP:
                self.held.discard(slot)
                continue
            if self.name_entry:
                entry = self.name_entry
                if slot + 1 != entry['rows'][entry['index']]['player_id']:
                    continue
                direction = None
                if e.type == pg.JOYAXISMOTION:
                    direction = self.controller_directions.axis(iid, e.axis, e.value, mapping)
                elif e.type == pg.JOYHATMOTION:
                    direction = self.controller_directions.hat(iid, e.hat, e.value, mapping)
                key = pg.K_RETURN if start else {
                    (1,0): pg.K_RIGHT, (-1,0): pg.K_LEFT,
                    (0,-1): pg.K_UP, (0,1): pg.K_DOWN}.get(direction)
                if key:
                    self.name_entry_event(pg.event.Event(pg.KEYDOWN, key=key))
                    self.entry_left = 15
            elif start:
                if not self.match or self.match.over:
                    self.held.clear()
                    self.reset_time = self.results_time = 0
                    self.entry_left = 15
                    if self.start():
                        self.held.add(slot)
                else:
                    self.held.add(slot)
                    self.station_action(slot)
            elif self.match and e.type in (pg.JOYAXISMOTION, pg.JOYHATMOTION):
                super().events([e])

    def advance(self, dt):
        if self.missing or not self.input_focused:
            return []
        self.reset_time = self.reset_time + dt if {0,1} <= self.held else 0
        if self.name_entry:
            self.entry_left -= dt
            if self.entry_left <= 0:
                self.name_entry = None
        elif self.match.over:
            self.results_time += dt
        return super().advance(dt)

    def center_text(self, text, x, y, font, color):
        surface = font.render(text, True, color)
        self.canvas.blit(surface, surface.get_rect(center=(x,y)))

    def draw(self, dt=1/60):
        if self.match:
            return super().draw(dt)
        self.canvas.blit(self.backdrop, (0,0))
        pg.draw.rect(self.canvas, (5,10,25), (132,104,1016,512), border_radius=32)
        pg.draw.rect(self.canvas, (53,84,157), (132,104,1016,512), 2, border_radius=32)
        self.center_text('F O U R    P L A Y E R S      /      F R E E    P L A Y', 640,152,self.font,MINT)
        self.center_text('NEON NIBBLERS',640,231,self.title,(248,249,255))
        for slot in range(4):
            x = 328 + 208*slot
            color = COLORS[slot]
            muncher(self.canvas, (x,340), color, (1,0) if slot<2 else (-1,0), self.idle_time, 40)
            self.center_text(f'P{slot+1}', x,409,self.medium,color)
            label = 'PUSH UP' if slot < 2 else 'PUSH DOWN'
            self.center_text('WAITING' if slot in self.missing else label,x,442,self.small,ICE)
        self.center_text(self.prompt(),640,518,self.medium,(255,223,89) if self.missing else MINT)
        self.center_text(self.status_notice or 'Hold P1 and P2 START for 3 seconds to return here',
                         640,568,self.small,ICE)
        self.present()

    def present(self):
        if self.lights:
            self.lights.update(lighting_state(self))
        if self.match:
            if self.missing:
                self.overlay('GAME PAUSED', self.prompt())
            elif self.reset_time > .45:
                self.overlay('RETURN TO LOBBY', 'Keep holding both START buttons or release to cancel')
        super().present()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--data-dir', required=True)
    with cabinet_session(parser.parse_args().data_dir) as profile:
        app = FourPlayer(profile)
        print('Cabinet ready', pg.display.get_driver(), pg.display.get_window_size(),
              'audio', pg.mixer.get_init(), flush=True)
        app.run()
