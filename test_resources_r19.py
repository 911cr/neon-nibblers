"""Regression checks for the measured resource and durable-score findings."""
import os
os.environ.setdefault('SDL_VIDEODRIVER','dummy')
os.environ.setdefault('SDL_AUDIODRIVER','dummy')
import hashlib
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import pygame as pg
from arcade_art import foe
from arcade_ai import choose_direction,_choose_direction
from cabinet import CabinetStore,atomic_json
from display_output import create_display
from game import App,Match,DIRS
from score_ledger import ScoreLedger
from spectator import FrameCache


class Resources(unittest.TestCase):
    def setUp(self):
        pg.init();self.temp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.root=Path(self.temp.name)
    def tearDown(self):
        pg.quit();self.temp.cleanup()

    def test_ghost_lighting_cache_preserves_original_pixels(self):
        # Captured from unchanged7cfe4da, including moving feet, eyes and stars.
        cases=[(.0,(1,0),False,False,False,1.),(.33,(-1,0),True,False,False,1.),
               (.71,(0,1),False,False,True,1.),(1.17,(0,-1),False,True,True,1.),
               (2.0,(0,0),True,False,True,1.35)]
        expected=['802b9a36ddb5a14faa4256ccdfcd4b9d1a7b80236f79dca47ae6a7326a7bd4cb',
                  'f6266a16de625cddb21e0d5b5b2869c4ae0ed9544d4e1d05c664979ac1ae7be7',
                  'c51a2e0ff80024dfe903fda9a1dde447248b3cf0d92549024e1e71d05c39909c',
                  '19a7bd0bddec319960c24339e2f1ecf1b57792d79ca0ee612fb155ca6335bc33',
                  '42b20275bf1c4802b2a3e242fc38a3a5902e04ef8890a0bf2552dfbb9c94279f']
        for (t,d,e,o,s,z),digest in zip(cases,expected):
            canvas=pg.Surface((120,120),pg.SRCALPHA)
            foe(canvas,(60,60),(52,228,245),t,s,d,e,o,z)
            self.assertEqual(hashlib.sha256(pg.image.tobytes(canvas,'RGBA')).hexdigest(),digest)

    def test_navigation_cache_matches_uncached_policy_as_world_changes(self):
        g=Match(2,0,seed=19)
        with patch('arcade_ai._choose_direction',wraps=_choose_direction) as calculate:
            p=g.players[0]
            first=choose_direction(g,p,DIRS)
            self.assertEqual(choose_direction(g,p,DIRS),first)
            self.assertEqual(calculate.call_count,1)
        for tick in range(240):
            if tick==80:g.players[0].effects['Titan']=1
            if tick==160:g.players[1].safe=0
            for p in g.players:
                self.assertEqual(choose_direction(g,p,DIRS),_choose_direction(g,p,DIRS))
                p.wanted=choose_direction(g,p,DIRS)
            g.update(1/60)
        self.assertLessEqual(len(g._route_decisions),8)

    def test_compaction_preserves_accounts_reset_and_monotonic_sequences(self):
        ledger=ScoreLedger();match=SimpleNamespace(elapsed=0,tick=0,stage=1)
        player=SimpleNamespace(idx=0,score=0)
        for n in range(5000):
            player.score+=10;ledger.append(match,'dot',player,10)
        self.assertEqual(ledger.prune(100),4900)
        self.assertEqual(ledger.totals(),{1:50000})
        player.score=0;ledger.append(match,'station_join',player)
        player.score=75;ledger.append(match,'pickup',player,75)
        ledger.prune(1)
        self.assertEqual(ledger.totals(),{1:75})
        self.assertEqual(ledger.events[-1]['sequence'],5001)

    def test_runtime_compacts_only_consumed_events_and_retains_explicit_log(self):
        a=App(cabinet=CabinetStore(self.root));a.match=Match(1)
        for n in range(4200):a.match.award(a.match.players[0],'dot')
        ledger=a.match.ledger;count=len(ledger.events)
        a.prune_events();self.assertEqual(len(ledger.events),count)
        a.ledger_cursor=a.audio.cursor=a.presentation.cursor=count
        a.retain_event_history=True;a.prune_events();self.assertEqual(len(ledger.events),count)
        a.retain_event_history=False;a.prune_events()
        self.assertEqual(len(ledger.events),2048)
        self.assertEqual(a.ledger_cursor,2048);self.assertEqual(a.audio.cursor,2048)
        self.assertEqual(ledger.totals()[1],a.match.players[0].score)

    def test_receipts_bounded_and_qualifying_scores_never_duplicated(self):
        store=CabinetStore(self.root)
        with patch.object(store,'save',return_value=True):
            store.record_rows([{'player_id':1,'score':999999}],'winner')
            for n in range(150):store.record_rows([{'player_id':1,'score':n}],str(n))
            self.assertLessEqual(len(store.recorded),120)
            self.assertIn('winner',store.recorded)
            self.assertFalse(store.record_rows([{'player_id':1,'score':999999}],'winner'))
        self.assertTrue(store.save())
        restored=CabinetStore(self.root)
        self.assertIn('winner',restored.recorded)
        before=set(restored.recorded)
        with patch.object(restored,'save',return_value=False):
            self.assertFalse(restored.record_rows([{'player_id':1,'score':1}],'failed'))
        self.assertEqual(restored.recorded,before)

    def test_pending_scores_survive_restart_and_deduplicate(self):
        store=CabinetStore(self.root);a=App(cabinet=store)
        a.match=Match(1);a.match.players[0].score=4321;a.match.over=True
        token=a.session_id
        with patch.object(store,'record_rows',return_value=False):a.save_result()
        b=App(cabinet=CabinetStore(self.root));self.assertEqual(len(b.pending_results),1)
        b.save_result();self.assertFalse(b.pending_results)
        self.assertEqual(b.cabinet.high_scores[0]['score'],4321)
        # Simulate a crash after the main save but before clearing the outbox.
        store.save_pending([(a.match.rankings(),token)])
        c=App(cabinet=CabinetStore(self.root));c.save_result()
        self.assertEqual(len(c.cabinet.high_scores),1)

    def test_full_or_corrupt_outbox_blocks_new_match_before_payment(self):
        a=App(cabinet=CabinetStore(self.root))
        a.pending_results=[([],str(n)) for n in range(128)]
        with patch.object(a,'save_result'),patch.object(a.cabinet,'pay') as pay:
            self.assertFalse(a.start());a.station_action(0);pay.assert_not_called()
        (self.root/'pending-results.json').write_text('{broken')
        b=App(cabinet=CabinetStore(self.root))
        self.assertTrue(b.storage_blocked())
        self.assertEqual((self.root/'pending-results.json').read_text(),'{broken')

    def test_spectator_reuses_unchanged_decode_and_invalidates_resize(self):
        image=pg.Surface((20,10));image.fill('red');path=self.root/'frame.png';pg.image.save(image,path)
        cache=FrameCache()
        with patch('spectator.pg.image.load',wraps=pg.image.load) as load:
            first=cache.load(path,(100,100))
            self.assertIs(cache.load(path,(100,100)),first);self.assertEqual(load.call_count,1)
            self.assertEqual(cache.load(path,(200,100)).get_size(),(200,100));self.assertEqual(load.call_count,2)

    def test_unreadable_cabinet_is_preserved_and_blocks_new_credit_or_match(self):
        path=self.root/'cabinet.json';path.write_text('{broken scores')
        store=CabinetStore(self.root);a=App(cabinet=store)
        self.assertFalse(store.add_credit());self.assertFalse(a.start())
        a.station_action(0)
        self.assertIsNone(a.match)
        self.assertEqual(path.read_text(),'{broken scores')
        self.assertIn('preserved',a.status_notice)

    def test_display_falls_back_when_acceleration_unavailable(self):
        with patch('display_output.pg.display.get_driver',return_value='windows'),patch('display_output.pg.display.set_mode',side_effect=[pg.error('unavailable'),'fallback']) as mode:
            self.assertEqual(create_display((1280,720)),'fallback')
            self.assertEqual(mode.call_args.args[1],pg.RESIZABLE)

    def test_paused_loop_reduces_draws_but_handles_every_event_batch(self):
        a=App(cabinet=CabinetStore(self.root));a.match=Match(1);a.match.paused=True
        a.clock=SimpleNamespace(tick=lambda hz:17)
        jitter=pg.event.Event(pg.JOYAXISMOTION,instance_id=42,axis=0,value=.001)
        with patch.object(a,'events') as events,patch.object(a,'draw') as draw,patch('game.pg.event.get',return_value=[jitter]):
            a.run(frames=60)
        self.assertEqual(events.call_count,60)
        self.assertLessEqual(draw.call_count,11)
        self.assertGreaterEqual(draw.call_count,9)

if __name__=='__main__':unittest.main()
