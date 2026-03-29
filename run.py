# import os
# import torch
# import random
# import numpy as np
# from flask import Flask, render_template, request
# from werkzeug.utils import secure_filename
# from PIL import Image
# from torchvision import transforms
# import matplotlib.pyplot as plt

# from model import CSRNet

# # ===================== BASIC SETUP =====================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# STATIC_DIR = os.path.join(BASE_DIR, "static")
# UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")

# os.makedirs(UPLOAD_DIR, exist_ok=True)

# ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}

# # ===================== MODEL LOAD ======================
# model = CSRNet()
# checkpoint = torch.load("weights.pth", map_location=device)
# model.load_state_dict(checkpoint)
# model.to(device)
# model.eval()

# # ===================== TRANSFORM =======================
# transform = transforms.Compose([
#     transforms.ToTensor(),
#     transforms.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std=[0.229, 0.224, 0.225]
#     )
# ])

# # ===================== FLASK APP =======================
# app = Flask(
#     __name__,
#     static_folder="static",
#     static_url_path="/static"
# )

# def allowed_file(filename):
#     return os.path.splitext(filename)[1].lower() in ALLOWED_EXTENSIONS

# # ===================== ROUTES ==========================
# @app.route("/", methods=["GET", "POST"])
# def index():
#     if request.method == "POST":
#         file = request.files.get("image")

#         if not file or file.filename == "":
#             return "No file selected"

#         if not allowed_file(file.filename):
#             return "Invalid file type"

#         # ---------- SAVE UPLOADED IMAGE ----------
#         unique_id = random.randint(10000, 99999)
#         filename = f"{unique_id}_{secure_filename(file.filename)}"

#         image_disk_path = os.path.join(UPLOAD_DIR, filename)
#         file.save(image_disk_path)

#         # ---------- MODEL PREDICTION ----------
#         img = Image.open(image_disk_path).convert("RGB")
#         img_tensor = transform(img).to(device)

#         with torch.no_grad():
#             output = model(img_tensor.unsqueeze(0))

#         count = int(output.detach().cpu().sum().numpy())

#         # ---------- DENSITY MAP ----------
#         density_name = f"density_{unique_id}.jpg"

#         # Disk path (for saving)
#         density_disk_path = os.path.join(UPLOAD_DIR, density_name)

#         # URL path (for HTML)
#         density_url_path = f"uploads/{density_name}"

#         plt.imsave(
#             density_disk_path,
#             output.detach().cpu().numpy()[0][0]
#         )
#         plt.close()

#         return render_template(
#             "result.html",
#             count=count,
#             image=filename,
#             density=density_url_path
#         )

#     return render_template("index.html")

# # ===================== MAIN ============================
# if __name__ == "__main__":
#     app.run(debug=True)





# import os
# import cv2
# import torch
# import random
# import numpy as np
# from flask import Flask, render_template, request, Response
# from werkzeug.utils import secure_filename
# from PIL import Image
# from torchvision import transforms
# import matplotlib.pyplot as plt
# from model import CSRNet

# # ================= DEVICE =================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# STATIC_DIR = os.path.join(BASE_DIR, "static")
# UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# THRESHOLD = 100   # Crowd limit
# ROI_THRESHOLD = 50

# # ================= MODEL =================
# model = CSRNet()
# checkpoint = torch.load("weights.pth", map_location=device)
# model.load_state_dict(checkpoint)
# model.to(device)
# model.eval()

# # ================= TRANSFORM =================
# transform = transforms.Compose([
#     transforms.ToTensor(),
#     transforms.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std=[0.229, 0.224, 0.225]
#     )
# ])

# # ================= APP =================
# app = Flask(__name__, static_folder="static")

# # ================= IMAGE ROUTE =================
# @app.route("/", methods=["GET", "POST"])
# def index():
#     if request.method == "POST":

#         mode = request.form.get("mode")

#         # -------- IMAGE MODE --------
#         if mode == "image":
#             file = request.files["file"]
#             filename = secure_filename(file.filename)
#             path = os.path.join(UPLOAD_DIR, filename)
#             file.save(path)

#             img = Image.open(path).convert("RGB")
#             img_tensor = transform(img).to(device)

