"""Local WLED output for a dedicated case and four addressable joystick rings."""
import colorsys
import json
from pathlib import Path
import threading
import sys
import time


def lighting_state(app):
    """The cabinet follows the actual displayed wall palette, including tied giants."""
    match = app.match
    if not match or match.over:
        from game import PALETTES
        return PALETTES[app.wall_palette()], ()
    giants = tuple(p.idx for p in match.players
                   if p.lives > 0 and match.active(p, 'Titan'))
    return app.wall_style()[1], giants


def chase(count, seconds, speed):
    # A moving rainbow with a bright leading edge and a tapered tail.
    rgb = bytearray()
    for i in range(count):
        behind = (seconds * speed - i/count) % 1
        level = .60 + .40 * (1 - behind)**2
        rgb.extend(round(v * 255) for v in colorsys.hsv_to_rgb(behind, 1, level))
    return bytes(rgb)


def render(layout, colors, state, seconds, speed):
    case, giants = state
    strips = []
    for zone, count in layout:
        if zone == 'case':
            strips.append(bytes(case) * count)
        else:
            slot = int(zone[1]) - 1
            strips.append(chase(count, seconds, speed) if slot in giants
                          else bytes(colors[slot]) * count)
    return b''.join(strips)


def adalight(rgb):
    high, low = divmod(len(rgb)//3 - 1, 256)
    return b'Ada' + bytes((high, low, high ^ low ^ 0x55)) + rgb


def validate(config):
    if not isinstance(config, dict) or set(config) - {'port','baud','layout','turns_per_second'}:
        raise ValueError('Expected port, layout and optional baud and turns_per_second')
    port = config.get('port')
    if not isinstance(port, str) or not port.startswith(('/dev/serial/by-id/', '/dev/serial/by-path/',
                                                         '/dev/ttyUSB', '/dev/ttyACM')):
        raise ValueError('Choose the WLED USB serial port under /dev/serial/by-id or by-path')
    baud = config.get('baud', 115200)
    if type(baud) is not int or baud not in (115200,230400,460800,500000,576000,921600,1000000,1500000):
        raise ValueError('Use a supported WLED serial baud rate')
    layout = config.get('layout')
    if not isinstance(layout, list) or not all(
            isinstance(row, list) and len(row) == 2 and isinstance(row[0],str)
            and type(row[1]) is int and row[1] >= (1 if row[0]=='case' else 2)
            for row in layout):
        raise ValueError('Enter the actual pixel counts in WLED output order')
    zones = [row[0] for row in layout]
    if (len(zones) != 5 or set(zones) != {'case','P1','P2','P3','P4'} or
            'case' not in (zones[0], zones[-1]) or sum(row[1] for row in layout) > 800):
        raise ValueError('Use four rings and one separate case output, up to 800 pixels total')
    speed = config.get('turns_per_second', 2)
    if type(speed) not in (int,float) or not .1 <= speed <= 4:
        raise ValueError('turns_per_second must be between 0.1 and 4')
    return port, baud, layout, speed


class CabinetLights:
    """One writer, one current state. Slow USB never queues old animations."""
    def __init__(self, settings, colors):
        self.port, self.baud, self.layout, self.speed = settings
        self.colors = colors
        size = 6 + 3 * sum(count for _,count in self.layout)
        self.period = max(1/30, size * 10 / (.80 * self.baud))
        self.state = None
        self.changed = threading.Event()
        self.stop = threading.Event()
        self.thread = threading.Thread(target=self._run, name='wled-usb', daemon=True)
        self.thread.start()

    @classmethod
    def load(cls, directory, colors):
        try:
            config = json.loads((Path(directory)/'wled.json').read_text(encoding='utf-8'))
            return cls(validate(config), colors)
        except FileNotFoundError:
            return None
        except (ValueError, OSError, RecursionError) as exc:
            print('Cabinet lighting disabled:', exc, file=sys.stderr)
            return None

    def update(self, state):
        if state != self.state:
            self.state = state
            self.changed.set()

    def _run(self):
        try:
            import serial
        except ImportError:
            print('USB lights need pyserial. Reinstall the cabinet package.', file=sys.stderr)
            return
        failed = False
        while not self.stop.is_set():
            try:
                with serial.Serial(port=None, baudrate=self.baud, timeout=0,
                                   write_timeout=.5, exclusive=True) as usb:
                    usb.dtr = usb.rts = False
                    usb.port = self.port
                    usb.open()
                    print('WLED serial port open', self.port, self.baud, flush=True)
                    failed = False
                    while not self.stop.is_set():
                        self.changed.clear()
                        state = self.state
                        if state is None:
                            self.changed.wait(.25)
                            continue
                        now = time.monotonic()
                        rgb = render(self.layout, self.colors, state, now, self.speed)
                        frame = adalight(rgb)
                        if usb.write(frame) != len(frame):
                            raise OSError('Incomplete WLED frame')
                        # Stay under the serial line capacity even on repeated changes.
                        self.stop.wait(max(0, self.period - (time.monotonic() - now)))
                        if not state[1]:
                            self.changed.wait(max(0, .4 - self.period))
            except (OSError, ValueError) as exc:
                if not failed:
                    print('WLED USB unavailable, retrying:', exc, file=sys.stderr)
                failed = True
                self.stop.wait(2)

    def close(self):
        self.stop.set()
        self.changed.set()
        self.thread.join(timeout=1)
