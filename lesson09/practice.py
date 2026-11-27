"""Train a tiny binary CNN on deterministic, independently generated images."""
import argparse
import csv
from pathlib import Path

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset


def synthetic(count, seed):
    generator = torch.Generator().manual_seed(seed)
    values = torch.rand(count, 1, 24, 24, generator=generator) * 0.25
    labels = torch.arange(count) % 2
    for index in range(count):
        column = int(torch.randint(3, 20, (1,), generator=generator).item())
        if labels[index]:
            values[index, 0, 3:21, column:column + 2] += 0.65
        else:
            # Same bright-pixel count, different geometry.
            rows = torch.randperm(22, generator=generator)[:18] + 1
            columns = torch.randint(1, 22, (18,), generator=generator)
            values[index, 0, rows, columns] += 0.65
            values[index, 0, rows, columns + 1] += 0.65
    return TensorDataset(values, labels)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=8)
    args = parser.parse_args()
    if args.epochs < 1:
        parser.error("--epochs must be positive")
    torch.manual_seed(17)
    torch.set_num_threads(1)
    training = DataLoader(synthetic(512, 17), batch_size=32, shuffle=True)
    validation = DataLoader(synthetic(160, 99), batch_size=32)
    model = nn.Sequential(nn.Conv2d(1, 8, 5, padding=2), nn.ReLU(), nn.MaxPool2d(2),
                          nn.Conv2d(8, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
                          nn.Flatten(), nn.Linear(16 * 6 * 6, 2))
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.004)
    output = Path("output")
    output.mkdir(exist_ok=True)
    with (output / "learning.csv").open("w", newline="") as file:
        rows = csv.writer(file)
        rows.writerow(["epoch", "train_loss", "validation_loss", "validation_accuracy"])
        for epoch in range(1, args.epochs + 1):
            model.train()
            training_loss = 0.0
            for images, labels in training:
                optimizer.zero_grad()
                loss = loss_fn(model(images), labels)
                loss.backward()
                optimizer.step()
                training_loss += loss.item() * len(labels)
            model.eval()
            validation_loss, correct = 0.0, 0
            with torch.inference_mode():
                for images, labels in validation:
                    logits = model(images)
                    validation_loss += loss_fn(logits, labels).item() * len(labels)
                    correct += int((logits.argmax(dim=1) == labels).sum())
            record = [epoch, training_loss / len(training.dataset),
                      validation_loss / len(validation.dataset), correct / len(validation.dataset)]
            rows.writerow(record)
            print(f"epoch={epoch} train={record[1]:.3f} val={record[2]:.3f} acc={record[3]:.3f}")
    torch.save(model.state_dict(), output / "line_cnn.pt")
    # SVG generated from the exact logged metrics; a browser is sufficient to view it.
    metrics = list(csv.DictReader((output / "learning.csv").open()))
    losses = [float(row[key]) for row in metrics for key in ("train_loss", "validation_loss")]
    peak = max(losses)
    traces = []
    for key, color in (("train_loss", "steelblue"), ("validation_loss", "darkorange")):
        points = " ".join(f"{48 + i * 340 / max(1, len(metrics) - 1):.1f},"
                          f"{174 - 140 * float(row[key]) / peak:.1f}"
                          for i, row in enumerate(metrics))
        traces.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="3"/>')
    (output / "learning.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="430" height="220">'
        '<rect width="100%" height="100%" fill="white"/>'
        '<path d="M48 24V174H390" stroke="black" fill="none"/>'
        '<text x="48" y="19" fill="steelblue">train loss</text>'
        '<text x="165" y="19" fill="darkorange">validation loss</text>'
        '<text x="175" y="204">epoch</text>' + "".join(traces) + '</svg>\n'
    )


if __name__ == "__main__":
    main()
