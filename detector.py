"""
YOLO inference pipeline.

Responsibilities:
- Capture frames using DXCam
- Run YOLO tracking
- Smooth tracked boxes
- Filter detections
- Forward results to the overlay
"""
import time
import dxcam
import torch

from ultralytics import YOLO

from config import MODEL_PATH, FPS, REGION, BOX_WIDTH, SMOOTHING_ALPHA, MY_TEAM

# Enable CUDA optimizations for maximum throughput
torch.backends.cudnn.benchmark = True
torch.backends.cuda.matmul.allow_tf32 = True
torch.set_float32_matmul_precision("high")


class YOLODetector:
    def __init__(self, overlay):
        self.overlay = overlay

    def run(self):
        """
        Main detection loop.
        """

        camera = dxcam.create(
            output_idx=0,
            output_color="BGR",
        )

        camera.start(
            target_fps=FPS,
            region=REGION,
        )

        # Model weights are intentionally excluded from the repository.
        model = YOLO(MODEL_PATH)

        model.eval()
        model.fuse()

        # FP16 inference significantly improves
        # throughput on modern NVIDIA GPUs.
        model = model.to("cuda").half()

        tracked = {}

        # ----------------------------
        # 5-second profiler
        # ----------------------------
        frame_count = 0
        fps_start = time.perf_counter()

        total_capture = 0.0
        total_infer = 0.0
        total_post = 0.0
        total_overlay = 0.0
        # 
        delay = 5.0

        while True:

            # ---------------- Capture ----------------
            t0 = time.perf_counter()
            img = camera.get_latest_frame()
            t1 = time.perf_counter()

            # ---------------- Inference ----------------
            with torch.inference_mode():
                results = model.track(
                    img,
                    imgsz=BOX_WIDTH,
                    rect=True,
                    iou=0.25,
                    persist=True,
                    tracker="bytetrack.yaml",
                    verbose=False,
                )[0]

            t2 = time.perf_counter()

            boxes_to_draw = []

            # ---------------- Post-processing ----------------
            for box in results.boxes:

                if box.id is None:
                    continue

                conf = float(box.conf[0])

                # Filter out low-confidence detections
                if conf < 0.5 :
                    continue

                track_id = int(box.id.item())

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                if track_id in tracked:

                    px1, py1, px2, py2 = tracked[track_id]

                    x1 = int(px1 * SMOOTHING_ALPHA + x1 * (1 - SMOOTHING_ALPHA))
                    y1 = int(py1 * SMOOTHING_ALPHA + y1 * (1 - SMOOTHING_ALPHA))
                    x2 = int(px2 * SMOOTHING_ALPHA + x2 * (1 - SMOOTHING_ALPHA))
                    y2 = int(py2 * SMOOTHING_ALPHA + y2 * (1 - SMOOTHING_ALPHA))

                tracked[track_id] = (x1, y1, x2, y2)

                cls = int(box.cls[0])
                class_name = model.names[cls][:-1]

                if MY_TEAM == "CT" and class_name == "counter_terrorist":
                    continue

                if MY_TEAM == "T" and class_name == "terrorist":
                    continue

                boxes_to_draw.append(
                    (x1, y1, x2, y2, conf, cls, class_name)
                )

            t3 = time.perf_counter()

            # ---------------- Overlay ----------------
            self.overlay.set_boxes(boxes_to_draw)

            t4 = time.perf_counter()

            # ---------------- ACCUMULATE STATS ----------------
            total_capture += (t1 - t0)
            total_infer += (t2 - t1)
            total_post += (t3 - t2)
            total_overlay += (t4 - t3)

            frame_count += 1

            # ---------------- REPORT EVERY 5 SECONDS ----------------
            elapsed = time.perf_counter() - fps_start

            if elapsed >= delay:

                fps = frame_count / elapsed

                print(
                    f"\nFPS={fps:.2f} | "
                    f"capture={(total_capture / frame_count) * 1000:.2f}ms | "
                    f"infer={(total_infer / frame_count) * 1000:.2f}ms | "
                    f"post={(total_post / frame_count) * 1000:.2f}ms | "
                    f"overlay={(total_overlay / frame_count) * 1000:.2f}ms | "
                    f"total={((total_capture + total_infer + total_post + total_overlay) / frame_count) * 1000:.2f}ms\n"
                )

                frame_count = 0
                fps_start = time.perf_counter()

                total_capture = 0.0
                total_infer = 0.0
                total_post = 0.0
                total_overlay = 0.0