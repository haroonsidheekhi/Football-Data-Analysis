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
