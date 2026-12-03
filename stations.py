"""Session-stable input ownership. Never renumber a surviving controller."""
from enum import Enum
from controller_mapping import DEFAULT_MAPPING

CONTROLLER_DEADZONE = .35


def controller_direction(axes=(), hats=(),mapping=None):
    """Four-way raw input using the configured axes, hat and deadzone."""
    mapping=mapping or DEFAULT_MAPPING
    x,y=(axes[i] if i is not None and i<len(axes) else 0 for i in mapping['axes'])
    hat=mapping['hat']
    if hat is not None and hat<len(hats) and any(hats[hat]):x,y=hats[hat][0],-hats[hat][1]
    if mapping['invert_x']:x=-x
    if mapping['invert_y']:y=-y
    if max(abs(x),abs(y))<=mapping['deadzone']:return None
    return (1 if x>0 else -1,0) if abs(x)>abs(y) else (0,1 if y>0 else -1)


class ControllerDirections:
    """Keep meaningful queued taps even when a stick centers before polling."""
    def __init__(self):self.axes={};self.hats={}

    def clear(self):self.axes.clear();self.hats.clear()

    def sync(self,devices):
        for values in (self.axes,self.hats):
            for iid in set(values)-set(devices):values.pop(iid,None)

    def axis(self,iid,index,value,mapping=None):
        mapping=mapping or DEFAULT_MAPPING
        if index not in mapping['axes']:return None
        axes=self.axes.setdefault(iid,[]);hats=self.hats.get(iid,[])
        old=controller_direction(axes,hats,mapping)
        axes.extend([0.]*(index+1-len(axes)));axes[index]=value
        new=controller_direction(axes,hats,mapping)
        return new if abs(value)>mapping['deadzone'] and new!=old else None

    def hat(self,iid,index,value,mapping=None):
        mapping=mapping or DEFAULT_MAPPING
        if index!=mapping['hat']:return None
        axes=self.axes.get(iid,());hats=self.hats.setdefault(iid,[])
        old=controller_direction(axes,hats,mapping)
        hats.extend([(0,0)]*(index+1-len(hats)));hats[index]=tuple(value)
        new=controller_direction(axes,hats,mapping)
        return new if any(value) and new!=old else None

    def poll(self,iid,joy,mapping=None):
        # Let the caller handle SDL errors and refresh the connected roster.
        mapping=mapping or DEFAULT_MAPPING
        requested=[i for i in mapping['axes'] if i is not None]
        axes=[0.]*(max(requested,default=-1)+1);count=joy.get_numaxes()
        for i in requested:
            if i<count:axes[i]=joy.get_axis(i)
        hat=mapping['hat'];hats=[(0,0)]*(hat+1) if hat is not None else []
        if hat is not None and hat<joy.get_numhats():hats[hat]=joy.get_hat(hat)
        self.axes[iid]=axes;self.hats[iid]=hats
        return controller_direction(axes,hats,mapping)


def device_guid(joy):
    try:return joy.get_guid() if hasattr(joy,'get_guid') else ''
    except RuntimeError:return ''  # SDL device can disappear between events.


class Phase(str, Enum):
    ATTRACT = 'attract'
    PLAYING = 'playing'
    CONTINUE = 'continue'
    PAUSED = 'paused'
    GUIDE = 'guide'
    RESULTS = 'results'


def phase_for(match, guide=False):
    if guide: return Phase.GUIDE
    if match is None: return Phase.ATTRACT
    if match.over: return Phase.RESULTS
    if match.paused: return Phase.PAUSED
    if getattr(match,'continues',None) and match.continues.active and not any(p.joined and p.lives>0 for p in match.players):return Phase.CONTINUE
    return Phase.PLAYING


class StationBindings:
    """Live SDL instance IDs own stations; lost stations remain reserved.

    A unique GUID can reclaim a disconnected station. Identical controllers
    require explicit pairing, because a GUID identifies a model, not a unit.
    No claim of persistent physical identity is made without a serial number.
    """
    def __init__(self):
        self.by_instance = {}
        self.guids = {}
        self.reserved = {}
        self.disconnected = {}

    def sync(self, devices):
        for iid in set(self.by_instance)-set(devices):
            slot=self.by_instance.pop(iid)
            self.reserved[slot]=self.guids.pop(iid, '')
            self.disconnected[iid]=slot
        current_guids={iid:device_guid(joy) for iid,joy in devices.items()}
        for iid,joy in devices.items():
            if iid in self.by_instance: continue
            guid=current_guids[iid]
            matches=[s for s,g in self.reserved.items() if guid and g==guid]
            same_live=guid in self.guids.values()
            same_new=sum(g==guid for g in current_guids.values())>1
            previous=self.disconnected.get(iid)
            if previous is not None and previous in self.reserved:
                slot=previous
            elif len(matches)==1 and not same_live and not same_new:
                slot=matches[0]
            elif matches:
                continue  # ambiguous reconnect: ask for explicit station pairing
            else:
                free=set(range(8))-set(self.by_instance.values())-set(self.reserved)
                if not free: continue
                slot=min(free)
            self.bind(iid,slot,guid)

    def bind(self, iid, slot, guid=''):
        if slot not in range(8): raise ValueError('Station must be 0..7')
        if any(i!=iid and s==slot for i,s in self.by_instance.items()):
            return False
        old=self.by_instance.get(iid)
        if old is not None and old!=slot: self.reserved.pop(old,None)
        self.by_instance[iid]=slot; self.guids[iid]=guid
        self.disconnected.pop(iid,None)
        for lost,station in list(self.disconnected.items()):
            if station==slot:self.disconnected.pop(lost,None)
        self.reserved.pop(slot,None)
        return True

    def device_for(self, slot, devices):
        return next((devices[i] for i,s in self.by_instance.items()
                     if s==slot and i in devices),None)
