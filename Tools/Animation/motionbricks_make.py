"""MotionBricks (NVIDIA) als offline animatiemaker: beweging tussen houdingen uit bronclips -> BVH (SOMA-skelet).

Roadmap "MotionBricks uitproberen" (2026-11-25; docs/research/MOTIONBRICKS.md). MotionBricks staat in
C:/ExoTools/motionbricks (eigen uv-omgeving, model SOMA fp16 via git lfs). De BVH gaat daarna door de Kimodo-keten
(Tools/Animation/bvh_to_fbx.py -> Tools/Unreal/setup_kimodo_retarget.py): zelfde SOMA-skelet.

Werking: context = 4 houdingen uit de bronclip (eindigend op --context), doel = 4 houdingen uit een (andere) clip op
--target; meerdere --target's worden aan elkaar geregen (de laatste 4 gegenereerde houdingen = de volgende context).
Alles in SOMA-modelruimte (Y omhoog, zoals BVH). Uitvoer: BVH met de header van de bronclip (Root blijft nul).

LET OP licentie: de voorbeeldclips van MotionBricks (assets/motions, Bones) zijn alleen voor evaluatie. Voor het spel
de doelhoudingen uit eigen clips halen (GASP, gekochte mocap, eigen opnames) en die als --clip/--target-clip opgeven.

Gebruik (vanuit de repo-root):
  C:/ExoTools/motionbricks/.venv/Scripts/python.exe Tools/Animation/motionbricks_make.py \
      --clip <bron.bvh> --context 1.0 --target 1.8 --target 3.4 --out Saved/MotionBricks/test.bvh
  (optioneel --target-clip <ander.bvh> voor de doelhoudingen)
"""
import argparse
import sys
from pathlib import Path

MB_ROOT = Path("C:/ExoTools/motionbricks")
sys.path.insert(0, str(MB_ROOT))

import numpy as np  # noqa: E402
import warp as wp  # noqa: E402
from scipy.spatial.transform import Rotation  # noqa: E402

from motionbricks.io.bvh import load_bvh  # noqa: E402
from motionbricks.io.usd import load_skeleton_from_usd  # noqa: E402
from motionbricks.io.utils import SOMA_SKELETON_PRIM_PATH, get_asset_file  # noqa: E402
from motionbricks.model.contract import MODEL_POSES_PER_TOKEN, MODEL_SAMPLE_RATE  # noqa: E402
from motionbricks.model.soma.contract import SOMA_N1_FP16_ONNX_PATH  # noqa: E402
from motionbricks.model.soma.engine import MotionBricksSOMAEngine  # noqa: E402


def read_header(bvh_path):
    """Header van een BVH (tot en met 'MOTION') en per gewricht (naam, kanalen) in volgorde."""
    lines = Path(bvh_path).read_text(encoding="utf-8").splitlines()
    end = next(i for i, ln in enumerate(lines) if ln.strip().upper() == "MOTION")
    joints, name = [], None
    for ln in lines[:end]:
        t = ln.split()
        if t and t[0] in ("ROOT", "JOINT"):
            name = t[1].split(":")[-1]
        elif t and t[0] == "CHANNELS" and name:
            joints.append((name, t[2:]))
    return lines[:end], joints


def write_bvh(path, header_lines, joints, skeleton, local_np):
    """local_np: [frames, joints, 7] (positie xyz in m, quaternion xyzw) in de volgorde van skeleton.joint_names."""
    index = {n: i for i, n in enumerate(skeleton.joint_names)}
    rows = []
    for f in range(local_np.shape[0]):
        vals = []
        for name, channels in joints:
            i = index.get(name)
            pos = local_np[f, i, :3] * 100.0 if i is not None else np.zeros(3)          # m -> cm
            quat = local_np[f, i, 3:7] if i is not None else np.array([0.0, 0.0, 0.0, 1.0])
            rot_ch = [c for c in channels if c.lower().endswith("rotation")]
            order = "".join(c[0].upper() for c in rot_ch)                            # intrinsiek, zoals BVH
            eul = Rotation.from_quat(quat).as_euler(order, degrees=True) if order else []
            k = 0
            for c in channels:
                if c.lower().endswith("position"):
                    vals.append(pos["xyz".index(c[0].lower())])
                else:
                    vals.append(eul[k])
                    k += 1
        rows.append(" ".join(f"{v:.5f}" for v in vals))
    path.parent.mkdir(parents=True, exist_ok=True)
    out = header_lines + ["MOTION", f"Frames: {len(rows)}", f"Frame Time: {1.0 / MODEL_SAMPLE_RATE:.8f}"] + rows
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--clip", required=True, help="bronclip (BVH, SOMA) voor de context")
    ap.add_argument("--target-clip", help="clip voor de doelhoudingen (standaard dezelfde)")
    ap.add_argument("--context", type=float, default=1.0, help="tijd (s) waarop de context eindigt")
    ap.add_argument("--target", type=float, action="append", required=True, help="tijd (s) van de doelhoudingen")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    wp.init()
    wp.set_device("cuda:0")
    skeleton = load_skeleton_from_usd(get_asset_file("human", "soma_base_skel_minimal_no_root.usd"), SOMA_SKELETON_PRIM_PATH)
    clip = load_bvh(args.clip, skeleton)
    tclip = load_bvh(args.target_clip, skeleton) if args.target_clip else clip
    header, joints = read_header(args.clip)
    engine = MotionBricksSOMAEngine(SOMA_N1_FP16_ONNX_PATH)          # modelruimte = BVH-ruimte (Y omhoog)
    parts = []
    with engine as eng, wp.ScopedStream(eng.stream):
        context = eng.create_input(skeleton)
        target = eng.create_input(skeleton)
        output = eng.create_output(skeleton)
        ctx = wp.empty_like(context.poses)
        tgt = wp.empty_like(context.poses)
        start = args.context - (MODEL_POSES_PER_TOKEN - 1) / MODEL_SAMPLE_RATE
        for k in range(MODEL_POSES_PER_TOKEN):
            clip.sample(start + k / MODEL_SAMPLE_RATE, ctx[k], stream=eng.stream)
        for t in args.target:
            for k in range(MODEL_POSES_PER_TOKEN):
                tclip.sample(t + k / MODEL_SAMPLE_RATE, tgt[k], stream=eng.stream)
            context.update_from_poses(ctx, stream=eng.stream)
            target.update_from_poses(tgt, stream=eng.stream)
            eng.generate_animation(context, target, output)
            eng.synchronize()
            n = output.num_frames
            parts.append(output.poses[:n].numpy())
            print(f"[EW] motionbricks: doel {t:.2f} s -> {n} frames ({n / MODEL_SAMPLE_RATE:.2f} s)")
            ctx = wp.clone(output.poses[n - MODEL_POSES_PER_TOKEN:n])
    local = np.concatenate(parts, axis=0).reshape(-1, skeleton.num_joints, 7)
    out = Path(args.out)
    write_bvh(out, header, joints, skeleton, local)
    print(f"[EW] motionbricks: {local.shape[0]} frames -> {out}")


if __name__ == "__main__":
    main()
