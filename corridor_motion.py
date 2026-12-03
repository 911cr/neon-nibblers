"""Original constant-speed presentation along ordered corridor waypoints.

This module changes no simulation state and does not infer routes through walls.
Callers reset tracks when externally replacing their published visual position.
"""
from collections import deque
import math

_EPS = 1e-7


def _delta(start, end, period):
    result = []
    for index in range(2):
        value = end[index] - start[index]
        wrap = period[index] if period else None
        if wrap:
            value = (value + wrap / 2) % wrap - wrap / 2
        result.append(value)
    return tuple(result)


def _axis(delta):
    return abs(delta[0]) <= _EPS or abs(delta[1]) <= _EPS


class CorridorTrack:
    """Follow logical targets with bounded, axis-aligned visual motion.

    ``period=(width, None)`` enables horizontal tunnel wrapping. Axis-aligned
    logical jumps up to ``max_jump`` are permitted (including gate entries);
    diagonal or larger jumps reset immediately. A paused sample queues nothing.
    """

    def __init__(self, position, cell_size=20, max_jump=None):
        self.max_jump = 3 * cell_size if max_jump is None else max_jump
        self.reset(position)

    def reset(self, position):
        self.position = tuple(map(float, position))
        self.direction = (0, 0)
        self._last_target = self.position
        self._last_direction = (0., 0.)
        self._waypoints = deque()
        self._settled_route = None

    @property
    def remaining_path(self):
        """Read-only presentation route; never grants additional hit range."""
        return (self.position, *(self._settled_route if self._settled_route is not None else self._waypoints))

    def checkpoint(self):
        """Small immutable checkpoint for fixed-step contact clipping."""
        return (self.position,self.direction,self._last_target,
                self._last_direction,tuple(self._waypoints),self._settled_route)

    def pending_distance(self,period=None):
        """Distance still owed to published movement targets.

        Recovery can displace a body behind its published cell. That return
        route is movement debt too; ignoring it permits invisible future cells.
        """
        points=self.remaining_path
        return sum(math.hypot(*_delta(a,b,period)) for a,b in zip(points,points[1:]))

    def can_redirect(self,target,period=None):
        """A fresh collinear target can release a body settled past its cell."""
        delta=_delta(self.position,target,period)
        path=self._settled_route if self._settled_route is not None else self._waypoints
        if not _axis(delta) or not path:return False
        axis=0 if abs(delta[0])>_EPS else 1
        points=(self.position,*path,target)
        if any(abs(_delta(a,b,period)[1-axis])>_EPS for a,b in zip(points,points[1:])):return False
        first=next((_delta(self.position,p,period) for p in path
                    if math.hypot(*_delta(self.position,p,period))>_EPS),None)
        return first is not None and sum(a*b for a,b in zip(delta,first))<0

    def restore(self,state):
        self.position,self.direction,self._last_target,self._last_direction,points,self._settled_route=state
        self._waypoints=deque(points)

    def settle(self,position):
        """Relocate an initially overlapping body without pulling it back.

        Keep the logical endpoint acknowledged. The next changed endpoint will
        resume corridor motion; an idle actor must not oscillate toward the old
        overlapping center on every tick.
        """
        route=[self.position,*(self._settled_route if self._settled_route is not None else self._waypoints)]
        if not route or route[-1]!=self._last_target:route.append(self._last_target)
        compact=[]
        for point in route:
            if compact and point==compact[-1]:continue
            while len(compact)>1 and _axis(_delta(compact[-2],point,None)) and _axis(_delta(compact[-1],point,None)):
                compact.pop()
            compact.append(point)
        self.position=tuple(position)
        self._waypoints.clear()
        self._settled_route=tuple(compact)

    def sample(self, target, dt, speed, period=None):
        if dt <= 0:
            return self.position
        target = tuple(map(float, target))
        change = _delta(self._last_target, target, period)
        if math.hypot(*change) > _EPS:
            if not _axis(change) or math.hypot(*change) > self.max_jump + _EPS:
                self.reset(target)
                return self.position
            if self._settled_route is not None:
                # A recovery shift may put us on another arm of a junction.
                # Preserve that legal return route before a subsequent turn.
                route=[self.position,*self._settled_route,target]
                axis=0 if abs(_delta(self.position,target,period)[0])>_EPS else 1
                straight=all(abs(_delta(a,b,period)[1-axis])<=_EPS for a,b in zip(route,route[1:]))
                self._waypoints=deque([target] if straight else [*self._settled_route,target])
                self._settled_route=None
                self._last_target=target;self._last_direction=change
            else:
                self._queue_target(target,change,period)

        if self._settled_route is not None:
            # Try to return to the current logical endpoint. Contact clipping
            # can hold this attempt; a later outward target can still redirect.
            self._waypoints=deque(self._settled_route)
            self._settled_route=None

        budget = max(0., speed) * dt
        return self._travel(budget,period)

    def _queue_target(self,target,change,period):
        # A logical reversal can cancel future waypoints before reaching
        # them. Keep any earlier corner needed to reach the new endpoint.
        matched = next((i for i, point in enumerate(self._waypoints)
                        if math.hypot(*_delta(point, target, period)) <= _EPS), None)
        reverse = sum(a*b for a,b in zip(change, self._last_direction)) < -_EPS
        if self.can_redirect(target,period):
            self._waypoints=deque([target])
        elif matched is not None:
            self._waypoints = deque(list(self._waypoints)[:matched+1])
        elif reverse and _axis(_delta(self.position, target, period)):
            self._waypoints = deque([target])
        else:
            self._waypoints.append(target)
        self._last_target = target
        self._last_direction = change

    def _travel(self,budget,period):
        while self._waypoints:
            point = self._waypoints[0]
            delta = _delta(self.position, point, period)
            distance = math.hypot(*delta)
            if distance <= _EPS:
                self.position = point
                self._waypoints.popleft()
                continue
            if budget <= _EPS:
                break
            travel = min(budget, distance)
            self.direction = tuple(0 if abs(value) <= _EPS else
                                   (1 if value > 0 else -1) for value in delta)
            position = [self.position[i] + delta[i] * travel / distance for i in range(2)]
            for i in range(2):
                if period and period[i]:
                    position[i] %= period[i]
            self.position = tuple(position)
            budget -= travel
            if travel >= distance - _EPS:
                self.position = point
                self._waypoints.popleft()
        return self.position
