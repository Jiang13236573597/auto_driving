"""Plot small labeled traces without a GUI or plotting dependency."""
from html import escape
from pathlib import Path


def plot(path, series, x_label, y_label, equal_scale=False):
    width, height, edge = 640, 390, 54
    all_points = [point for points in series.values() for point in points]
    if not all_points:
        raise ValueError("Empty plot")
    xs, ys = zip(*all_points)
    x_min, y_min = min(xs), min(ys)
    x_span, y_span = max(max(xs) - x_min, 0.1), max(max(ys) - y_min, 0.1)
    sx, sy = (width - 2 * edge) / x_span, (height - 2 * edge) / y_span
    if equal_scale:
        sx = sy = min(sx, sy)
    colors = ("#0077b6", "#e76f51", "#19856a", "#8952b3")
    elements = []
    for i, (name, points) in enumerate(series.items()):
        color = colors[i % len(colors)]
        coords = " ".join(f"{edge + (x - x_min) * sx:.2f},{height - edge - (y - y_min) * sy:.2f}"
                          for x, y in points)
        elements.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2"/>')
        elements.append(f'<text x="{edge + i * 143}" y="24" fill="{color}">{escape(name)}</text>')
    for i in range(6):
        x_px = edge + (width - 2 * edge) * i / 5
        y_px = height - edge - (height - 2 * edge) * i / 5
        x_value = x_min + (x_px - edge) / sx
        y_value = y_min + (height - edge - y_px) / sy
        elements.append(f'<text x="{x_px:.1f}" y="{height-edge+17}" text-anchor="middle">'
                        f'{x_value:.2f}</text>')
        elements.append(f'<text x="{edge-5}" y="{y_px+4:.1f}" text-anchor="end">'
                        f'{y_value:.2f}</text>')
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
        '<rect width="100%" height="100%" fill="white"/>'
        f'<path d="M{edge} {edge}V{height-edge}H{width-edge}" stroke="#555" fill="none"/>'
        f'<text x="{width/2}" y="{height-10}">{escape(x_label)}</text>'
        f'<text transform="translate(12 {height/2}) rotate(-90)">{escape(y_label)}</text>'
        + "".join(elements) + '</svg>\n'
    )
