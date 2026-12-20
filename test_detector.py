import os, secrets, io, unittest
from PIL import Image
os.environ["ML_API_TOKEN"]=secrets.token_urlsafe(32)
from server import app
class Detector(unittest.TestCase):
    def setUp(self):
        self.client=app.test_client()
        self.headers={"Authorization":"Bearer "+os.environ["ML_API_TOKEN"]}
    def test_auth(self):
        self.assertEqual(self.client.post("/predict").status_code,401)
    def test_invalid(self):
        self.assertEqual(self.client.post("/predict",headers=self.headers,data=b"bad").status_code,400)
    def test_inference(self):
        frame=io.BytesIO()
        Image.new("RGB",(640,480),"white").save(frame,"JPEG")
        response=self.client.post("/predict",headers=self.headers,data=frame.getvalue())
        self.assertEqual(response.status_code,200)
        self.assertIsInstance(response.json["detections"],list)
        self.assertEqual(self.client.get("/health").json["modelSha256"],response.json["modelSha256"])
