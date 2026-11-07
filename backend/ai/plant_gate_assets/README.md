# Plant gate assets

`mobilenet_plant_gate.pt` — MobileNetV3-Small binary classifier (plant vs non-plant), fp16 state_dict.

- Trained on ~700 plant leaf images (from cleaned disease dataset) + ~700 non-plant images.
- Val accuracy ≈ 0.99 at the packaged confident threshold 0.57 (`PLANT_GATE_THRESHOLD`).
- Hard reject is separate: `PLANT_GATE_HARD_REJECT` default **0.02**. Rollout checks scored food/person/bus at 0.0 and a random non-plant at 0.0003. Field and multi-leaf shots that landed below 0.57 but above that cluster are passed to YOLO instead of `not_plant`.
- Deploy path on the 1.6GB ECS: `backend/ai/plant_gate_assets/mobilenet_plant_gate.pt`.
- Do **not** load full CLIP ViT-B/32 on that host (OOM). This gate adds ~15MB RSS when YOLO/torch is already loaded.

The weight file is kept out of git by default (binary). Copy from the production host or rebuild with the training script used in the gate rollout.

YOLOv8-cls v3 (67 classes) and v4 (74 classes) each add a non-plant class (`other`, YOLO index 1, display name 「非植物/无关图片」). After this gate, a top-1 of that class is returned as `reason=other_class`. Keep this MobileNet gate. Do not load CLIP. Deploy `models/best.pt` and `models/class_names.json` from the same training run, and only after a local full-pipeline check.
