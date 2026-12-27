import json
from pathlib import Path
from tempfile import TemporaryDirectory
from django.test import SimpleTestCase, override_settings
from .views import demo_events, pitch_svg, point

class DashboardTests(SimpleTestCase):
    def test_home(self):
        response=self.client.get("/")
        self.assertContains(response,"Demo:")
        self.assertContains(response,"Match explorer")
    def test_four_views_for_both_teams(self):
        for team in ("Blue FC","Coral FC"):
            for mode in "1234":
                with self.subTest(team=team,mode=mode):
                    response=self.client.get("/", {"modelname":mode,"team":team})
                    self.assertEqual(response.status_code,200)
                    self.assertContains(response,"<svg")
                    self.assertGreater(response.context["count"],0)
    def test_only_completed_passes_in_network(self):
        rows=[e for e in demo_events() if e["team"]["name"]=="Blue FC"]
        _,count,_=pitch_svg(rows,"2")
        self.assertEqual(count,12)
    def test_local_statsbomb_format(self):
        with TemporaryDirectory() as d:
            Path(d,"123.json").write_text(json.dumps(demo_events()))
            with override_settings(MATCH_DATA_DIR=Path(d)):
                response=self.client.get("/",{"matchname":"123"})
                self.assertContains(response,"Match 123")
                self.assertFalse(response.context["is_demo"])
    def test_bad_match_id(self):
        response=self.client.get("/",{"matchname":"../secret"})
        self.assertContains(response,"Can&#x27;t open")
    def test_invalid_coordinates(self):
        self.assertIsNone(point([999,0]))
        self.assertIsNone(point(["nan",1]))
        self.assertEqual(point([0,0]),(0,0))
    def test_legacy_submit(self):
        self.assertEqual(self.client.post("/submit",{"matchname":"demo","modelname":"2"}).status_code,302)

    def test_shootout_is_separate_from_match_play(self):
        events=demo_events()
        for event in events:
            event["period"]=1
        import copy
        extra=copy.deepcopy(next(e for e in events if e["team"]["name"]=="Blue FC" and e["type"]["name"]=="Shot"))
        extra["period"]=4
        kick=copy.deepcopy(extra)
        kick["period"]=5
        events.extend([extra,kick])
        with TemporaryDirectory() as d:
            Path(d,"123.json").write_text(json.dumps(events))
            with override_settings(MATCH_DATA_DIR=Path(d)):
                params={"matchname":"123","team":"Blue FC","modelname":"1"}
                play=self.client.get("/",params)
                self.assertEqual((play.context["shots"],play.context["goals"],play.context["count"]),(5,2,5))
                self.assertContains(play,"shootout kicks are excluded")
                kicks=self.client.get("/",dict(params,phase="shootout"))
                self.assertEqual((kicks.context["shots"],kicks.context["goals"],kicks.context["count"]),(1,1,1))
                self.assertContains(kicks,"Scored kicks")
                for mode in "234":
                    self.assertEqual(self.client.get("/",dict(params,phase="shootout",modelname=mode)).context["count"],int(mode=="3"))
                self.assertContains(play,"/static/form/statsbomb-logo.png")
    def test_invalid_phase_or_no_shootout_returns_match_play(self):
        for phase in ("shootout","bad"):
            response=self.client.get("/",{"phase":phase})
            self.assertEqual(response.context["phase"],"play")
            self.assertEqual(response.context["shots"],4)
    def test_legacy_link_keeps_phase(self):
        response=self.client.get("/submit",{"phase":"shootout"})
        self.assertIn("phase=shootout",response.url)
