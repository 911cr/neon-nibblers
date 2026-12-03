"""Versioned simulation events. DX legend supports dot10/gold100/green1000;
other values are explicit adaptation estimates, not recovered DX facts.
"""
import copy
import json
from pathlib import Path

DEFAULT_SCORES = {'dot': 10, 'pickup': 75, 'gold_pickup':100,'giant_pickup':1000,'ghost_eaten': 200,
                  'ghost_burned': 200, 'rival_eaten': 300, 'rival_burned': 300,
                  'carried_ghost_hit': 300, 'stage_clear': 500}


class ScoreLedger:
    def __init__(self):
        self.events = []
        self.sequence = 0
        self.base_totals = {}
        self.discarded = 0

    def append(self, match, event, player=None, delta=0, **context):
        record = {'sequence': self.sequence, 'timestamp': round(match.elapsed, 9),
                  'tick': match.tick, 'event': event,
                  'player_id': player.idx + 1 if player is not None else None,
                  'stage': match.stage, 'delta': delta,
                  'score': player.score if player is not None else None,
                  'context': copy.deepcopy(context)}
        self.events.append(record)
        self.sequence += 1
        return record

    @staticmethod
    def account(totals, events):
        for event in events:
            idx = event['player_id']
            if idx is not None:
                totals[idx] = (event['score'] if event['event']=='station_join'
                               else totals.get(idx,0)+event['delta'])
        return totals

    def prune(self, keep=2048):
        """Release consumed runtime history; explicit replay/logging keeps it all.

        The application calls this only after all live event consumers have
        caught up, then rebases their cursors by the returned count.
        """
        if keep < 1:raise ValueError('At least one event must be retained')
        count=max(0,len(self.events)-keep)
        if count:
            self.account(self.base_totals,self.events[:count])
            del self.events[:count]
            self.discarded+=count
        return count

    def write(self, path):
        Path(path).write_text(json.dumps({'schema_version': 1, 'events': self.events,
                                      'discarded_events':self.discarded,'base_totals':self.base_totals},
                                      indent=2), encoding='utf-8')

    def totals(self):
        """Current station accounts; joining starts a fresh human score account.

        Preserve prior bot awards in history without carrying their points into
        the replacement human account or emitting fictitious negative awards.
        """
        return self.account(dict(self.base_totals),self.events)