#             with torch.no_grad():
#                 output = model(img_tensor.unsqueeze(0))

#             count = int(output.sum().item())

#             density_name = "density_" + filename
#             density_path = os.path.join(UPLOAD_DIR, density_name)
#             plt.imsave(density_path, output[0][0].cpu().numpy())
#             plt.close()

#             alert = count > THRESHOLD

#             return render_template("result.html",
#                                    count=count,
#                                    image="uploads/" + filename,
#                                    density="uploads/" + density_name,
#                                    alert=alert)

#         # -------- VIDEO MODE --------
#         if mode == "video":
#             file = request.files["file"]
#             filename = secure_filename(file.filename)
#             path = os.path.join(UPLOAD_DIR, filename)
#             file.save(path)

#             return render_template("video.html", video="uploads/" + filename)

#         # -------- LIVE MODE --------
#         if mode == "live":
#             return render_template("live.html")

#     return render_template("index.html")

# # ================= VIDEO PROCESSING =================
# def generate_video(path):
#     cap = cv2.VideoCapture(path)

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#         img_tensor = transform(img).to(device)

#         with torch.no_grad():
#             output = model(img_tensor.unsqueeze(0))

#         count = int(output.sum().item())

#         # ROI area
#         roi = output[:, :, 100:300, 200:400]
#         roi_count = int(roi.sum().item())

#         if count > THRESHOLD:
#             cv2.putText(frame, "ALERT: Crowd Limit Exceeded",
#                         (20, 40),
#                         cv2.FONT_HERSHEY_SIMPLEX,
#                         1,
#                         (0, 0, 255),
#                         2)

#         if roi_count > ROI_THRESHOLD:
#             cv2.rectangle(frame, (200,100), (400,300), (0,0,255), 3)

#         cv2.putText(frame, f"Count: {count}", (20,80),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     1,
#                     (0,255,0),
#                     2)

#         ret, buffer = cv2.imencode('.jpg', frame)
#         frame = buffer.tobytes()

#         yield (b'--frame\r\n'
#                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

#     cap.release()

# @app.route('/video_feed/<path:filename>')
# def video_feed(filename):
#     return Response(generate_video(os.path.join(UPLOAD_DIR, filename)),
#                     mimetype='multipart/x-mixed-replace; boundary=frame')

# # ================= LIVE CAMERA =================
# def generate_live():
#     cap = cv2.VideoCapture(0)

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#         img_tensor = transform(img).to(device)

#         with torch.no_grad():
#             output = model(img_tensor.unsqueeze(0))

#         count = int(output.sum().item())

#         if count > THRESHOLD:
#             cv2.putText(frame, "LIVE ALERT!",
#                         (20,40),
#                         cv2.FONT_HERSHEY_SIMPLEX,
#                         1,
#                         (0,0,255),
#                         2)

#         cv2.putText(frame, f"Count: {count}",
#                     (20,80),
#                     cv2.FONT_HERSHEY_SIMPLEX,
#                     1,
#                     (0,255,0),
#                     2)

#         ret, buffer = cv2.imencode('.jpg', frame)
#         frame = buffer.tobytes()

#         yield (b'--frame\r\n'
#                b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

#     cap.release()

# @app.route('/live_feed')
# def live_feed():
#     return Response(generate_live(),
#                     mimetype='multipart/x-mixed-replace; boundary=frame')

# # ================= MAIN =================
# if __name__ == "__main__":
#     app.run(debug=True)




# import os
# import cv2
# import torch
# import uuid
# import numpy as np
# from flask import Flask, render_template, request, Response
# from werkzeug.utils import secure_filename
# from PIL import Image
# from torchvision import transforms
# import matplotlib
# matplotlib.use('Agg')  # Non-interactive backend (fixes plt issues on servers)
# import matplotlib.pyplot as plt
# from model import CSRNet

# # ================= DEVICE =================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# # ================= PATHS =================
# BASE_DIR   = os.path.abspath(os.path.dirname(__file__))
# STATIC_DIR = os.path.join(BASE_DIR, "static")
# UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")

# # Always ensure the uploads folder exists
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# # ================= CONSTANTS =================
# THRESHOLD     = 100   # whole-frame crowd alert
# ROI_THRESHOLD = 50    # ROI sub-region alert

# ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".mp4", ".avi", ".mov", ".mkv"}

# # ================= MODEL =================
# model = CSRNet(load_weights=True)  # load_weights=True skips VGG download
# weights_path = os.path.join(BASE_DIR, "weights.pth")
# checkpoint = torch.load(weights_path, map_location=device)
# model.load_state_dict(checkpoint)
# model.to(device)
# model.eval()

# # ================= TRANSFORM =================
# transform = transforms.Compose([
#     transforms.ToTensor(),
#     transforms.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std =[0.229, 0.224, 0.225]
#     )
# ])

# # ================= HELPERS =================
# def allowed_file(filename: str) -> bool:
#     ext = os.path.splitext(filename)[1].lower()
#     return ext in ALLOWED_EXTENSIONS


# def unique_filename(original: str) -> str:
#     """Return a collision-safe filename while keeping the original extension."""
#     ext  = os.path.splitext(original)[1].lower()
#     name = secure_filename(os.path.splitext(original)[0])
#     if not name:
#         name = "upload"
#     return f"{name}_{uuid.uuid4().hex[:8]}{ext}"


# def run_model(pil_image: Image.Image):
#     """Run CSRNet on a PIL image; return (count, density_numpy_array)."""
#     img_tensor = transform(pil_image).unsqueeze(0).to(device)
#     with torch.no_grad():
#         output = model(img_tensor)
#     count   = int(output.sum().item())
#     density = output[0][0].cpu().numpy()
#     return count, density


# def save_density_map(density: np.ndarray, save_path: str):
#     """Save a density map to disk as a coloured JPEG."""
#     plt.imsave(save_path, density, cmap="jet")
#     plt.close("all")


# # ================= FLASK APP =================
# app = Flask(__name__, static_folder="static", static_url_path="/static")
# app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024  # 200 MB upload limit


# # ================= MAIN ROUTE =================
# @app.route("/", methods=["GET", "POST"])
# def index():
#     if request.method == "POST":
#         mode = request.form.get("mode", "").strip()

#         # ---------- IMAGE MODE ----------
#         if mode == "image":
#             file = request.files.get("file")

#             if not file or file.filename == "":
#                 return render_template("index.html", error="No file selected.")

#             if not allowed_file(file.filename):
#                 return render_template("index.html", error="Invalid file type. Use JPG or PNG.")

#             os.makedirs(UPLOAD_DIR, exist_ok=True)          # safety re-create
#             filename = unique_filename(file.filename)
#             img_path  = os.path.join(UPLOAD_DIR, filename)
#             file.save(img_path)

#             pil_img        = Image.open(img_path).convert("RGB")
#             count, density = run_model(pil_img)

#             density_name = "density_" + filename.rsplit(".", 1)[0] + ".jpg"
#             density_path = os.path.join(UPLOAD_DIR, density_name)
#             save_density_map(density, density_path)

#             return render_template(
#                 "result.html",
#                 count   = count,
#                 image   = "uploads/" + filename,
#                 density = "uploads/" + density_name,
#                 alert   = count > THRESHOLD,
#             )

#         # ---------- VIDEO MODE ----------
#         elif mode == "video":
#             file = request.files.get("file")

#             if not file or file.filename == "":
#                 return render_template("index.html", error="No file selected.")

#             if not allowed_file(file.filename):
#                 return render_template("index.html", error="Invalid file type.")

#             os.makedirs(UPLOAD_DIR, exist_ok=True)
#             filename = unique_filename(file.filename)
#             vid_path  = os.path.join(UPLOAD_DIR, filename)
#             file.save(vid_path)

#             return render_template("video.html", video="uploads/" + filename)

#         # ---------- LIVE MODE ----------
#         elif mode == "live":
#             return render_template("live.html")

#         else:
#             return render_template("index.html", error="Unknown mode.")

#     return render_template("index.html")


# # ================= VIDEO STREAMING =================
# def generate_video(path: str):
#     """Generator: yields MJPEG frames from a video file."""
#     cap = cv2.VideoCapture(path)
#     if not cap.isOpened():
#         return

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         pil_img        = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#         count, density = run_model(pil_img)

