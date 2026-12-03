"""Input mapping, fast taps and disconnect races; not physical-device proof."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import tempfile
import ctypes
import json
import unittest
from pathlib import Path
from collections import defaultdict
from unittest.mock import patch
import pygame as pg
from cabinet import CabinetStore
from game import App,Match
from stations import ControllerDirections,StationBindings,controller_direction
from check_controllers import observe_controls,observe_event
from controller_mapping import ControllerMappings,DEFAULT_MAPPING


class Pad:
    def __init__(self,iid=50,guid='pad',axes=(0,0),hats=()):
        self.iid=iid;self.guid=guid;self.axes=axes;self.hats=hats
    def get_instance_id(self):return self.iid
    def get_guid(self):return self.guid
    def get_numaxes(self):return len(self.axes)
    def get_numhats(self):return len(self.hats)
    def get_axis(self,i):return self.axes[i]
    def get_hat(self,i):return self.hats[i]


class ControllerReview(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.app=App(cabinet=CabinetStore(self.tmp.name));self.addCleanup(pg.quit)
        pg.event.clear();self.app.match=Match(2,0,seed=81)
        self.app.match.items.clear();self.app.match.foes.clear()
        self.app.pads={50:Pad(),60:Pad(60,'other')}
        self.app.bindings=StationBindings();self.app.bindings.sync(self.app.pads)
        for p,pos in zip(self.app.match.players,((10,1),(20,1))):
            p.pos=pos;p.entry=p.safe=p.clock=0;p.direction=p.wanted=(0,0)

    def poll(self):
        with patch.object(pg.key,'get_pressed',return_value=defaultdict(bool)):self.app.inputs()

    def test_primary_mapping_deadzone_hat_precedence_and_cardinal_diagonal(self):
        self.assertIsNone(controller_direction((.35,-.35)))
        self.assertEqual(controller_direction((.351,0)),(1,0))
        self.assertEqual(controller_direction((1,.8)),(1,0))
        self.assertEqual(controller_direction((1,1)),(0,1))
        self.assertEqual(controller_direction((1,0),[(0,1)]),(0,-1))
        self.assertIsNone(controller_direction((0,0,1,1),[(0,0),(1,0)]))

    def test_axis_tap_and_release_between_polls_reaches_legal_edge(self):
        a=self.app
        a.events([pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=0,value=1.),
                  pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=0,value=0.)])
        self.poll();self.assertEqual(a.pending_turns,{0:(1,0)})
        a.advance(.2)
        self.assertEqual(a.match.players[0].pos,(11,1));self.assertNotIn(0,a.pending_turns)

    def test_simultaneous_hat_taps_are_independent(self):
        a=self.app
        events=[]
        for iid,value in ((50,(1,0)),(60,(-1,0))):
            events.extend([pg.event.Event(pg.JOYHATMOTION,instance_id=iid,hat=0,value=value),
                           pg.event.Event(pg.JOYHATMOTION,instance_id=iid,hat=0,value=(0,0))])
        a.events(events);self.poll();a.advance(.2)
        self.assertEqual([p.pos for p in a.match.players],[(11,1),(19,1)])

    def test_secondary_controls_never_queue_gameplay_turn(self):
        self.app.events([pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=2,value=1.),
                         pg.event.Event(pg.JOYHATMOTION,instance_id=50,hat=1,value=(1,0))])
        self.assertFalse(self.app.pending_turns)

    def test_diagnostic_requires_gameplay_start_button_and_primary_dpad(self):
        record={'observed':dict.fromkeys(('left','right','up','down','button'),False)}
        observe_controls(record,(0,0,1,1),[(0,0),(1,0)],[0,1])
        self.assertFalse(any(record['observed'].values()))
        directions=ControllerDirections()
        observe_event(record,pg.event.Event(pg.JOYBUTTONDOWN,instance_id=50,button=3),directions)
        self.assertFalse(record['observed']['button']);self.assertEqual(record['last_button_number'],4)
        for axes in ((-.4,0),(.4,0),(0,-.4),(0,.4)):observe_controls(record,axes,[],[0])
        observe_event(record,pg.event.Event(pg.JOYBUTTONDOWN,instance_id=50,button=0),directions)
        self.assertTrue(all(record['observed'].values()))

    def test_diagnostic_observes_quick_taps_before_neutral(self):
        record={'observed':dict.fromkeys(('left','right','up','down','button'),False)}
        d=ControllerDirections()
        for value in (1.,0.):
            observe_event(record,pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=0,value=value),d)
        self.assertTrue(record['observed']['right'])

    def test_unplug_between_events_and_poll_keeps_app_and_station_alive(self):
        a=self.app;a.pending_turns[0]=(1,0)
        with patch.object(a.pads[50],'get_axis',side_effect=pg.error('device disconnected')),\
             patch.object(pg.joystick,'get_count',return_value=0):self.poll()
        self.assertTrue(a.running);self.assertFalse(a.pads);self.assertNotIn(0,a.pending_turns)
        self.assertEqual(a.bindings.reserved,{0:'pad',1:'other'})
        self.assertEqual(a.controller_status()['missing'],2)

    def test_focus_loss_drops_taps_until_focus_returns(self):
        a=self.app;a.pending_turns[0]=(1,0)
        event=pg.event.Event(pg.JOYHATMOTION,instance_id=50,hat=0,value=(-1,0))
        a.events([pg.event.Event(pg.WINDOWFOCUSLOST),event]);self.poll()
        self.assertFalse(a.pending_turns)
        a.events([pg.event.Event(pg.WINDOWFOCUSGAINED),event])
        self.assertEqual(a.pending_turns,{0:(-1,0)})

    def test_operator_and_name_entry_do_not_queue_gameplay_motion(self):
        for menu in ('operator_open','name_entry'):
            setattr(self.app,menu,True)
            self.app.events([pg.event.Event(pg.JOYHATMOTION,instance_id=50,hat=0,value=(1,0))])
            self.assertFalse(self.app.pending_turns)
            setattr(self.app,menu,None if menu=='name_entry' else False)

    def test_repeated_reconnect_has_bounded_identity_history_and_survivor_slot(self):
        b=StationBindings();b.sync({1:Pad(1,'A'),2:Pad(2,'B')})
        for iid in range(10,110):
            b.sync({2:Pad(2,'B')});b.sync({2:Pad(2,'B'),iid:Pad(iid,'A')})
            self.assertEqual(b.by_instance,{2:1,iid:0});self.assertFalse(b.disconnected)
        b.sync({2:Pad(2,'B')})
        self.assertEqual(len(b.disconnected),1)

    def mappings(self,value):
        path=Path(self.tmp.name)/'controller-mapping.json'
        path.write_text(json.dumps(value),encoding='utf-8')
        return ControllerMappings(path)

    def test_mapping_overrides_and_invalid_file_fall_back_atomically(self):
        mapping=self.mappings({'default':{'start_button':7},'devices':{'pad':{'axes':[2,3]}},
                               'stations':{'2':{'start_button':5,'invert_x':True}}})
        self.assertFalse(mapping.error)
        self.assertEqual(mapping.for_device(Pad(),0)['start_button'],7)
        self.assertEqual(mapping.for_device(Pad(),0)['axes'],[2,3])
        self.assertEqual(mapping.for_device(Pad(),1)['start_button'],5)
        for invalid in ({'axes':[1,1]},{'axes':[-1,0]},{'start_button':True},{'hat':8},
                        {'deadzone':float('nan')},{'invert_x':1},{'unknown':3}):
            broken=self.mappings({'default':{'start_button':7},'devices':{'pad':invalid}})
            self.assertTrue(broken.error)
            self.assertEqual(broken.for_device(Pad()),DEFAULT_MAPPING)

    def test_alternate_axes_hat_and_start_reach_gameplay_without_rewiring(self):
        a=self.app;a.controller_mappings=self.mappings({'default':{'axes':[2,3],'hat':1,'start_button':5}})
        a.match=None
        with patch.object(a,'prepare_mazes'):
            a.events([pg.event.Event(pg.JOYBUTTONDOWN,instance_id=50,button=0)])
            self.assertIsNone(a.match)
            a.events([pg.event.Event(pg.JOYBUTTONDOWN,instance_id=50,button=5)])
        self.assertEqual(a.match.count,1)
        a.events([pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=2,value=-1.),
                  pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=2,value=0.)])
        self.poll();self.assertEqual(a.pending_turns[0],(-1,0))
        a.events([pg.event.Event(pg.JOYHATMOTION,instance_id=50,hat=1,value=(0,1))])
        self.assertEqual(a.pending_turns[0],(0,-1))

    def test_same_guid_station_mapping_and_pairing_use_target_start(self):
        a=self.app;a.match=None;a.pads={50:Pad(),60:Pad(60,'pad')}
        a.bindings=StationBindings();a.bindings.sync(a.pads)
        a.controller_mappings=self.mappings({'stations':{'8':{'start_button':9}}})
        a.pair_station=7
        a.events([pg.event.Event(pg.JOYBUTTONDOWN,instance_id=60,button=0)])
        self.assertEqual(a.pair_station,7)
        a.events([pg.event.Event(pg.JOYBUTTONDOWN,instance_id=60,button=9)])
        self.assertIsNone(a.pair_station);self.assertEqual(a.bindings.by_instance,{50:0,60:7})

    def test_diagnostic_uses_selected_mapping_and_reports_unmapped_raw_controls(self):
        mapping=self.mappings({'default':{'axes':[2,3],'hat':None,'start_button':6}}).for_device(Pad())
        record={'observed':dict.fromkeys(('left','right','up','down','button'),False)}
        d=ControllerDirections()
        observe_event(record,pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=0,value=1.),d,mapping)
        self.assertFalse(any(record['observed'].values()));self.assertEqual(record['raw_axes'],{'0':1.})
        observe_event(record,pg.event.Event(pg.JOYAXISMOTION,instance_id=50,axis=3,value=-1.),d,mapping)
        observe_event(record,pg.event.Event(pg.JOYBUTTONDOWN,instance_id=50,button=6),d,mapping)
        self.assertTrue(record['observed']['up']);self.assertTrue(record['observed']['button'])

    def test_eight_real_sdl_virtual_handles_deliver_start_and_short_taps(self):
        # Uses actual SDL-generated events, not pygame.event.post. Still virtual
        # hardware: this cannot certify a USB pad, its mapping or a human press.
        if pg.joystick.get_count():self.skipTest('Do not mix synthetic devices with connected hardware')
        package=Path(pg.__file__).resolve().parent
        libraries=([package/'SDL2.dll'] if os.name=='nt' else
                   list(package.parent.glob('pygame*.libs/libSDL2-2*.so*')))
        if not libraries or not libraries[0].exists():self.skipTest('Bundled SDL2 library unavailable')
        sdl=ctypes.CDLL(str(libraries[0]))
        sdl.SDL_JoystickOpen.argtypes=[ctypes.c_int];sdl.SDL_JoystickOpen.restype=ctypes.c_void_p
        sdl.SDL_JoystickClose.argtypes=[ctypes.c_void_p]
        sdl.SDL_JoystickSetVirtualAxis.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_int16]
        sdl.SDL_JoystickSetVirtualButton.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_uint8]
        indices=[];handles=[]
        try:
            for _ in range(8):
                index=sdl.SDL_JoystickAttachVirtual(1,4,8,1)
                self.assertGreaterEqual(index,0);indices.append(index)
                handle=sdl.SDL_JoystickOpen(index);self.assertTrue(handle);handles.append(handle)
            a=self.app;a.match=None;a.bindings=StationBindings();a.refresh_pads()
            a.controller_mappings=self.mappings({'default':{'axes':[2,3],'hat':None,'start_button':7,'invert_x':True}})
            a.cabinet.settings['fill_bots']=False
            pg.event.clear()
            for handle in handles:self.assertEqual(sdl.SDL_JoystickSetVirtualButton(handle,7,1),0)
            sdl.SDL_JoystickUpdate()
            with patch.object(a,'prepare_mazes'):a.events()
            self.assertEqual(a.match.count,8)
            for index,handle in enumerate(handles):
                self.assertEqual(sdl.SDL_JoystickSetVirtualAxis(handle,2,32767 if index%2==0 else -32768),0)
            sdl.SDL_JoystickUpdate();events=pg.event.get()
            for handle in handles:self.assertEqual(sdl.SDL_JoystickSetVirtualAxis(handle,2,0),0)
            sdl.SDL_JoystickUpdate();events.extend(pg.event.get())
            a.events(events);self.poll()
            self.assertEqual(a.pending_turns,{i:((-1,0) if i%2==0 else (1,0)) for i in range(8)})
        finally:
            for handle in handles:sdl.SDL_JoystickClose(handle)
            for index in reversed(indices):sdl.SDL_JoystickDetachVirtual(index)
            pg.event.pump()


if __name__=='__main__':unittest.main()
