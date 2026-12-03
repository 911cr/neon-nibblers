"""Independent adversarial audit: visible corridor geometry and contact timing."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import math
import tempfile
import time
import unittest
from cabinet import CabinetStore
from game import App,Match,COLS,pg


class AuditReview(unittest.TestCase):
    def clean(self,cells,directions=None,theme=0):
        g=Match(len(cells),theme,seed=41,tuning={'spawn_seconds':120})
        g.foes=[];g.items={}
        for p,cell,direction in zip(g.players,cells,directions or [(0,0)]*len(cells)):
            p.pos=cell;p.entry=p.safe=p.clock=0;p.wanted=p.direction=direction
        return g

    def assert_public_segment(self,g,point):
        x,y=point[0]/20-.5,point[1]/20-.5
        ix,iy=round(x),round(y)
        horizontal=(abs(y-iy)<1e-5 and
                    (math.floor(x+1e-6)%COLS,iy) in g.arena.lanes and
                    (math.ceil(x-1e-6)%COLS,iy) in g.arena.lanes)
        vertical=(abs(x-ix)<1e-5 and (ix,math.floor(y+1e-6)) in g.arena.lanes and
                  (ix,math.ceil(y-1e-6)) in g.arena.lanes)
        self.assertTrue(horizontal or vertical,('body left legal corridor',point))

    def gap(self,g,a,b):
        pa,ra=g.body_circle(a);pb,rb=g.body_circle(b)
        dx=pb[0]-pa[0]
        if a.pos[1]==b.pos[1] and a.pos[1] in g.arena.portals:
            width=COLS*20;dx=(dx+width/2)%width-width/2
        return math.hypot(dx,pb[1]-pa[1])-ra-rb

    def test_initial_junction_overlap_recovers_without_diagonal_motion(self):
        g=self.clean([(16,1),(16,2)],[(0,1),(1,0)])
        for tick in range(90):
            g.update(1/60)
            for p in g.players:
                with self.subTest(tick=tick,player=p.idx):self.assert_public_segment(g,g.body_circle(p)[0])

    def test_adjacent_followers_recover_without_repeated_recoil(self):
        g=self.clean([(10,1),(11,1)],[(1,0),(1,0)])
        for tick in range(150):
            g.update(1/60)
            self.assertGreaterEqual(self.gap(g,*g.players),-.05)
            for p in g.players:self.assert_public_segment(g,g.body_circle(p)[0])
        self.assertLessEqual(sum(e['event']=='player_bump' for e in g.ledger.events),1)

    def test_fast_follower_does_not_pass_through_slow_leader(self):
        g=self.clean([(8,1),(12,1)],[(1,0),(1,0)])
        g.players[0].effects['Rush']=10
        for tick in range(180):
            g.update(1/60)
            self.assertGreaterEqual(self.gap(g,*g.players),-.05)
            self.assertLessEqual(g.body_circle(g.players[0])[0][0],g.body_circle(g.players[1])[0][0])
            for p in g.players:self.assert_public_segment(g,g.body_circle(p)[0])

    def test_tunnel_headon_does_not_overlap_or_leave_public_route(self):
        row=Match(1,0).arena.portals[0]
        g=self.clean([(1,row),(58,row)],[(-1,0),(1,0)])
        for tick in range(100):
            g.update(1/60)
            self.assertGreaterEqual(self.gap(g,*g.players),-.05)
            for p in g.players:self.assert_public_segment(g,g.body_circle(p)[0])

    def test_equal_giants_growing_and_expiring_keep_clearance(self):
        g=self.clean([(10,1),(13,1)])
        for p in g.players:p.effects['Titan']=.8
        for tick in range(60):
            g.update(1/60)
            self.assertGreaterEqual(self.gap(g,*g.players),-.05)
            self.assertEqual([p.lives for p in g.players],[3,3])
            for p in g.players:
                self.assert_public_segment(g,g.body_circle(p)[0])
                if not g.active(p,'Titan'):self.assertEqual(g.body_circle(p)[1],17)

    def test_geometric_overlap_does_not_override_protected_ghost_modes(self):
        for mode in ('house','leaving','eyes','entering'):
            g=self.clean([(10,1)]);p=g.players[0];p.effects['Titan']=10
            g.foes=[(11,1)];g.foe_modes=[mode]
            self.assertTrue(g.player_foe_contact(p,0))
            g.combat()
            self.assertEqual(g.foe_modes,[mode]);self.assertEqual((p.score,p.lives),(0,3))

    def test_ghost_contact_tick_does_not_depend_on_draw_frequency(self):
        with tempfile.TemporaryDirectory() as folder:
            app=App(cabinet=CabinetStore(folder))
            self.addCleanup(pg.quit)
            outcomes=[]
            for hz in (30,60,144):
                g=self.clean([(10,1)],[(1,0)])
                g.players[0].effects['Crown']=3
                g.foes=[(13,1)];g.foe_modes=['roaming'];g.foe_zapped=[100]
                g.foe_release=[0];g.foe_ticks=[0]
                app.match=g;app.reset_visuals()
                for _ in range(hz):
                    app.advance(1/hz);app.draw(1/hz)
                events=[(e['event'],e['tick'],e['delta']) for e in g.ledger.events if e['event']=='ghost_eaten']
                self.assertEqual(len(events),1)
                outcomes.append(events)
            self.assertEqual(outcomes[0],outcomes[1]);self.assertEqual(outcomes[1],outcomes[2])

    def test_new_finished_score_is_durable_even_during_retry_backoff(self):
        with tempfile.TemporaryDirectory() as folder:
            store=CabinetStore(folder)
            old=([{'player_id':1,'score':123}], 'older-uncommitted-match')
            store.save_pending([old])
            app=App(cabinet=store);self.addCleanup(pg.quit)
            app.match=Match(1);app.match.players[0].score=456;app.match.over=True
            token=app.session_id;app.next_save_retry=time.monotonic()+60
            app.save_result(False)
            recovered=CabinetStore(folder).load_pending()
            self.assertEqual({receipt for rows,receipt in recovered},{old[1],token})
            self.assertEqual(next(rows for rows,receipt in recovered if receipt==token)[0]['score'],456)


if __name__=='__main__':unittest.main()