#         # ROI sub-region (clamp to actual output size)
#         h, w   = density.shape
#         r1, r2 = min(100, h), min(300, h)
#         c1, c2 = min(200, w), min(400, w)
#         roi_count = int(density[r1:r2, c1:c2].sum())

#         # Overlay: whole-frame alert
#         if count > THRESHOLD:
#             cv2.putText(frame, "ALERT: Crowd Limit Exceeded",
#                         (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
#                         1.0, (0, 0, 255), 2, cv2.LINE_AA)

#         # Overlay: ROI alert box
#         if roi_count > ROI_THRESHOLD:
#             cv2.rectangle(frame, (c1 * 8, r1 * 8), (c2 * 8, r2 * 8),
#                           (0, 0, 255), 3)   # ×8 because CSRNet output is 1/8 scale

#         # Overlay: count
#         cv2.putText(frame, f"Count: {count}",
#                     (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
#                     1.0, (0, 255, 0), 2, cv2.LINE_AA)

#         ret2, buffer = cv2.imencode(".jpg", frame)
#         if not ret2:
#             continue

#         yield (b"--frame\r\n"
#                b"Content-Type: image/jpeg\r\n\r\n" +
#                buffer.tobytes() + b"\r\n")

#     cap.release()


# @app.route("/video_feed/<path:filename>")
# def video_feed(filename):
#     full_path = os.path.join(UPLOAD_DIR, os.path.basename(filename))
#     if not os.path.isfile(full_path):
#         return "Video not found", 404
#     return Response(
#         generate_video(full_path),
#         mimetype="multipart/x-mixed-replace; boundary=frame"
#     )


# # ================= LIVE CAMERA STREAMING =================
# def generate_live():
#     """Generator: yields MJPEG frames from the default webcam."""
#     cap = cv2.VideoCapture(0)
#     if not cap.isOpened():
#         return

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         pil_img     = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#         count, _    = run_model(pil_img)

#         if count > THRESHOLD:
#             cv2.putText(frame, "LIVE ALERT! Crowd Limit Exceeded",
#                         (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
#                         1.0, (0, 0, 255), 2, cv2.LINE_AA)

#         cv2.putText(frame, f"Count: {count}",
#                     (20, 80), cv2.FONT_HERSHEY_SIMPLEX,
#                     1.0, (0, 255, 0), 2, cv2.LINE_AA)

#         ret2, buffer = cv2.imencode(".jpg", frame)
#         if not ret2:
#             continue

#         yield (b"--frame\r\n"
#                b"Content-Type: image/jpeg\r\n\r\n" +
#                buffer.tobytes() + b"\r\n")

#     cap.release()


# @app.route("/live_feed")
# def live_feed():
#     return Response(
#         generate_live(),
#         mimetype="multipart/x-mixed-replace; boundary=frame"
#     )


# # ================= MAIN =================
# if __name__ == "__main__":
#     app.run(debug=True, threaded=True)


# import os
# import cv2
# import torch
# import uuid
# import numpy as np
# from flask import Flask, render_template, request, Response
# from werkzeug.utils import secure_filename
# from PIL import Image
# from torchvision import transforms
# import matplotlib
# matplotlib.use('Agg')
# import matplotlib.pyplot as plt
# from model import CSRNet

# # ================= DEVICE =================
# device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
# print(f"[INFO] Using device: {device}")

# # ================= PATHS =================
# BASE_DIR   = os.path.abspath(os.path.dirname(__file__))
# STATIC_DIR = os.path.join(BASE_DIR, "static")
# UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# # ================= CONSTANTS =================
# THRESHOLD     = 100   # whole-frame crowd alert
# ROI_THRESHOLD = 50    # ROI sub-region alert

# ALLOWED_IMG = {".jpg", ".jpeg", ".png"}
# ALLOWED_VID = {".mp4", ".avi", ".mov", ".mkv"}

# # ================= LOAD MODEL =================
# def load_model():
#     net = CSRNet(load_weights=True)
#     weights_path = os.path.join(BASE_DIR, "weights.pth")

#     if not os.path.isfile(weights_path):
#         raise FileNotFoundError(f"weights.pth not found at: {weights_path}")

#     checkpoint = torch.load(weights_path, map_location=device)

