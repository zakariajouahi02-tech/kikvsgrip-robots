import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import types
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "robot"))
from reliability import atomic_json, prepare_batch, confirmed_deleted, accepted_post
from save_state import merge_file
from queue_health import report
import annuler_posts
import publish
import youtube_programmer
import tiktok_programmer
# The actual renderer is intentionally absent from this sparse offline CI.
sys.modules.setdefault("kikgrip", types.SimpleNamespace(THEMES={}))
import youtube_commentaires as comments


class Reliability(unittest.TestCase):
    def test_concurrent_replies(self):
        base = {"repondus": ["a"], "signales": []}
        self.assertEqual(merge_file("state/yt_commentaires.json", base,
                         {"repondus": ["a","b"], "signales": []},
                         {"repondus": ["a","c"], "signales": []})["repondus"], ["a","b","c"])

    def test_demand_done_not_reintroduced(self):
        a = {"comment_id": "a", "platform": "youtube", "pays": "canada"}
        b = {"comment_id": "b", "platform": "facebook", "pays": "brazil"}
        out = merge_file("state/demandes.json", {"en_attente":[a], "faits":[]},
                         {"en_attente":[], "faits":[dict(a, episode_post_id="id")]},
                         {"en_attente":[a,b], "faits":[]})
        self.assertEqual(out["en_attente"], [b])
        self.assertEqual(out["faits"][0]["comment_id"], "a")

    def test_same_demand_detected_twice(self):
        a={"comment_id":"a","platform":"facebook","pays":"canada","date":"2026-12-24 10:00"}
        b=dict(a,date="2026-12-24 10:05",post_id="x")
        result=merge_file("state/demandes.json",{"en_attente":[],"faits":[]},
                          {"en_attente":[a],"faits":[]},{"en_attente":[b],"faits":[]})
        self.assertEqual(result["en_attente"],[dict(a,post_id="x")])

    def test_conflicting_post_id_not_silently_overwritten(self):
        with self.assertRaises(ValueError):
            merge_file("state/youtube_programmes.json", {},
                       {"same":{"post_id":"a"}}, {"same":{"post_id":"b"}})

    def test_valid_partial_batch_refused_before_upload(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "recettes" / "a-publier"
            path.mkdir(parents=True)
            for name in ("one", "two"):
                atomic_json(path/(name+".json"), {"title":name})
                (path/(name+".mp4")).write_bytes(b"test")
            (path/"one.jpg").write_bytes(b"test")
            now=dt.datetime(2026,12,24,tzinfo=dt.timezone.utc)
            with patch("reliability.verify_media"), self.assertRaises(SystemExit):
                prepare_batch(d, ["one@2027-01-01 10:00","two@2027-01-01 11:00"],now,
                    ZoneInfo("America/Toronto"),lambda n,q,m:n+"|"+q,lambda m,w:{"platforms":[{"platform":"youtube","platformSpecificData":{"title":"one"}}]},{},"YouTube")

    def test_existing_post_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"recettes"/"a-publier"; path.mkdir(parents=True)
            atomic_json(path/"one.json",{"title":"one"})
            with patch("reliability.verify_media") as media:
                got=prepare_batch(d,["one@2027-01-01 10:00"],dt.datetime(2026,12,24,tzinfo=dt.timezone.utc),
                    ZoneInfo("America/Toronto"),lambda n,q,m:n+"|"+q,lambda m,w:None,
                    {"one|2027-01-01 10:00":{"post_id":"id","statut":"scheduled"}},"YouTube")
                self.assertEqual(got, [])
                media.assert_not_called()

    def test_only_404_confirms_cancellation(self):
        req = Mock()
        for code in (200, 403, 429, 500, 404):
            req.get.return_value.status_code=code
            self.assertEqual(confirmed_deleted(req,"https://zernio.invalid",{},"x"),code==404)

    def test_post_state_requires_id_and_success(self):
        r=Mock(status_code=201)
        for post in ({"status":"scheduled"}, {"_id":"x","status":"partial"}, {"_id":"x","status":"failed"}):
            r.json.return_value={"post":post}
            with self.assertRaises(ValueError): accepted_post(r)
        r.json.return_value={"post":{"_id":"x","status":"scheduled"}}
        self.assertEqual(accepted_post(r)[1],"x")

    def test_stock_excludes_stories(self):
        now=dt.datetime(2026,12,24,12,tzinfo=dt.timezone.utc)
        base={"status":"scheduled","scheduledFor":"2026-12-25T12:00:00Z"}
        rows=[dict(base,platforms=[{"platform":"facebook","accountId":"fb","platformSpecificData":{"contentType":kind}}]) for kind in ("reel","story")]
        summary, warnings=report(rows,{"facebook":"fb"},now)
        self.assertIn("| 2026-12-25 | 1 | 0 | 0 |",summary)
        self.assertTrue(any("1/3" in x for x in warnings))

    def test_comments_preexisting_and_incomplete_are_not_sent(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root,"state").mkdir()
            atomic_json(Path(root,"state","yt_commentaires.json"), {"repondus":["old"], "signales":[]})
            account={"_id":"a","username":"kikvsgrip","platformUserId":"mine"}
            rows=[
                {"id":"old","from":{"id":"user"},"replies":[],"replyCount":0,"message":"nice"},
                {"id":"owner-reply","from":{"id":"user"},"replies":[{"from":{"id":"mine"}}],"replyCount":1,"message":"nice"},
                {"id":"incomplete","from":{"id":"user"},"replies":[],"replyCount":1,"message":"nice"},
                {"id":"eligible","from":{"id":"user"},"replies":[],"replyCount":0,"message":"nice"},
            ]
            res=Mock(ok=True,status_code=201)
            with patch.dict(os.environ,{"DRY_RUN":"false","ZERNIO_API_KEY":"fake","TOUT":"false","TELEGRAM_ENVOI":"false"}), \
                 patch.object(comments,"ROOT",root), patch.object(comments,"DEMANDES",str(Path(root,"state","demandes.json"))), \
                 patch.object(comments.P,"pick_accounts",return_value={"youtube":account}), \
                 patch.object(comments,"country_names",return_value=[]), patch.object(comments,"episodes",return_value=[]), \
                 patch.object(comments,"reponse",return_value=("Thanks!","merci")), \
                 patch.object(comments,"get",side_effect=[{"posts":[{"id":"vid"}]},{"comments":rows}]), \
                 patch.object(comments.requests,"post",return_value=res) as send, patch.object(comments.time,"sleep"):
                list(comments.traiter("youtube",{"en_attente":[],"faits":[]},{"reste":25}))
                self.assertEqual(send.call_count,1)
                self.assertEqual(send.call_args.kwargs["json"]["commentId"],"eligible")
            state=json.loads(Path(root,"state","yt_commentaires.json").read_text())
            self.assertIn("eligible",state["repondus"])
            self.assertIn("owner-reply",state["repondus"])
            self.assertNotIn("incomplete",state["repondus"])

    def test_cancellation_200_without_404_is_failure(self):
        with tempfile.TemporaryDirectory() as root:
            Path(root,"state").mkdir()
            scheduled=Mock(ok=True,status_code=200)
            scheduled.json.return_value={"post":{"status":"scheduled","platforms":[]}}
            with patch.dict(os.environ,{"POST_IDS":"id","ZERNIO_API_KEY":"fake"}), \
                 patch.object(annuler_posts,"ROOT",root), patch.object(annuler_posts.requests,"get",return_value=scheduled), \
                 patch.object(annuler_posts.requests,"delete",return_value=Mock(status_code=200)), \
                 patch.object(annuler_posts.time,"sleep"), self.assertRaises(SystemExit):
                annuler_posts.main()

    def test_git_concurrent_state_rebase(self):
        script=Path(__file__).resolve().parents[1]/"robot"/"save_state.py"
        with tempfile.TemporaryDirectory() as d:
            d=Path(d)
            def git(cwd,*args):
                return subprocess.run(["git","-c","user.name=Test","-c","user.email=test@example.invalid",*args],
                                      cwd=cwd,check=True,capture_output=True,text=True)
            git(d,"init","--bare","--initial-branch=main","remote")
            git(d,"clone",str(d/"remote"),"a")
            a=d/"a"; (a/"state").mkdir()
            atomic_json(a/"state"/"yt_commentaires.json",{"repondus":["a"],"signales":[]})
            git(a,"add",".");git(a,"commit","-m","base");git(a,"push","origin","main")
            git(d,"clone",str(d/"remote"),"b")
            b=d/"b"
            atomic_json(a/"state"/"yt_commentaires.json",{"repondus":["a","remote"],"signales":[]})
            git(a,"commit","-am","remote");git(a,"push")
            atomic_json(b/"state"/"yt_commentaires.json",{"repondus":["a","local"],"signales":[]})
            result=subprocess.run([sys.executable,str(script),"local","state/yt_commentaires.json"],cwd=b,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)
            git(a,"pull","--ff-only")
            self.assertEqual(set(json.loads((a/"state"/"yt_commentaires.json").read_text())["repondus"]),{"a","remote","local"})


if __name__=="__main__":
    unittest.main()
