import argparse
from pathlib import Path
import shlex
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--onnx", required=True, type=Path)
    parser.add_argument("--fp16-onnx", type=Path, help="Explicit mixed-precision graph for TRT 11")
    parser.add_argument("--major", required=True, choices=["10", "11"])
    parser.add_argument("--trtexec", default=shutil.which("trtexec") or "/usr/src/tensorrt/bin/trtexec")
    parser.add_argument("--print-only", action="store_true")
    args = parser.parse_args()
    out = Path("output")
    graphs = [("fp32", args.onnx, ["--noTF32"])]
    if args.major == "10":
        graphs.append(("fp16", args.fp16_onnx or args.onnx,
                       ["--noTF32"] if args.fp16_onnx else ["--noTF32", "--fp16"]))
    elif args.fp16_onnx:
        graphs.append(("fp16", args.fp16_onnx, ["--noTF32"]))
    else:
        print("TensorRT 11: supply a validated typed graph via --fp16-onnx for the FP16 comparison")
    for name, model, flags in graphs:
        command = [args.trtexec, f"--onnx={model}", f"--saveEngine={out / (name + '.engine')}",
                   *flags, "--warmUp=500", "--duration=3"]
        print(shlex.join(command), flush=True)
        if not args.print_only:
            if not model.is_file():
                parser.error(f"Missing ONNX model {model}")
            out.mkdir(exist_ok=True)
            with (out / f"{name}.log").open("w") as file:
                subprocess.run(command, stdout=file, stderr=subprocess.STDOUT, check=True)
            print(f"See output/{name}.log")


if __name__ == "__main__":
    main()