#     # Handle all common checkpoint formats
#     if isinstance(checkpoint, dict):
#         if "state_dict" in checkpoint:
#             state = checkpoint["state_dict"]
#         elif "model_state_dict" in checkpoint:
#             state = checkpoint["model_state_dict"]
#         elif "model" in checkpoint:
#             state = checkpoint["model"]
#         else:
#             state = checkpoint
#     else:
#         state = checkpoint

#     # Strip DataParallel "module." prefix if present
#     state = {k.replace("module.", ""): v for k, v in state.items()}

#     net.load_state_dict(state, strict=True)
#     net.to(device)
#     net.eval()
#     print("[INFO] Model loaded successfully.")
#     return net

# model = load_model()

# # ================= TRANSFORM =================
# transform = transforms.Compose([
#     transforms.ToTensor(),
#     transforms.Normalize(
#         mean=[0.485, 0.456, 0.406],
#         std =[0.229, 0.224, 0.225]
#     )
# ])

# # ================= PREPROCESSING =================
# def make_divisible_by_8(pil_img: Image.Image, max_dim: int = 1920) -> Image.Image:
#     """
#     Resize image so both sides are divisible by 8.
#     CSRNet has 3 MaxPool layers so input must be divisible by 8.
#     Also caps very large images to avoid out-of-memory.
#     """
#     w, h = pil_img.size
#     if max(w, h) > max_dim:
#         scale = max_dim / max(w, h)
#         w = int(w * scale)
#         h = int(h * scale)
#     w = max(8, (w // 8) * 8)
#     h = max(8, (h // 8) * 8)
#     return pil_img.resize((w, h), Image.LANCZOS)


# # ================= MULTI-SCALE INFERENCE =================
# def run_model_multiscale(pil_img: Image.Image, scales=(1.0, 0.75, 0.5)):
#     """
#     Run CSRNet at multiple scales and average the counts.

#     Why: CSRNet was trained at a fixed scale. Real photos vary a lot in resolution
#     and shooting distance. Averaging across scales reduces this bias significantly
#     and gives more stable, accurate counts.

#     Returns:
#         count   (int)      - final estimated crowd count (averaged across scales)
#         density (ndarray)  - density map at scale 1.0 for visualisation
#     """
#     counts  = []
#     density_full = None

#     for i, scale in enumerate(scales):
#         # Resize by scale factor
#         w, h = pil_img.size
#         sw   = max(8, int(w * scale // 8) * 8)
#         sh   = max(8, int(h * scale // 8) * 8)
#         resized = pil_img.resize((sw, sh), Image.LANCZOS)

#         img_tensor = transform(resized).unsqueeze(0).to(device)

#         with torch.no_grad():
#             output = model(img_tensor)

#         density = output[0][0].cpu().numpy()
#         count_at_scale = float(density.sum())
#         counts.append(count_at_scale)

#         # Keep full-scale density map for display
#         if i == 0:
#             density_full = density

#     # Weighted average: give more weight to full scale, less to smaller scales
#     weights      = [0.6, 0.3, 0.1][:len(scales)]
#     final_count  = sum(c * w for c, w in zip(counts, weights))
#     final_count  = max(0, round(final_count))

#     print(f"[COUNT] Scale counts: {[round(c) for c in counts]} → Weighted avg: {final_count}")

#     return final_count, density_full


# # Fast single-scale version for video/live (speed matters more than accuracy)
# def run_model_fast(pil_img: Image.Image):
#     """Single-scale inference for real-time video/webcam use."""
#     resized    = make_divisible_by_8(pil_img, max_dim=640)  # smaller cap for speed
#     img_tensor = transform(resized).unsqueeze(0).to(device)

#     with torch.no_grad():
#         output = model(img_tensor)

#     density = output[0][0].cpu().numpy()
#     count   = max(0, round(float(density.sum())))
#     return count, density


# # ================= SAVE DENSITY MAP =================
# def save_density_map(density: np.ndarray, save_path: str):
#     """Save density map as a colour heatmap image."""
#     # Normalize density for better visualisation
#     d_norm = density.copy()
#     if d_norm.max() > 0:
#         d_norm = d_norm / d_norm.max()
#     plt.imsave(save_path, d_norm, cmap="jet")
#     plt.close("all")


