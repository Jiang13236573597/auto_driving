#!/usr/bin/env sh
set -eu

printf 'Architecture: %s\n' "$(uname -m)"
for file in /etc/os-release /etc/nv_tegra_release; do
    if [ -r "$file" ]; then head -n 4 "$file"; fi
done
if command -v dpkg-query >/dev/null 2>&1; then
    for package in nvidia-jetpack nvidia-l4t-core libnvinfer-bin; do
        dpkg-query -W "$package" 2>/dev/null || printf '%s: not installed\n' "$package"
    done
fi
python3 - <<'PY'
import importlib.util
import sys
print("Python:", sys.version.split()[0])
for name in ("numpy", "cv2", "torch", "tensorrt", "rclpy"):
    print(name, "found" if importlib.util.find_spec(name) else "not found")
PY
df -h .
