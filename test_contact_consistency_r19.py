"""Body-space regressions for the independently authored contact contract."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import math
import unittest
from unittest.mock import patch
import game
from player_contacts import giant_contact,_lane_point


class ContactConsistency(unittest.TestCase):
    def match(self,count=2,theme=0):
        g=game.Match(count,theme,seed=7,tuning={'spawn_seconds':120})
        g.foes=[];g.foe_modes=[];g.items={}
        for p in g.players:
            p.entry=p.safe=p.clock=0;p.direction=p.wanted=(0,0)
        return g

    def assert_clear(self,g,tolerance=.01):
        for i,p in enumerate(g.players):
            for q in g.players[i+1:]:
                if g.active(p,'Titan')!=g.active(q,'Titan'):continue
                if not giant_contact(g,p,q):continue
                a,ra=g.body_circle(p);b,rb=g.body_circle(q)
                dx=abs(a[0]-b[0])
                if p.pos[1]==q.pos[1] and p.pos[1] in g.arena.portals:dx=min(dx,game.COLS*game.TILE-dx)
                self.assertGreaterEqual(math.hypot(dx,b[1]-a[1])-ra-rb,-tolerance,
                                        (g.tick,p.idx,q.idx,a,b))

    def test_open_corner_no_persistent_overlap_and_one_bump(self):
        g=self.match();p,q=g.players
        p.pos=(14,1);q.pos=(16,2);p.direction=p.wanted=(1,0)
        for _ in range(120):g.update(1/60);self.assert_clear(g)
        self.assertEqual(sum(e['event']=='player_bump' for e in g.ledger.events),1)

    def test_waiting_in_any_bay_does_not_block_corridor_traffic(self):
        for theme in range(4):
            for station in range(8):
                for direction in (-1,1):
                    with self.subTest(theme=theme,station=station,direction=direction):
                        g=self.match(8,theme);g.tuning['manual_gate_exit']=True
                        waiting=g.players[station];passing=g.players[(station+1)%8]
                        for actor in g.players:
                            if actor not in (waiting,passing):actor.lives=0
                        x,y=g.arena.entries[station]
                        passing.pos=(x-3*direction,y)
                        passing.direction=passing.wanted=(direction,0)
                        for _ in range(75):g.update(1/60)
                        self.assertEqual(waiting.pos,g.arena.spawns[station])
                        self.assertGreater((passing.pos[0]-x)*direction,1)
                        self.assertFalse(any(e['event']=='player_bump' for e in g.ledger.events))

    def test_player_already_outside_bay_still_blocks_corridor_contact(self):
        g=self.match();passing,waiting=g.players
        x,y=g.arena.entries[waiting.idx]
        waiting.pos=(x,y);passing.pos=(x-3,y)
        passing.direction=passing.wanted=(1,0)
        for _ in range(75):g.update(1/60)
        self.assertTrue(any(e['event']=='player_bump' for e in g.ledger.events))
        self.assert_clear(g)

    def test_eight_player_queue_contacts_and_release(self):
        for theme in range(4):
            g=self.match(8,theme)
            for i,p in enumerate(g.players):
                p.pos=(7+i*3,1);p.wanted=p.direction=(1 if i<4 else -1,0)
            for tick in range(600):
                if tick==150:
                    for p in g.players:p.wanted=(1,0)
                g.update(1/60);self.assert_clear(g)
                for p in g.players:self.assertTrue(_lane_point(g.arena,g.body_circle(p)[0]))
            self.assertGreater(g.body_circle(g.players[0])[0][0],500)

    def test_adjacent_same_direction_bodies_separate_without_repeated_recoil(self):
        g=self.match();p,q=g.players;p.pos=(10,1);q.pos=(11,1)
        for p in g.players:p.direction=p.wanted=(1,0)
        for _ in range(180):g.update(1/60);self.assert_clear(g)
        self.assertLessEqual(sum(e['event']=='player_bump' for e in g.ledger.events),1)
        self.assertGreater(g.players[0].pos[0],20)

    def test_separated_followers_keep_speed_and_spacing(self):
        g=self.match();p,q=g.players;p.pos=(10,1);q.pos=(13,1)
        for p in g.players:p.direction=p.wanted=(1,0)
        for _ in range(180):
            g.update(1/60)
            self.assertAlmostEqual(g.body_circle(g.players[1])[0][0]-g.body_circle(g.players[0])[0][0],60)
        self.assertFalse(any(e['event']=='player_bump' for e in g.ledger.events))

    def test_simultaneous_giant_growth_separates_on_real_lane(self):
        g=self.match();p,q=g.players;p.pos=(10,1);q.pos=(12,1)
        for p in g.players:p.effects['Titan']=2
        for _ in range(35):
            g.update(1/60);self.assert_clear(g)
            for p in g.players:self.assertTrue(_lane_point(g.arena,g.body_circle(p)[0]))
        self.assertEqual([p.lives for p in g.players],[3,3])

    def ghost(self,g,cell,mode='roaming'):
        g.foes=[cell];g.foe_modes=[mode];g.foe_ticks=[0];g.foe_release=[999]
        g.foe_zapped=[999];g.foe_previous=[cell]

    def test_all_contact_powers_resolve_before_visible_ghost_penetration(self):
        for power in ('Crown','Titan','Lure','Rush','Mist','Slick','Spark','Veil','Flare','Quake','Heart'):
            g=self.match(1);p=g.players[0];p.pos=(10,1);p.wanted=p.direction=(1,0)
            p.effects[power]=9
            if power=='Titan':g.body_sizes[0]=(36,36,.25,36)
            self.ghost(g,(13,1))
            resolved=False
            for _ in range(60):
                g.update(1/60)
                if p.lives<3 or g.foe_modes[0]!='roaming':resolved=True;break
                a,r=g.body_circle(p);b,fr=g.foe_circle(0)
                self.assertGreater(math.dist(a,b),r+fr,(power,g.tick))
            self.assertTrue(resolved,power)
            if power in ('Crown','Titan'):self.assertEqual(g.foe_modes[0],'eyes')
            elif power=='Lure':self.assertEqual(g.foe_modes[0],'carried')

    def test_protected_ghost_states_and_respawn_still_excluded(self):
        for mode in ('house','leaving','eyes','entering'):
            g=self.match(1);p=g.players[0];p.pos=(10,1);p.effects['Titan']=4
            self.ghost(g,p.pos,mode);g.combat()
            self.assertEqual((p.lives,p.score,g.foe_modes[0]),(3,0,mode))
        g=self.match(1);p=g.players[0];p.pos=(10,1);p.safe=1;self.ghost(g,p.pos)
        g.combat();self.assertEqual(p.lives,3)

    def test_titan_shrinks_before_expiry_and_does_not_extend_power(self):
        g=self.match(1);p=g.players[0];p.pos=(10,1);p.effects['Titan']=.30
        g.body_sizes[0]=(36,36,.25,36);radii=[]
        for _ in range(18):g.update(1/60);radii.append(g.body_circle(p)[1])
        self.assertEqual(radii[0],36);self.assertLess(radii[-2],20)
        self.assertEqual(radii[-1],17);self.assertFalse(g.active(p,'Titan'))
        self.assertEqual(radii,sorted(radii,reverse=True))

    def test_growth_recovery_debt_cannot_publish_another_scoring_cell(self):
        # Seed317's stage12 transition settled a body32px behind its cell.
        # Treating that return route as zero debt advanced the next cell/dot.
        g=self.match(1,3);p=g.players[0];p.pos=(26,29)
        g.advance_bodies([p.pos],0)
        g.body_tracks[0].settle((497.80647758698166,590.))
        p.direction=p.wanted=(1,0);p.clock=g.player_interval(p)
        g.dots={(27,29),(40,29)}
        g.update(1/60)
        self.assertEqual(p.pos,(26,29));self.assertIn((27,29),g.dots)
        self.assertGreater(g.body_tracks[0].position[0],497.80647758698166)
        for _ in range(30):g.update(1/60)
        self.assertGreater(p.pos[0],26);self.assertNotIn((27,29),g.dots)

    def test_layout_swap_publishes_separated_bodies_before_next_tick(self):
        # A stage transition used to discard resolved contact poses and expose
        # 20px-apart logical centers for one frame (14px normal-body overlap).
        g=self.match(2,2);p,q=g.players;p.pos=(5,13);q.pos=(5,14)
        prior=[p.pos,q.pos];g.transition_arena(3)
        self.assertEqual([p.pos,q.pos],prior)
        self.assertEqual([p.lives,q.lives],[3,3])
        self.assert_clear(g)
        for p in g.players:self.assertTrue(_lane_point(g.arena,g.body_circle(p)[0]))

    def test_ghost_draw_reads_simulation_pose_without_advancing_it(self):
        app=game.App(simulate_controllers=True);self.addCleanup(game.pg.quit)
        app.match=g=self.match(1);p=g.players[0];p.pos=(10,1);p.safe=9
        self.ghost(g,(12,1));g.foe_zapped=[0]
        for _ in range(15):g.update(1/60)
        before=g.snapshot()
        for dt in (1/30,1/60,1/144):
            with patch.object(game,'foe') as render:app.draw(dt)
            expected=tuple(round(value+origin) for value,origin in zip(g.foe_circle(0)[0],(game.OX,game.TOP)))
            self.assertEqual(render.call_args_list[0].args[1],expected)
            self.assertEqual(g.snapshot(),before)

    def test_natural_eight_player_matches_keep_bodies_near_scoring_cells(self):
        # This caught a serious first-pass flaw: clipping only displayed motion
        # allowed grid targets and dot collection to run hundreds of pixels on.
        for theme in range(4):
            g=game.Match(8,theme,seed=42,rules={'match_seconds':0})
            for _ in range(1800):
                game.steer_demo(g);g.update(1/60);self.assert_clear(g)
                for p in g.players:
                    if p.lives<=0 or p.pos not in g.arena.lanes:continue
                    point,_=g.body_circle(p)
                    dx=abs(point[0]-(p.pos[0]+.5)*game.TILE)
                    if p.pos[1] in g.arena.portals:dx=min(dx,game.COLS*game.TILE-dx)
                    lag=math.hypot(dx,point[1]-(p.pos[1]+.5)*game.TILE)
                    self.assertLessEqual(lag,50.001,(theme,g.tick,p.idx,lag))
                    if p.pos!=g.arena.entries[p.idx]:self.assertTrue(_lane_point(g.arena,point))
            self.assertGreater(sum(p.score for p in g.players),3000)


if __name__=='__main__':unittest.main()
