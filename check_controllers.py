"""Observe real SDL controller input; never substitutes synthetic test events."""
import argparse
import json
import platform
import time
from pathlib import Path
import pygame as pg
from stations import controller_direction, ControllerDirections, StationBindings
from controller_mapping import ControllerMappings,DEFAULT_MAPPING
from cabinet import data_directory


def observe_controls(record, axes, hats, buttons,mapping=None):
    mapping=mapping or DEFAULT_MAPPING
    observe_direction(record,controller_direction(axes,hats,mapping))
    button=mapping['start_button']
    if button<len(buttons) and buttons[button]:record['observed']['button']=True


def observe_direction(record,direction):
    name={(-1,0):'left',(1,0):'right',(0,-1):'up',(0,1):'down'}.get(direction)
    if name:record['observed'][name]=True


def observe_event(record,event,directions,mapping=None):
    """Include taps between polls, using exactly the game's input mapping."""
    iid=event.instance_id
    mapping=mapping or DEFAULT_MAPPING
    if event.type==pg.JOYAXISMOTION:
        record.setdefault('raw_axes',{})[str(event.axis)]=round(event.value,4)
        ranges=record.setdefault('axis_ranges',{})
        low,high=ranges.get(str(event.axis),(event.value,event.value))
        ranges[str(event.axis)]=[round(min(low,event.value),4),round(max(high,event.value),4)]
        record['last_axis']=f'A{event.axis}:{event.value:+.2f}'
        observe_direction(record,directions.axis(iid,event.axis,event.value,mapping))
    elif event.type==pg.JOYHATMOTION:
        record.setdefault('raw_hats',{})[str(event.hat)]=event.value
        observe_direction(record,directions.hat(iid,event.hat,event.value,mapping))
    elif event.type==pg.JOYBUTTONDOWN:
        record['last_button_number']=event.button+1
        record['button_numbers_seen']=sorted(set(record.get('button_numbers_seen',[]))|{event.button+1})
        if event.button==mapping['start_button']:record['observed']['button']=True


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--expected',type=int,choices=range(1,9),default=8)
    parser.add_argument('--seconds',type=int,default=120)
    parser.add_argument('--output',default='controller_check_results.json')
    parser.add_argument('--mapping',help='Controller mapping JSON (default: cabinet data folder)')
    parser.add_argument('--station',type=int,choices=range(1,9),help='Test one board using this station override')
    args=parser.parse_args()
    if args.station is not None and args.expected!=1:parser.error('--station requires --expected 1')
    mapping_path=Path(args.mapping) if args.mapping else data_directory()/'controller-mapping.json'
    mappings=ControllerMappings(mapping_path)
    pg.init(); screen=pg.display.set_mode((1050,620)); pg.display.set_caption('Neon Nibblers controller verification')
    font=pg.font.Font(None,27); clock=pg.time.Clock()
    active={}; records=[]; changes=[];directions=ControllerDirections();bindings=StationBindings()
    def mapping_for(iid,joy):
        station=args.station-1 if args.station is not None else bindings.by_instance.get(iid)
        return mappings.for_device(joy,station)
    def attach(index):
        try:
            joy=pg.joystick.Joystick(index); iid=joy.get_instance_id()
            if iid in active:return
            record={'name':joy.get_name(),'guid':joy.get_guid(),'instance_id':iid,
                    'axes':joy.get_numaxes(),'hats':joy.get_numhats(),'buttons':joy.get_numbuttons(),
                    'observed':dict.fromkeys(('left','right','up','down','button'),False)}
        except pg.error:return
        records.append(record); active[iid]=(joy,record)
        bindings.sync({i:pair[0] for i,pair in active.items()})
    for i in range(pg.joystick.get_count()): attach(i)
    start=time.monotonic(); running=True
    while running and time.monotonic()-start<args.seconds:
        for event in pg.event.get():
            if event.type==pg.QUIT or event.type==pg.KEYDOWN and event.key==pg.K_ESCAPE: running=False
            elif event.type==pg.JOYDEVICEADDED:
                attach(event.device_index); changes.append({'action':'attached','seconds':round(time.monotonic()-start,2)})
            elif event.type==pg.JOYDEVICEREMOVED:
                active.pop(event.instance_id,None); changes.append({'action':'removed','seconds':round(time.monotonic()-start,2)})
                directions.sync(active)
                bindings.sync({i:pair[0] for i,pair in active.items()})
            elif event.type in (pg.JOYAXISMOTION,pg.JOYHATMOTION,pg.JOYBUTTONDOWN):
                if event.instance_id in active:
                    joy,record=active[event.instance_id]
                    observe_event(record,event,directions,mapping_for(event.instance_id,joy))
        screen.fill((8,12,21))
        lines=['Move each stick / D-pad four ways; press its configured Start (default button 1).',
               f'Expected: {args.expected} | Connected: {len(active)} | Escape saves and exits.',
               'This observes device input. It does not certify gameplay or eight humans.','']
        for iid,(joy,record) in list(active.items()):
            try:
                mapping=mapping_for(iid,joy);record['mapping']=mapping
                record['station']=args.station if args.station is not None else (bindings.by_instance[iid]+1 if iid in bindings.by_instance else None)
                observe_direction(record,directions.poll(iid,joy,mapping))
                button=mapping['start_button']
                if button<joy.get_numbuttons() and joy.get_button(button):record['observed']['button']=True
            except pg.error:
                active.pop(iid,None);directions.sync(active)
                bindings.sync({i:pair[0] for i,pair in active.items()})
                changes.append({'action':'unavailable_during_read','instance_id':iid,
                                'seconds':round(time.monotonic()-start,2)})
                continue
            marks='  '.join(('Start' if k=='button' else k)+(' OK' if v else ' --') for k,v in record['observed'].items())
            raw=f" B{record.get('last_button_number','--')} {record.get('last_axis','')}"
            lines.append(f"P{record['station'] or '?'} "+record['name'][:17]+'  '+marks+raw)
            if record['station'] is None:record['pairing_required']=True
        if not active: lines.append('No SDL controllers detected. Connect the controllers to this computer.')
        if mappings.error:lines.append(mappings.error[:90])
        for i,line in enumerate(lines): screen.blit(font.render(line,True,(225,232,244)),(22,24+i*39))
        pg.display.flip(); clock.tick(30)
    verified=[r for _,r in active.values() if all(r['observed'].values()) and r.get('station') is not None]
    result={'platform':platform.system(),'expected_controllers':args.expected,'connected_at_end':len(active),
            'controllers_with_all_inputs_observed':len(verified),'input_check_passed':not mappings.error and len(verified)>=args.expected,
            'physical_hardware_confirmation_required':True,'devices':records,'hotplug_events':changes,
            'mapping_file':str(mapping_path),'mapping_error':mappings.error,'default_input_mapping':DEFAULT_MAPPING,
            'elapsed_seconds':round(time.monotonic()-start,2)}
    Path(args.output).write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2)); pg.quit()


if __name__=='__main__': main()
