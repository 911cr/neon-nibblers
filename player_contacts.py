"""Deterministic contact rollback, independently authored (not measured DX physics)."""


import math

CELL_SIZE = 20
NORMAL_RADIUS = 17
GIANT_RADIUS = 36


def giant_contact(match,p,q):
    """Test solid body discs at the fixed-tick poses, through a clear corridor."""
    if p.pos not in match.arena.lanes or q.pos not in match.arena.lanes:
        return False
    first,ra=match.body_circle(p)
    second,rb=match.body_circle(q)
    return discs_overlap(match.arena,first,ra,second,rb,p.pos[1],q.pos[1])


def discs_overlap(arena,first,ra,second,rb,row_a,row_b):
    """Shared solid-body contact in board pixels, excluding occluding walls."""
    ax,ay=first
    dx,dy=second[0]-ax,second[1]-ay
    width=arena.width*CELL_SIZE
    seam=abs(dx)>width/2
    if seam:
        row=round(ay/CELL_SIZE-.5)
        if abs(dy)>1e-6 or abs(ay-(row+.5)*CELL_SIZE)>1e-6 or row not in arena.portals:return False
        dx=(dx+width/2)%width-width/2
    if dx*dx+dy*dy>(ra+rb)**2:return False
    # Centers are in board-local pixels. Sample the same solid-wall mask that
    # the renderer uses, including thin islands and rounded junction corners.
    steps=max(1,math.ceil(max(abs(dx),abs(dy))))
    mask=arena.wall_mask()
    for i in range(steps+1):
        x=round(ax+dx*i/steps)%width
        y=round(ay+dy*i/steps)
        if not 0<=y<mask.get_size()[1] or mask.get_at((x,y)):return False
    return True


