import unittest
from collector import KST, datetime, refresh, fixture, assist, ROSTER, LEAGUES


class TestLeague(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 28, tzinfo=KST)
        self.players = [dict(name=n, league=list(LEAGUES)[i%3], played=10,
                             pts=20, assists=7) for i,n in enumerate(ROSTER)]
        self.players[-1].update(league="Ligue 1", pts=26, assists=3)
        self.data = dict(metadata=dict(season=2026,lastUpdated="old"), players=self.players)

    def feed(self, code, path):
        if path.startswith('matches'):
            return dict(matches=[])
        if path.startswith('scorers'):
            return dict(scorers=[dict(team=dict(id=t),player=dict(name=n,dateOfBirth=d),
                                      assists=0) for t,n,d in ROSTER.values()])
        return dict(standings=[dict(type="TOTAL",table=[
            dict(team=dict(id=t),playedGames=15 if t==516 else 11,won=10,draw=0,lost=5,points=30 if t==516 else 23) for t,n,d in ROSTER.values()])])

    def test_zero_and_transfer(self):
        self.assertFalse(refresh(self.data,self.now,self.feed))
        self.assertEqual([(p['pts'],p['assists']) for p in self.players],[(23,0)]*8+[(29,0)])
        self.assertEqual(self.players[-1]["team"],"마르세유")
        self.assertEqual(self.data["metadata"]["pending"],0)

    def test_marseille_penalty_once(self):
        from collector import league_points
        for raw in (27, 26):
            row = dict(playedGames=14, won=9, draw=0, lost=5, points=raw)
            self.assertEqual(league_points(516, row), 26)
            self.assertEqual(league_points(57, row), raw)
        with self.assertRaises(ValueError):
            league_points(516, dict(row, points=25))

    def test_midseason_transfer(self):
        from unittest.mock import patch
        with patch.dict("collector.TRANSFERS", {"부카요 사카": ("아스널", 3)}):
            self.assertFalse(refresh(self.data, self.now, self.feed))
            p = self.players[0]
            self.assertEqual((p["pts"], p["assists"]), (23, 3))
            refresh(self.data, self.now, lambda *args: {})
            self.assertEqual((p["pts"], p["assists"]), (23, 3))

    def test_marseille_stale(self):
        self.assertTrue(refresh(self.data,self.now,lambda *args: {}))
        p=self.players[-1]
        self.assertEqual((p["pts"],p["assists"],p["status"]),(26,0,"stale"))

    def test_partial(self):
        def partial(code,path):
            if code=='PL' and path.startswith('scorers'):
                raise TimeoutError()
            return self.feed(code,path)
        self.assertTrue(refresh(self.data,self.now,partial))
        self.assertEqual(self.data['metadata']['lastUpdated'],'old')
        self.assertEqual(self.players[0]['pts'],20)
        self.assertEqual(self.players[1]['assists'],0)
        self.assertEqual(self.players[0]['status'],'stale')

    def test_ambiguous(self):
        row=dict(player=dict(name='Ousmane Dembélé'),team=dict(id=524),assists=3)
        self.assertEqual(assist([row],524,'dembele','1997-05-15'),3)
        for rows in ([row,row],[],[dict(row,assists=None)],[dict(row,team=dict(id=52))]):
            with self.assertRaises(ValueError):
                assist(rows,524,'dembele','1997-05-15')

    def test_fixture(self):
        m=dict(status='TIMED',season=dict(startDate='2026-08-01'),
               homeTeam=dict(id=57,name='Arsenal FC'),awayTeam=dict(id=66,name='Manchester United FC'))
        games=[dict(m,utcDate=d+'T17:00:00Z') for d in ['2026-12-26','2027-01-03','2026-12-31']]
        self.assertEqual(fixture(games,57,self.now)['matchDate'],'01/01 02:00 KST')

    def test_review_and_fallback(self):
        self.players[0].update(played=11, reviewed=True)
        self.assertTrue(refresh(self.data,self.now,self.feed))
        self.assertEqual(self.players[0]["assists"],7)
        def missing(code,path):
            if path.startswith("scorers"):
                return dict(scorers=[])
            return self.feed(code,path)
        self.assertFalse(refresh(self.data,self.now,missing,lambda *args: 7))
        self.assertEqual(self.players[0]["source"],"API-Football")

    def test_verified_zero_only_for_same_table_record(self):
        p = self.players[0]
        proof = dict(team=57, league="PL", season=2026, played=11, pts=23,
                     assists=0, source="checked source", checked="original")
        p.update(assistReview=proof, played=11, pts=23, assists=0)
        def feed(code, path):
            result = self.feed(code, path)
            if path.startswith("scorers"):
                result["scorers"][0]["assists"] = None
            return result
        self.assertFalse(refresh(self.data,self.now,feed))
        self.assertEqual((p["status"],p["checked"]),("reviewed","original"))
        self.assertEqual(self.data["metadata"]["lastUpdated"],"old")
        for field, value in (("played",10),("pts",20),("team",66),("season",2025)):
            p["assistReview"] = {**proof,field:value}
            self.assertTrue(refresh(self.data,self.now,feed))
            self.assertEqual(p["status"],"stale")
        p["assistReview"] = proof
        self.assertTrue(refresh(self.data,self.now,lambda *args: {}))
        self.assertEqual(p["status"],"stale")
