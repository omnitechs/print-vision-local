"""Local CPU inference adapter around the pinned upstream Obico ONNX model.

No printer controls, image URLs, external inference calls or image persistence.
The upstream model/loader and AGPL source remain in the local vendor folder with licence.
"""
import hmac
import hashlib
import io
import os
import threading
from pathlib import Path

import cv2
import numpy as np
from flask import Flask, jsonify, request
from PIL import Image
from vendor.lib.meta import Meta
import sys
sys.path.append(str(Path("vendor").resolve()))
from vendor.lib.onnx import OnnxNet

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024
token = os.environ.get("ML_API_TOKEN", "")
if len(token) < 32:
    raise RuntimeError("local_detector_token_required")
model_root = Path(os.environ.get("PRINT_VISION_MODEL_ROOT", "vendor/model"))
model_path = model_root / "weights.onnx"
metadata_path = Path(os.environ.get("PRINT_VISION_MODEL_META", str(model_root / "model.meta")))
with model_path.open("rb") as weights:
    model_sha256 = hashlib.file_digest(weights, "sha256").hexdigest()
if model_sha256 != "0a6ebd8e30dbf6a450c50f9c0a5406f04ba7eb1c99fd5996e888c78bb383b9aa":
    raise RuntimeError("model_checksum_failed")

import onnxruntime

class BoundedCpuNet(OnnxNet):
    """Use upstream detection with an explicitly bounded native CPU session."""

    def __init__(self):
        options = onnxruntime.SessionOptions()
        options.intra_op_num_threads = 2
        options.inter_op_num_threads = 1
        self.session = onnxruntime.InferenceSession(str(model_path), sess_options=options, providers=["CPUExecutionProvider"])
        self.meta = Meta(str(metadata_path))

cv2.setNumThreads(1)
net = BoundedCpuNet()
inference_lock = threading.Lock()


@app.get("/health")
def health():
    return jsonify(status="ready", engine="obico-onnx-cpu", modelSha256=model_sha256)


@app.post("/predict")
def predict():
    supplied = request.headers.get("Authorization", "")
    if not hmac.compare_digest(supplied.encode(), ("Bearer " + token).encode()):
        return jsonify(error="unauthorized"), 401
    if not inference_lock.acquire(blocking=False):
        return jsonify(error="detector_busy"), 429
    try:
        data = request.get_data(cache=False)
        with Image.open(io.BytesIO(data)) as image:
            if image.width * image.height > 4_000_000 or image.format != "JPEG":
                return jsonify(error="invalid_frame"), 400
        pixels = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR)
        if pixels is None:
            return jsonify(error="invalid_frame"), 400
        detections = net.detect(net.meta, pixels, net.meta.names, thresh=0.08)
        return jsonify(engine="obico-onnx-cpu", modelSha256=model_sha256, detections=detections[:100])
    except (Image.UnidentifiedImageError, Image.DecompressionBombError):
        return jsonify(error="invalid_frame"), 400
    except Exception:
        # Never log the request, token, image bytes or unrestricted exception.
        return jsonify(error="inference_failed"), 503
    finally:
        inference_lock.release()


if __name__ == "__main__":
    from waitress import serve

    serve(app, host="127.0.0.1", port=3333, threads=1, connection_limit=8,
          channel_timeout=15, max_request_header_size=16 * 1024,
          max_request_body_size=app.config["MAX_CONTENT_LENGTH"])

