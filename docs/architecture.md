# Architecture

BevTesla turns one to eight calibrated video streams into a 3D view in Rerun. Depth is
estimated per frame (Depth Anything V2 Metric Outdoor Small), converted to metric points,
oriented as Gaussian splats and rendered with the detections on top. Everything in the
repository works on CPU, but the default commands assume CUDA for geometry and depth.

This document describes how the code is organised. Setup, calibration and field
behaviour live in [README.md](../README.md), [cameras.md](cameras.md) and [av2.md](av2.md).

## Layout

- `src/bevtesla/`: the whole Python package, library modules and CLI entry points
  (`python -m bevtesla.<module>`).
- `tests/`: one `unittest` module per concern, importing `bevtesla.*`.
- `configs/`: JSON camera calibration examples; `models/`: the ego GLB;
  `rerun_live_web/`: the static web view served by `rerun_relay.py`.
- `pyproject.toml`: dependencies, ruff configuration and the src layout; `uv sync`
  creates the environment and installs the package in editable mode.

## Entry points

| Command | Pipeline | Adds |
| --- | --- | --- |
| `uv run python -m bevtesla.live_reality --config …` | `stream_sources` → DA2 → `multicam_av2.make_camera_splats` → Rerun | YOLO detections and per-camera Kalman IDs |
| `uv run python -m bevtesla.main --video …` | single dashcam, `pointcloud` + `fusion` | temporal fusion, PLY snapshots, lane and road helpers |
| `uv run python -m bevtesla.multicam_reality --input …` | eight AV2 cameras with dataset calibration and poses | dataset-assisted replay |
| `uv run python -m bevtesla.temporal_av2` | replay of an existing RRD | short static history and tracked-object retention |

`live_reality.py` is the current path. `main.py` is the earlier single-camera pipeline,
kept for its PLY export and its short fusion; it is not a subset of the live mode.

## Data flow, live mode

1. `stream_sources.load_config` reads the JSON contract: named sources, intrinsics, pose,
   optional `capture` request. `MultiCameraSource` opens files, USB devices or RTSP
   streams and returns synchronised frames. Files are read frame by frame to their end;
   live sources keep only the newest frame and reject bundles whose skew exceeds
   `--max-skew-ms`.
2. DA2 runs once, shared by all cameras, and returns a metric depth map per frame in the
   host image size. Intrinsics are rescaled from the calibration resolution in
   `make_camera_splats`.
3. `preprocess.sky_mask` removes sky regions before they become points; the older path
   adds hood masking and `DepthStabilizer`.
4. Points are unprojected with the configured `rotation_world_from_camera_xyzw` and
   `translation_world_from_camera_m`, then drawn as oriented splats (stride 2, cut at
   60 m in the live path).
5. `stream_detections` batches YOLO per bundle and tracks each camera separately. The 3D
   boxes are approximations from estimated depth and class dimensions, not measurements.
6. `live_reality.make_blueprint` holds the Rerun layout of the live view; `main.py` uses
   `viewer_blueprint.save_blueprint`, and `multicam_av2.save_blueprint` the AV2 one.
   `ego_car.log_ego_car` places the CC0 ego model from `models/ego_graphite_sedan.glb`;
   `--rrd FILE` records instead of opening the web viewer.

## Module map

- Input and synchronisation: `stream_sources.py`, `make_av2_stream_config.py`,
  `download_av2_eight.py`.
- Single-frame vision: `preprocess.py` (sky, hood, depth stabilisation), `pointcloud.py`
  (intrinsics, projection, PLY and splat writers), `fusion.py` (temporal fusion of the
  short dashcam history), `box_fit.py`, `lane_path.py`, `road_surface.py`,
  `online_scene.py`.
- Detection and tracking: `stream_detections.py`, `dynamic_retention.py`.
- Splats and geometry: `multicam_av2.py` (camera splats, AV2 calibration, blueprint),
  `cuda_splats.py` (GPU unprojection), `depth_lidar.py` and `multicam_lidar.py`
  (XYZ-only LiDAR-style output), `av2_scale.py`, `av2_road.py`, `av2_visibility.py`.
- AV2 replay: `multicam_reality.py`, `temporal_av2.py`, `sparse_history.py`,
  `rolling_av2.py`, `refine_av2.py`, `rerun_relay.py`, `tsdf_av2_ab.py`.
- Display-only adjustments, applied to copies sent to Rerun: `visual_road.py`,
  `visual_cleanup.py`, `visual_cross_check.py`. They never write back into stored depth,
  poses or history.
- Export and demo: `export_reality_mp4.py`, `export_reality_mp4_lowram.py`,
  `export_reality_mp4_segments.py`, `export_rrd_view_mp4.py`,
  `make_paper_demo_transition.py`, `convert_ply.py`.
- Tests: `tests/`, geometry, capture, tracking, fusion, visual filters and Rerun API
  calls.

## Frames and conventions

The vehicle frame is X right, Y forward, Z up, in metres. Each camera carries a fixed
pose in that frame; its name carries no calibration. Pixel coordinates are right and
down, the optical axis points forward, and lens distortion is not modelled. AV2 replay
uses the dataset ego poses instead of the configured fixed poses, which is why its
boxes and its temporal history are not comparable to live detections.

## Limits

DA2 depth is an estimate, not measured LiDAR: more vertices or larger splats add no
metric detail, and surfaces no camera has seen have no verified geometry. MP4 frame rate
is playback rate, not reconstruction throughput. The output is an experimental
visualisation, not validated vehicle-control geometry.