def _touch_offsets(match, p, q, attempted):
    """Follow the two actual attempted edges until the circular bodies touch."""
    arena = match.arena
    moves = []
    for actor in (p, q):
        step = actor.direction
        moved = (actor.pos != attempted[actor.idx] and
                 arena.step(actor.pos,step) == attempted[actor.idx])
        moves.append(step if moved else (0,0))
    dx = q.pos[0]-p.pos[0]
    if p.pos[1] == q.pos[1] and p.pos[1] in arena.portals:
        width = max(x for x,y in arena.lanes if y == p.pos[1])+1
        dx = (dx+width//2)%width-width//2
    dy = q.pos[1]-p.pos[1]
    radius = sum(_body_radius(match,actor) for actor in (p,q))/CELL_SIZE
    # Grid and render use the same centerline. Only advance along a real edge.
    lo, hi = 0., 1.
    if dx*dx+dy*dy <= radius*radius:
        return [(0.,0.),(0.,0.)]
    for _ in range(10):
        t = (lo+hi)/2
        x = dx+t*(moves[1][0]-moves[0][0])
        y = dy+t*(moves[1][1]-moves[0][1])
        if x*x+y*y > radius*radius: lo=t
        else: hi=t
    return [(x*lo*CELL_SIZE,y*lo*CELL_SIZE) for x,y in moves]


def approaching_contact(match, p, q, previous=None):
    """Reserve approaching logical targets; fixed poses enforce body clearance.

    Clear-wall Euclidean contact includes open corners missed by graph distance.
    The fixed-step constraint layer also handles followers and growth without
    repeatedly applying a recoil to bodies already in persistent contact.
    """
    if min(p.lives,q.lives)<=0:return False
    # Private bay cells sit next to the corridor in the navigation grid, but
    # their rendered pockets are farther outside it. Waiting players must not
    # reserve public traffic space; contact begins after leaving the bay.
    if p.pos not in match.arena.lanes or q.pos not in match.arena.lanes:return False
    giant_p=match.active(p,'Titan');giant_q=match.active(q,'Titan')
    if giant_p!=giant_q:return giant_contact(match,p,q)
    if p.pos==q.pos:return True
    if previous and previous[p.idx]==q.pos and previous[q.idx]==p.pos:return True
    radii=_body_radius(match,p)+_body_radius(match,q)
    point=lambda c:((c[0]+.5)*CELL_SIZE,(c[1]+.5)*CELL_SIZE)
    first,second=point(p.pos),point(q.pos)
    if not discs_overlap(match.arena,first,radii/2,second,radii/2,p.pos[1],q.pos[1]):return False
    if previous is None:return False
    def separation(a,b):
        dx=abs(a[0]-b[0]);dy=a[1]-b[1]
        if a[1]==b[1] and a[1] in match.arena.portals:dx=min(dx,match.arena.width-dx)
        return dx*dx+dy*dy
    return separation(p.pos,q.pos)<separation(previous[p.idx],previous[q.idx])


def _body_radius(match,actor):
    size=match.body_sizes.get(actor.idx)
    if size is not None:return round(size[-1])
    return GIANT_RADIUS if match.active(actor,'Titan') else NORMAL_RADIUS


def resolve_bumps(match, contacts, previous, separate=True):
    """Resolve a whole contact group before moving any participant.

    Rolling back a contact can occupy a following player's destination. Include
    those followers in the rollback until reservations are consistent. Valid
    unique starting positions never need an arbitrary multi-cell crowd shove.
    """
    actors = {p.idx: p for p in match.players if p.lives > 0}
    origins = {idx: p.pos for idx, p in actors.items()}
    rollback = {p.idx for pair in contacts for p in pair}
    if previous:
        while True:
            reserved = {previous[idx] for idx in rollback}
            followers = {idx for idx, p in actors.items() if idx not in rollback
                         and p.pos in reserved and previous[idx] != p.pos
                         and p.pos in match.arena.lanes}
            if not followers:
                break
            rollback.update(followers)
        for idx in rollback:
            if match.arena.can_enter(previous[idx], actors[idx]):
                actors[idx].pos = previous[idx]
    impulses = {}
    for p, q in contacts:
        pair = tuple(sorted((p.idx, q.idx)))
        for actor, offset in zip((p,q),_touch_offsets(match,p,q,origins)):
            if actor.pos in match.arena.lanes:
                match.contact_offsets.setdefault(actor.idx, (actor.pos,offset))
        # Followers reserve space but do not receive a fresh head-on impulse.
        if p.direction==q.direction and p.direction!=(0,0) and origins[p.idx]!=origins[q.idx]:continue
        if pair in match.bump_cooldowns or pair in match.contact_origins:
            continue
        match.contact_origins[pair] = tuple(actors[idx].pos for idx in pair)
        match.bump_cooldowns[pair] = .28
        for actor, other in ((p, q), (q, p)):
            reverse = (-actor.direction[0], -actor.direction[1])
            # Stationary bodies recoil away from the incoming participant.
            stationary = reverse == (0, 0) or (previous and previous[actor.idx] == origins[actor.idx])
            if stationary:
                if other.direction != (0, 0):
                    reverse = other.direction
                else:
                    dx = actor.pos[0] - origins[other.idx][0]
                    dy = actor.pos[1] - origins[other.idx][1]
                    reverse = ((1 if dx > 0 else -1), 0) if abs(dx) > abs(dy) else (0, 1 if dy > 0 else -1)
            impulses.setdefault(actor.idx, reverse)
        match.ledger.append(match, 'player_bump', p, other_player_id=q.idx + 1,
                            positions=[list(p.pos), list(q.pos)],
                            response='touch_then_separate')
    for idx, direction in impulses.items():
        p = actors[idx]
        p.recoil = direction
        # Keep the incoming face during the shove. The body slides backward.
        # Reserve a short contact beat within the usual movement cadence.
        p.clock = max(0., match.player_interval(p)-.09)
    # Only malformed/explicitly overlapping initial states need this fallback.
    if separate:match.separate_overlaps()


def _separation(arena,a,b,row_a,row_b):
    dx=b[0]-a[0]
    row=round(a[1]/CELL_SIZE-.5)
    if abs(a[1]-b[1])<1e-6 and abs(a[1]-(row+.5)*CELL_SIZE)<1e-6 and row in arena.portals:
        width=arena.width*CELL_SIZE;dx=(dx+width/2)%width-width/2
    return dx,b[1]-a[1]


def _lane_point(arena,point):
    """Continuous point on a public corridor edge, never a private gate."""
    x,y=(value/CELL_SIZE-.5 for value in point)
    ix,iy=round(x),round(y)
    if abs(y-iy)<1e-6:
        left=math.floor(x+1e-8);right=math.ceil(x-1e-8)
        if iy in arena.portals:left%=arena.width;right%=arena.width
        if (left,iy) in arena.lanes and (right,iy) in arena.lanes:return True
    if abs(x-ix)<1e-6:
        return (ix,math.floor(y+1e-8)) in arena.lanes and (ix,math.ceil(y-1e-8)) in arena.lanes
    return False


def _push_along_lane(arena,point,direction,amount):
    # Cross at most a few cells; test each pixel so missing lane endpoints can
    # never be skipped by a large growth correction.
    x,y=point;dx,dy=direction;travel=0.
    width=arena.width*CELL_SIZE
    while travel<amount-1e-8:
        following=min(amount,travel+1.)
        candidate=(x+dx*following,y+dy*following)
        row=round(candidate[1]/CELL_SIZE-.5)
        if row in arena.portals:candidate=(candidate[0]%width,candidate[1])
        if not _lane_point(arena,candidate):break
        travel=following
    return (x+dx*travel)%width,y+dy*travel


def constrain_equal_bodies(match,motions):
    """Clip proposed corridor travel to shared solid-body boundaries.

    A grid reservation alone cannot guarantee body clearance. Re-sampling a
    checkpoint follows the actual ordered path (including corners and tunnels),
    rather than projecting a diagonal screen-space displacement. Existing
    bounce latches own impulses; this layer only prevents interpenetration.
    """
    actors=[p for p in match.players if p.lives>0 and p.pos in match.arena.lanes and p.idx in motions]
    pairs=[(p,q) for i,p in enumerate(actors) for q in actors[i+1:]
           if match.active(p,'Titan')==match.active(q,'Titan')]
    fractions={p.idx:1. for p in actors}

    def sample(p,fraction):
        track,state,target,dt,speed,period=motions[p.idx]
        track.restore(state)
        track.sample(target,max(1e-12,dt*fraction),speed,period)

    def gap(p,q):
        a,ra=match.body_circle(p);b,rb=match.body_circle(q)
        dx,dy=_separation(match.arena,a,b,p.pos[1],q.pos[1])
        return math.hypot(dx,dy)-ra-rb

    # Clipping one member can constrain its follower. Revisit the small (<=8)
    # contact group until every proposed step is feasible.
    for _ in range(32):
        changed=False
        for p,q in pairs:
            if gap(p,q)>=-1e-6 or not giant_contact(match,p,q):continue
            pf,qf=fractions[p.idx],fractions[q.idx]
            sample(p,0.);sample(q,0.)
            if gap(p,q)<-1e-6:
                sample(p,pf);sample(q,qf)
                continue # Initial/growing overlap is settled below.
            lo,hi=0.,1.
            for _ in range(18):
                mid=(lo+hi)/2
                sample(p,pf*mid);sample(q,qf*mid)
                if gap(p,q)<0:hi=mid
                else:lo=mid
            fractions[p.idx]=pf*lo;fractions[q.idx]=qf*lo
            sample(p,pf*lo);sample(q,qf*lo)
            changed=True
        if not changed:break

    # Only initial overlap or simultaneous growth needs positional recovery.
    # Choose legal cardinal edges, never a diagonal push or a free-cell jump.
    for _ in range(96):
        worst=0.
        for p,q in pairs:
            overlap=-gap(p,q)
            if overlap<=1e-4 or not giant_contact(match,p,q):continue
            worst=max(worst,overlap)
            for actor,other in ((p,q),(q,p)):
                a,ra=match.body_circle(actor);b,rb=match.body_circle(other)
                dx,dy=_separation(match.arena,a,b,actor.pos[1],other.pos[1])
                best=None
                for axis in (0,1):
                    parallel=(dx,dy)[axis];perpendicular=(dy,dx)[axis]
                    if abs(perpendicular)>=ra+rb:continue
                    need=max(0.,math.sqrt((ra+rb)**2-perpendicular**2)-abs(parallel))
                    direction=[0,0];direction[axis]=-1 if parallel>=0 else 1
                    candidate=_push_along_lane(match.arena,a,direction,need*.5+.0001)
                    nx,ny=_separation(match.arena,candidate,b,actor.pos[1],other.pos[1])
                    gain=math.hypot(nx,ny)-math.hypot(dx,dy)
                    if gain>1e-8 and (best is None or gain>best[0]):best=(gain,candidate)
                if best:
                    match.body_tracks[actor.idx].settle(best[1])
        if worst<=1e-4:break