# # ================= HELPERS =================
# def unique_filename(original: str) -> str:
#     ext  = os.path.splitext(original)[1].lower()
#     name = secure_filename(os.path.splitext(original)[0]) or "upload"
#     return f"{name}_{uuid.uuid4().hex[:8]}{ext}"

# def allowed(filename: str, allowed_set: set) -> bool:
#     return os.path.splitext(filename)[1].lower() in allowed_set

# def overlay_frame(frame, count, density):
#     """Draw count and alert overlays onto a BGR OpenCV frame."""
#     h_frame, w_frame = frame.shape[:2]

#     # Semi-transparent dark bar at top for readability
#     overlay = frame.copy()
#     cv2.rectangle(overlay, (0, 0), (w_frame, 110), (0, 0, 0), -1)
#     cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)

#     # Count text
#     cv2.putText(frame, f"People: {count}",
#                 (20, 45), cv2.FONT_HERSHEY_SIMPLEX,
#                 1.2, (0, 255, 80), 2, cv2.LINE_AA)

#     # Crowd alert
#     if count > THRESHOLD:
#         cv2.putText(frame, "! CROWD ALERT",
#                     (20, 90), cv2.FONT_HERSHEY_SIMPLEX,
#                     1.0, (0, 60, 255), 2, cv2.LINE_AA)

#     # ROI check
#     dh, dw = density.shape
#     r1, r2 = min(100, dh), min(300, dh)
#     c1, c2 = min(200, dw), min(400, dw)
#     roi_count = round(float(density[r1:r2, c1:c2].sum()))

#     if roi_count > ROI_THRESHOLD:
#         # Scale ROI back to frame coordinates
#         sx = w_frame / dw
#         sy = h_frame / dh
#         pt1 = (int(c1 * sx), int(r1 * sy))
#         pt2 = (int(c2 * sx), int(r2 * sy))
#         cv2.rectangle(frame, pt1, pt2, (0, 60, 255), 3)
#         cv2.putText(frame, f"ROI: {roi_count}",
#                     (pt1[0] + 4, pt1[1] - 8),
#                     cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 60, 255), 2, cv2.LINE_AA)

#     return frame


# # ================= FLASK APP =================
# app = Flask(__name__, static_folder="static", static_url_path="/static")
# app.config["MAX_CONTENT_LENGTH"] = 500 * 1024 * 1024  # 500 MB


# # ================= ROUTES =================
# @app.route("/", methods=["GET", "POST"])
# def index():
#     if request.method == "POST":
#         mode = request.form.get("mode", "").strip()

#         # ─── IMAGE ────────────────────────────────────────────────────────────
#         if mode == "image":
#             file = request.files.get("file")
#             if not file or file.filename == "":
#                 return render_template("index.html", error="No file selected.")
#             if not allowed(file.filename, ALLOWED_IMG):
#                 return render_template("index.html", error="Invalid file type. Use JPG or PNG.")

#             os.makedirs(UPLOAD_DIR, exist_ok=True)
#             filename = unique_filename(file.filename)
#             img_path  = os.path.join(UPLOAD_DIR, filename)
#             file.save(img_path)

#             pil_img = Image.open(img_path).convert("RGB")
#             pil_img = make_divisible_by_8(pil_img)

#             # Use multi-scale inference for best accuracy on still images
#             count, density = run_model_multiscale(pil_img)

#             density_name = "density_" + filename.rsplit(".", 1)[0] + ".jpg"
#             density_path = os.path.join(UPLOAD_DIR, density_name)
#             save_density_map(density, density_path)

#             # Confidence label based on image resolution
#             w, h = pil_img.size
#             if w * h > 800 * 600:
#                 confidence = "High"
#             elif w * h > 400 * 300:
#                 confidence = "Medium"
#             else:
#                 confidence = "Low (image too small)"

#             return render_template(
#                 "result.html",
#                 count      = count,
#                 image      = "uploads/" + filename,
#                 density    = "uploads/" + density_name,
#                 alert      = count > THRESHOLD,
#                 confidence = confidence,
#             )

