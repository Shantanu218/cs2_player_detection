# CS2 Real-Time Object Detection Overlay

[![Watch on YouTube](https://img.shields.io/badge/YouTube-Watch_Full_Demo-FF0000?style=for-the-badge&logo=youtube&logoColor=white)](https://www.youtube.com/watch?v=F-zyG7Car6M)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO-008B8B?style=for-the-badge)
![CUDA](https://img.shields.io/badge/CUDA-76B900?style=for-the-badge&logo=nvidia&logoColor=white)
![PyQt6](https://img.shields.io/badge/PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![ByteTrack](https://img.shields.io/badge/ByteTrack-FF6F00?style=for-the-badge)
![DXCam](https://img.shields.io/badge/DXCam-4B4B4B?style=for-the-badge)

A real-time computer vision system that detects and tracks Counter-Strike 2 players using a custom-trained YOLO model and displays detections through a transparent desktop overlay.

## Demo

<div align="center">
  <a href="https://www.youtube.com/watch?v=F-zyG7Car6M">
    <img src="https://img.youtube.com/vi/F-zyG7Car6M/maxresdefault.jpg" alt="Building a real-time player detection system for CS2 - YouTube Demo" width="720" />
  </a>
  <p>
    <a href="https://www.youtube.com/watch?v=F-zyG7Car6M"><strong>Watch the full walkthrough &amp; live demo on YouTube</strong></a>
  </p>
</div>

The demo shows:
- Real-time player detection (~85 FPS / ~11.8ms pipeline latency)
- Persistent multi-object bounding box tracking with ByteTrack
- Live transparent click-through overlay rendering

> A local clip (`assets/demo.mp4`) and 50 annotated frames from the training dataset are also included in the [`assets/`](assets/) folder for reference.

## Features

* Real-time player detection in live Counter-Strike 2 gameplay
* Custom-trained YOLO object detection model
* Detection of Terrorist and Counter-Terrorist player classes
* Multi-object tracking using ByteTrack
* GPU-accelerated inference with PyTorch and CUDA
* Transparent click-through overlay built with PyQt6
* High-performance screen capture using DXCam
* Bounding box stabilization through temporal smoothing

## Requirements

* **OS:** Windows only (relies on `pywin32` and `dxcam`, both Windows-specific)
* **Python:** 3.10
* **GPU:** NVIDIA GPU with up-to-date drivers and CUDA support

## Installation

```bash
git clone https://github.com/Shantanu218/cs2-player-overlay.git
cd cs2-player-overlay

pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Ensure:

* CUDA-compatible GPU is installed
* NVIDIA drivers are up to date
* You have supplied your own trained model weights in `models/`

## Model Weights

The trained model weights (`best.pt`) are **not included** in this repository.

To run this project, you'll need to train your own model on a similar annotated dataset and place the resulting weights file in the `models/` directory.

## Project Structure

```
CS2_DETECTION_OVERLAY/
│
├── assets/
│   ├── dataset_sample/
│   └── demo.mp4
│
├── models/
│   └── .gitkeep
│
├── config.py
├── detector.py
├── overlay.py
├── main.py
│
├── README.md
└── requirements.txt
```

## Project Overview

This project was developed to explore the complete computer vision workflow, from dataset creation and model training to real-time deployment.

The system captures gameplay frames, performs object detection using a custom-trained YOLO model, tracks players across frames, and renders detections through an on-screen overlay. The application is optimized for low-latency inference and high frame-rate operation.

## Dataset Creation

1. Captured gameplay footage from Counter-Strike 2.
2. Extracted and selected representative frames.
3. Manually annotated player models using bounding boxes.
4. Created two object classes:
   * Terrorist
   * Counter-Terrorist
5. Trained and validated multiple YOLO architectures.

Dataset size: 2,500+ annotated images.

## System Architecture

Screen Capture → Frame Preprocessing → Object Detection → Object Tracking → Temporal Smoothing → Overlay

## Performance Optimizations

* FP16 inference
* CUDA acceleration
* Model fusion (Conv + BatchNorm)
* Region-of-interest processing
* Multi-threaded architecture
* Detection smoothing

## Engineering Decisions & Design Choices

### Why Build a Custom Dataset?

Counter-Strike 2 player models differ significantly from common object detection datasets such as COCO. Existing datasets did not contain the specific player classes required for this project, so a custom dataset was created by collecting gameplay footage and manually annotating over 2,500 images with bounding boxes.

### Why YOLO?

Several object detection architectures were considered, but YOLO was selected because it provides an excellent balance between detection accuracy and inference speed. Since the goal was real-time deployment, low-latency inference was prioritized alongside detection performance.

### Why Train Multiple Model Variants?

YOLO Nano, Small, and Medium models were trained and evaluated to understand the trade-off between accuracy and runtime performance. Larger models generally achieved higher detection accuracy but required additional computational resources, while smaller models provided faster inference.

### Why Use DXCam Instead of OpenCV?

Early prototypes explored traditional screen capture approaches, including OpenCV-based methods. Performance testing showed that DXCam provided substantially lower latency and higher frame capture rates, making it better suited for real-time object detection workloads.

### Why Restrict Detection to a Region of Interest?

Instead of processing the entire screen, inference is performed on a centered region around the player's crosshair. This significantly reduces computational requirements while focusing detection on the area most relevant to gameplay.

### Why Use GPU Acceleration?

Object detection is computationally expensive, particularly when running at high frame rates. PyTorch CUDA acceleration was used to execute inference on the GPU, allowing the system to maintain responsive real-time performance.

### Why Use FP16 Inference?

Half-precision (FP16) inference reduces memory usage and improves throughput on modern NVIDIA GPUs. The model was converted from FP32 to FP16 after optimization to achieve faster inference with minimal impact on detection quality.

### Why Fuse Convolution and Batch-Normalization Layers?

Model fusion combines convolution and batch-normalization operations into a single computation during inference. This reduces overhead and improves runtime performance without changing model predictions.

### Why Use ByteTrack?

Raw object detection can produce unstable results when objects are temporarily occluded or missed between frames. ByteTrack was integrated to maintain persistent player identities and improve consistency across consecutive detections.

### Why Apply Temporal Smoothing?

Bounding boxes generated by object detectors often fluctuate slightly between frames. Temporal smoothing was implemented to reduce visual jitter and provide a more stable overlay experience.

### Why Use a Separate Detection Thread?

Object detection is significantly slower than GUI rendering. Running inference in a dedicated thread prevents the user interface from freezing and allows screen capture, detection, and rendering to operate concurrently.

### Why Build a Transparent Overlay?

The goal was to visualize detections in real time without modifying the game itself. A transparent click-through PyQt overlay allows bounding boxes and confidence scores to be displayed while preserving normal mouse and keyboard interaction.

### Why Use a Click-Through Window?

The overlay should not interfere with gameplay. The window was configured to ignore mouse events and remain transparent to user input, ensuring the application could run seamlessly on top of the game.

### Why Use Object Tracking Instead of Detection Alone?

Running detection alone on every frame can result in inconsistent object localization and identity switching. Tracking provides continuity between frames, producing smoother and more reliable visualizations.

## Results

- Successfully trained a custom YOLO model on 2,500+ annotated images
- Achieved real-time inference on live gameplay footage, averaging **~85 FPS** with a full pipeline latency of **~11.8ms**
- Stable multi-object tracking across frames using ByteTrack
- Fully functional desktop overlay with low-latency rendering

### Measured Performance

Averaged across sample runs on the target hardware:

| Stage | Avg. time |
|---|---|
| Screen capture | 0.15ms |
| Inference | 11.42ms |
| Post-processing | 0.09ms |
| Overlay rendering | 0.13ms |
| **Total pipeline** | **~11.79ms** |

This corresponds to an average of **~85 FPS**, ranging from 77.81–97.45 FPS depending on scene complexity.

## Future Improvements

* Support body-part detection to improve player detection and provide more precise player localization.
* TensorRT deployment
* Performance benchmarks dashboard
* Configurable overlay settings

## Disclaimer

This project was created for educational and computer vision research purposes. It demonstrates real-time object detection, object tracking, and deployment techniques using game footage as the data source.
