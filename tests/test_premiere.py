import copy, os, sys, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import premiere as p

class TestPremiere(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.r=Path(self.tmp.name)/"job.json"
        self.b=p.plan("original rubber duck in red cape",10,"720p","9:16")
        self.now=int(time.time())
        self.c={"success":True,"data":[{"model_name":p.MODEL,"customer_quote":{
            "available":True,"currency":"USD","version":277,"refresh_at":self.now+3600,
            "billing_unit":"token","estimated_from_tokens":True,
            "options":[{"spec":"720p/text_to_video","rate":{"unit":"second","amount":"0.028942773864552858","input":0,"output":0}}]
        }}]}
        self.q=p.price(self.b,self.c,self.now)
    def test_free_plan(self):
        self.assertFalse(self.b["generate_audio"]);self.assertEqual(self.b["duration"],10)
        self.assertEqual(self.q["estimate_usd"],"0.289428")
        self.assertFalse(self.q["hard_cap_verified"])
    def test_missing_spec(self):
        b=p.plan("duck",8,"480p","9:16")
        with self.assertRaises(p.Stop):p.price(b,self.c,self.now)
    def test_mixed_rate(self):
        self.c["data"][0]["customer_quote"]["options"][0]["rate"]["output"]=10
        with self.assertRaises(p.Stop):p.price(self.b,self.c,self.now)
    def test_stale_rate(self):
        self.c["data"][0]["customer_quote"]["refresh_at"]=self.now
        with self.assertRaises(p.Stop):p.price(self.b,self.c,self.now)
    def test_tampered_request(self):
        self.b["duration"]=11
        with patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.3")
            req.assert_not_called()
    def test_low_budget(self):
        with patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.28")
            req.assert_not_called()
    def test_expired_quote(self):
        self.q["expires_at"]=self.now-1
        with patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.3")
            req.assert_not_called()
    def test_estimate_changed(self):
        fresh=dict(self.q,estimate_usd="0.3")
        with patch.object(p,"get_quote",return_value=fresh),patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.3")
            req.assert_not_called()
    def test_one_call(self):
        def response(host,path,**kw):
            if path=="/v1/models":return {"data":[{"id":p.MODEL}]}
            if path==p.CREATE:
                self.assertTrue(self.r.exists());return {"id":"task_mock"}
            raise AssertionError("unexpected")
        with patch.object(p,"get_quote",return_value=self.q),patch.object(p,"key",return_value="mock-only"),patch.object(p,"request",side_effect=response) as req:
            self.assertEqual(p.submit(self.b,self.q,self.r,"0.30")["task_id"],"task_mock")
            self.assertEqual(req.call_count,2)
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.30")
            self.assertEqual(req.call_count,2)
    def test_uncertain_submit_blocks_retry(self):
        with patch.object(p,"get_quote",return_value=self.q),patch.object(p,"key",return_value="mock-only"),patch.object(p,"request",side_effect=[{"data":[{"id":p.MODEL}]},TimeoutError()]) as req:
            with self.assertRaises(TimeoutError):p.submit(self.b,self.q,self.r,"0.30")
            self.assertEqual(p.read(self.r)["state"],"submission_uncertain")
            with self.assertRaises(p.Stop):p.submit(self.b,self.q,self.r,"0.30")
            self.assertEqual(req.call_count,2)
    def test_status_without_id(self):
        with patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.status({"task_id":None})
            req.assert_not_called()
    def test_download_only_completed(self):
        with patch.object(p,"status",return_value={"status":"running"}),patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.download({"task_id":"task_mock"},self.r)
            req.assert_not_called()
    def test_download_once(self):
        with patch.object(p,"status",return_value={"status":"completed"}),patch.object(p,"key",return_value="mock-only"),patch.object(p,"request",return_value=b"mock mp4") as req:
            self.assertEqual(p.download({"task_id":"task_mock"},self.r)["bytes"],8)
            self.assertEqual(req.call_count,1)
    def test_compare_not_submit(self):
        b=p.plan("duck",8,"720p","9:16","seedance-2.5")
        with patch.object(p,"request") as req:
            with self.assertRaises(p.Stop):p.submit(b,self.q,self.r,"1")
            req.assert_not_called()
if __name__=="__main__":unittest.main()