#         # ─── VIDEO ────────────────────────────────────────────────────────────
#         elif mode == "video":
#             file = request.files.get("file")
#             if not file or file.filename == "":
#                 return render_template("index.html", error="No file selected.")
#             if not allowed(file.filename, ALLOWED_VID):
#                 return render_template("index.html", error="Invalid file type.")

#             os.makedirs(UPLOAD_DIR, exist_ok=True)
#             filename = unique_filename(file.filename)
#             vid_path  = os.path.join(UPLOAD_DIR, filename)
#             file.save(vid_path)

#             return render_template("video.html", video="uploads/" + filename)

#         # ─── LIVE ─────────────────────────────────────────────────────────────
#         elif mode == "live":
#             return render_template("live.html")

#         return render_template("index.html", error="Unknown mode.")

#     return render_template("index.html")


# # ================= VIDEO STREAM =================
# def generate_video(path: str):
#     cap = cv2.VideoCapture(path)
#     if not cap.isOpened():
#         return

#     frame_skip = 2   # process every Nth frame for speed; set to 1 for max accuracy
#     frame_idx  = 0
#     last_count   = 0
#     last_density = np.zeros((60, 80))

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_idx += 1
#         if frame_idx % frame_skip == 0:
#             pil_img            = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#             last_count, last_density = run_model_fast(pil_img)

#         frame = overlay_frame(frame, last_count, last_density)

#         ret2, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
#         if not ret2:
#             continue

#         yield (b"--frame\r\n"
#                b"Content-Type: image/jpeg\r\n\r\n" +
#                buffer.tobytes() + b"\r\n")

#     cap.release()


# @app.route("/video_feed/<path:filename>")
# def video_feed(filename):
#     full_path = os.path.join(UPLOAD_DIR, os.path.basename(filename))
#     if not os.path.isfile(full_path):
#         return "Video not found", 404
#     return Response(generate_video(full_path),
#                     mimetype="multipart/x-mixed-replace; boundary=frame")


# # ================= LIVE CAMERA =================
# def generate_live():
#     cap = cv2.VideoCapture(0)
#     if not cap.isOpened():
#         print("[WARN] Could not open webcam.")
#         return

#     frame_skip = 3   # webcam: run model every 3rd frame for smooth video
#     frame_idx  = 0
#     last_count   = 0
#     last_density = np.zeros((60, 80))

#     while True:
#         ret, frame = cap.read()
#         if not ret:
#             break

#         frame_idx += 1
#         if frame_idx % frame_skip == 0:
#             pil_img            = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
#             last_count, last_density = run_model_fast(pil_img)

#         frame = overlay_frame(frame, last_count, last_density)

#         ret2, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
#         if not ret2:
#             continue

#         yield (b"--frame\r\n"
#                b"Content-Type: image/jpeg\r\n\r\n" +
#                buffer.tobytes() + b"\r\n")

#     cap.release()


# @app.route("/live_feed")
# def live_feed():
#     return Response(generate_live(),
#                     mimetype="multipart/x-mixed-replace; boundary=frame")


# # ================= MAIN =================
# if __name__ == "__main__":
#     app.run(debug=True, threaded=True)




import os
import cv2
import time
import torch
import uuid
import requests
import numpy as np
from flask import Flask, render_template, request, Response
from werkzeug.utils import secure_filename
from PIL import Image
from torchvision import transforms
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import CSRNet

# ================= DEVICE =================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"[INFO] Using device: {device}")

# ================= PATHS =================
BASE_DIR   = os.path.abspath(os.path.dirname(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
UPLOAD_DIR = os.path.join(STATIC_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ================= CONSTANTS =================
THRESHOLD     = 100
ROI_THRESHOLD = 50

# ================= TELEGRAM CONFIG =================
TELEGRAM_BOT_TOKEN = "8246938288:AAEGJrYi5MujMQBWqrGU1qAs77mBK54EY3s"
TELEGRAM_CHAT_ID   = "YOUR_CHAT_ID"

ALERT_COOLDOWN = 60
last_alert_time = 0

# ================= TELEGRAM ALERT FUNCTION =================
def send_telegram_alert(count):
    global last_alert_time
    current_time = time.time()

    if current_time - last_alert_time > ALERT_COOLDOWN:
        try:
            message = f"🚨 Crowd Alert!\nPeople Count: {count}\nThreshold: {THRESHOLD}"

            url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "text": message
            }

            requests.post(url, data=payload, timeout=5)
            print("[ALERT] Telegram message sent")
            last_alert_time = current_time

        except Exception as e:
            print("[ERROR] Telegram alert failed:", e)

# ================= LOAD MODEL =================
def load_model():
    net = CSRNet(load_weights=True)
    weights_path = os.path.join(BASE_DIR, "weights.pth")
    checkpoint = torch.load(weights_path, map_location=device)

    state = checkpoint.get("state_dict", checkpoint)
    state = {k.replace("module.", ""): v for k, v in state.items()}

    net.load_state_dict(state, strict=True)
    net.to(device)
    net.eval()
    print("[INFO] Model loaded successfully.")
    return net

model = load_model()

# ================= TRANSFORM =================
transform = transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std =[0.229, 0.224, 0.225]
    )
])

