"""Validated raw-joystick mapping; never infer wiring from a chipset VID/PID."""
import json
import math
from pathlib import Path

DEFAULT_MAPPING={'axes':[0,1],'hat':0,'start_button':0,'deadzone':.35,
                 'invert_x':False,'invert_y':False}


def validate_mapping(value):
    if not isinstance(value,dict) or set(value)-set(DEFAULT_MAPPING):
        raise ValueError('Unknown controller mapping field')
    result=dict(value)
    if 'axes' in result:
        axes=result['axes']
        if (not isinstance(axes,list) or len(axes)!=2 or
            any(a is not None and (type(a) is not int or not 0<=a<16) for a in axes)):
            raise ValueError('axes must contain two indices 0..15 or null')
        if axes[0] is not None and axes[0]==axes[1]:raise ValueError('X and Y axes must differ')
    if 'hat' in result and result['hat'] is not None and (type(result['hat']) is not int or not 0<=result['hat']<8):
        raise ValueError('hat must be 0..7 or null')
    if 'start_button' in result and (type(result['start_button']) is not int or not 0<=result['start_button']<128):
        raise ValueError('start_button must be 0..127')
    if 'deadzone' in result and (type(result['deadzone']) not in (int,float) or
            not math.isfinite(result['deadzone']) or not 0<=result['deadzone']<1):
        raise ValueError('deadzone must be between 0 inclusive and 1 exclusive')
    for name in ('invert_x','invert_y'):
        if name in result and type(result[name]) is not bool:raise ValueError(name+' must be true or false')
    return result


class ControllerMappings:
    """Defaults, model GUID and finally station-specific wiring overrides."""
    def __init__(self,path=None):
        self.default={};self.devices={};self.stations={};self.error=''
        if path is None:return
        try:
            raw=json.loads(Path(path).read_text(encoding='utf-8'))
            if not isinstance(raw,dict) or set(raw)-{'default','devices','stations'}:
                raise ValueError('Expected default, devices and stations objects')
            default=validate_mapping(raw.get('default',{}))
            devices=raw.get('devices',{});stations=raw.get('stations',{})
            if not isinstance(devices,dict) or len(devices)>128:raise ValueError('Invalid devices object')
            if not isinstance(stations,dict) or set(stations)-set(map(str,range(1,9))):
                raise ValueError('Station keys must be 1..8')
            if any(not key or len(key)>128 for key in devices):raise ValueError('Invalid device GUID')
            devices={key:validate_mapping(value) for key,value in devices.items()}
            stations={key:validate_mapping(value) for key,value in stations.items()}
            self.default=default;self.devices=devices;self.stations=stations
        except FileNotFoundError:pass
        except (OSError,ValueError,TypeError) as error:
            self.error=f'Controller mapping ignored: {error}. Default controls are active.'

    def for_device(self,joy,station=None):
        try:guid=joy.get_guid() if hasattr(joy,'get_guid') else ''
        except RuntimeError:guid=''
        result=dict(DEFAULT_MAPPING);result.update(self.default)
        result.update(self.devices.get(guid,{}))
        if station is not None:result.update(self.stations.get(str(station+1),{}))
        return result