# ================= FAST INFERENCE =================
def run_model_fast(pil_img):
    img_tensor = transform(pil_img).unsqueeze(0).to(device)
    with torch.no_grad():
        output = model(img_tensor)

    density = output[0][0].cpu().numpy()
    count   = max(0, round(float(density.sum())))
    return count, density

# ================= OVERLAY =================
def overlay_frame(frame, count, density):

    cv2.putText(frame, f"People: {count}",
                (20, 40), cv2.FONT_HERSHEY_SIMPLEX,
                1.1, (0,255,0), 2)

    if count > THRESHOLD:
        cv2.putText(frame, "CROWD ALERT!",
                    (20,80), cv2.FONT_HERSHEY_SIMPLEX,
                    1.0, (0,0,255), 2)
        send_telegram_alert(count)

    # ROI detection
    dh, dw = density.shape
    r1, r2 = min(100, dh), min(300, dh)
    c1, c2 = min(200, dw), min(400, dw)
    roi_count = round(float(density[r1:r2, c1:c2].sum()))

    if roi_count > ROI_THRESHOLD:
        sx = frame.shape[1] / dw
        sy = frame.shape[0] / dh
        pt1 = (int(c1*sx), int(r1*sy))
        pt2 = (int(c2*sx), int(r2*sy))
        cv2.rectangle(frame, pt1, pt2, (0,0,255), 3)

    return frame

# ================= FLASK APP =================
app = Flask(__name__)

# ================= IMAGE =================
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":

        mode = request.form.get("mode")

        if mode == "image":
            file = request.files.get("file")
            filename = secure_filename(file.filename)
            path = os.path.join(UPLOAD_DIR, filename)
            file.save(path)

            img = Image.open(path).convert("RGB")
            count, density = run_model_fast(img)

            if count > THRESHOLD:
                send_telegram_alert(count)

            density_path = os.path.join(UPLOAD_DIR, "density_"+filename)
            plt.imsave(density_path, density, cmap="jet")

            return render_template("result.html",
                                   count=count,
                                   image="uploads/"+filename,
                                   density="uploads/density_"+filename)

        if mode == "video":
            file = request.files.get("file")
            filename = secure_filename(file.filename)
            path = os.path.join(UPLOAD_DIR, filename)
            file.save(path)
            return render_template("video.html", video=filename)

        if mode == "live":
            return render_template("live.html")

    return render_template("index.html")

# ================= VIDEO STREAM =================
def generate_video(path):
    cap = cv2.VideoCapture(path)
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        count, density = run_model_fast(pil_img)
        frame = overlay_frame(frame, count, density)

        ret2, buffer = cv2.imencode(".jpg", frame)
        if not ret2:
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')

    cap.release()

@app.route("/video_feed/<filename>")
def video_feed(filename):
    return Response(generate_video(os.path.join(UPLOAD_DIR, filename)),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# ================= LIVE =================
def generate_live():
    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        pil_img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        count, density = run_model_fast(pil_img)
        frame = overlay_frame(frame, count, density)

        ret2, buffer = cv2.imencode(".jpg", frame)
        if not ret2:
            continue

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' +
               buffer.tobytes() + b'\r\n')

    cap.release()

@app.route("/live_feed")
def live_feed():
    return Response(generate_live(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

# ================= MAIN =================
if __name__ == "__main__":
    app.run(debug=True, threaded=True)