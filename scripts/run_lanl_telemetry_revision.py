"""Evaluate host-window anomaly detection on chronological LANL authentication logs."""

import argparse
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as arrow_csv
from sklearn.metrics import average_precision_score
import torch
from torch import nn

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from cyber_jepa.models.jepa import CyberJEPA
from cyber_jepa.representations.flat import FlatVectorRepresentation

HISTORY = 4
HOURS = 24
WINDOW_SECONDS = 3600
HOST_SLOTS = 32768
FEATURES = 6


def aggregate(path, days):
    counts = np.zeros((days * HOURS, HOST_SLOTS, FEATURES), dtype=np.int32)
    last_time, events = -1, 0
    columns = ["time", "user", "destination_user", "source", "destination",
               "auth_type", "logon", "orientation", "result"]
    read = arrow_csv.ReadOptions(column_names=columns, block_size=32 * 1024 * 1024)
    convert = arrow_csv.ConvertOptions(
        include_columns=["time", "source", "destination", "result"],
        column_types={"time": pa.int64(), "source": pa.string(),
                      "destination": pa.string(), "result": pa.string()},
    )
    try:
        with gzip.open(path, "rb") as stream:
            for batch in arrow_csv.open_csv(stream, read_options=read, convert_options=convert):
                times = batch.column("time").to_numpy()
                if times[0] < last_time or np.any(times[1:] < times[:-1]):
                    raise ValueError("Authentication records must be in time order.")
                last_time = int(times[-1])
                stop = int(np.searchsorted(times, len(counts) * WINDOW_SECONDS))
                hour = times[:stop] // WINDOW_SECONDS
                failure = pc.equal(batch.column("result").slice(0, stop), "Fail").to_numpy(
                    zero_copy_only=False)
                endpoints = []
                for column in ("source", "destination"):
                    names = batch.column(column).slice(0, stop)
                    digits = pc.if_else(pc.match_substring_regex(names, r"^C[0-9]+$"),
                                        pc.utf8_slice_codeunits(names, 1), "-1")
                    endpoints.append(pc.cast(digits, pa.int32()).to_numpy())
                source, destination = endpoints
                if len(hour) and max(source.max(), destination.max()) >= HOST_SLOTS:
                    raise ValueError("An authentication host ID exceeds the configured schema.")
                remote = (source != destination) & (source >= 0) & (destination >= 0)
                for host_ids, offset in ((destination, 0), (source, 3)):
                    valid = host_ids >= 0
                    for feature, mask in enumerate((valid, valid & remote, valid & failure)):
                        np.add.at(counts[:, :, offset + feature], (hour[mask], host_ids[mask]), 1)
                previous_events, events = events, events + stop
                if events // 15_000_000 > previous_events // 15_000_000:
                    print(f"Processed {events:,} authentication events through second {last_time}.",
                          flush=True)
                if last_time >= len(counts) * WINDOW_SECONDS:
                    break
    except EOFError:
        # A ranged download ends inside the gzip stream. Only complete 24-hour intervals enter.
        pass
    complete_days = min(days, last_time // (HOURS * WINDOW_SECONDS))
    if complete_days < 3:
        raise ValueError(f"Need three complete days. Found {complete_days}.")
    return counts[:complete_days * HOURS], int(complete_days), events, last_time


def positions(counts, begin, end):
    hour, hosts = np.nonzero(counts[begin:end, :, 0] + counts[begin:end, :, 3])
    return hour + begin, hosts


def features(counts, hours, hosts, mean, scale):
    windows = counts[hours[:, None] - np.arange(HISTORY, -1, -1), hosts[:, None]]
    log = np.log1p(windows.astype(np.float32))
    return torch.from_numpy(np.clip((log - mean) / scale, -12, 12))


def fit(counts, limit, epochs):
    hour, host = positions(counts, HISTORY, HOURS)
    rng = np.random.default_rng(42)
    if len(hour) > limit:
        selection = rng.choice(len(hour), limit, replace=False)
        hour, host = hour[selection], host[selection]
    active = np.log1p(counts[hour, host].astype(np.float32))
    mean = active.mean(axis=0)
    scale = np.maximum(0.25, active.std(axis=0))
    windows = features(counts, hour, host, mean, scale)
    enc = FlatVectorRepresentation(obs_dim=FEATURES, hidden_dim=16, num_layers=1,
                                   ffn_dim=32, history_len=HISTORY)
    model = CyberJEPA(enc, hidden_dim=16, max_horizon=1, loss_norm_mode="batch_center",
                     vicreg_var_weight=1.0, vicreg_cov_weight=0.04)
    autoencoder = nn.Sequential(nn.Flatten(), nn.Linear((HISTORY + 1) * FEATURES, 16),
                               nn.Tanh(), nn.Linear(16, (HISTORY + 1) * FEATURES))
    opt_jepa = torch.optim.AdamW(model.parameters(), lr=0.001)
    opt_auto = torch.optim.AdamW(autoencoder.parameters(), lr=0.001)
    batch_size = 512
    iterations = epochs * int(np.ceil(len(windows) / batch_size))
    iteration = 0
    for epoch in range(epochs):
        for batch in torch.randperm(len(windows)).split(batch_size):
            if len(batch) < 2:
                continue
            x = windows[batch]
            opt_jepa.zero_grad()
            loss, _, _ = model(x[:, :-1], torch.zeros((len(x), 1), dtype=torch.long), x[:, -1])
            loss.backward()
            opt_jepa.step()
            model.update_target_encoder(iteration, iterations)
            iteration += 1
            opt_auto.zero_grad()
            rec = autoencoder(x)
            nn.functional.mse_loss(rec, x.flatten(1)).backward()
            opt_auto.step()
        print(f"Epoch {epoch + 1}/{epochs} complete", flush=True)
    return model.eval(), autoencoder.eval(), mean, scale, len(windows)


@torch.inference_mode()
def score(counts, hour, host, model, autoencoder, mean, scale):
    scores = []
    for start in range(0, len(hour), 2048):
        sl = slice(start, start + 2048)
        x = features(counts, hour[sl], host[sl], mean, scale)
        actual = x[:, -1]
        raw = (actual - x[:, :-1].mean(dim=1)).square().mean(dim=1)
        reconstruct = (actual - autoencoder(x)[:, -FEATURES:]).square().mean(dim=1)
        _, context = model.encode_context(x[:, :-1])
        predicted = model.predictor(context, torch.zeros((len(x), 1), dtype=torch.long))
        target = model.encode_target_frame(actual)
        residual = (predicted[:, -1] - target).square().mean(dim=1) if predicted.ndim == 3 else (
            predicted - target).square().mean(dim=1)
        scores.append(torch.stack((raw, reconstruct, residual), dim=1).numpy())
    return np.concatenate(scores)


def labels(path, days):
    result = set()
    with path.open(newline="", encoding="utf-8") as file:
        for time, _, _, destination in csv.reader(file):
            hour = int(time) // WINDOW_SECONDS
            if 2 * HOURS <= hour < days * HOURS and destination.startswith("C"):
                result.add((hour, int(destination[1:])))
    return result


def evaluate(args):
    torch.set_num_threads(2)
    torch.manual_seed(42)
    counts, days, events, last_time = aggregate(args.auth, args.days)
    model, autoencoder, mean, scale, n_train = fit(counts, args.train_windows, args.epochs)
    hour, host = positions(counts, 2 * HOURS, len(counts))
    red = labels(args.red, days)
    if not red:
        raise ValueError("The completed test days contain no known red-team destination windows.")
    y = np.array([(t, h) in red for t, h in zip(hour, host)])
    predictions = score(counts, hour, host, model, autoencoder, mean, scale)
    metrics = {}
    for i, name in enumerate(("raw", "autoencoder", "jepa")):
        metrics[name] = {"average_precision_among_active_windows": float(
            average_precision_score(y, predictions[:, i])), "alert_budgets": {}}
        for budget in (1, 5):
            picks = []
            daily = {}
            for t in np.unique(hour):
                candidates = np.flatnonzero(hour == t)
                order = np.argsort(-predictions[candidates, i], kind="stable")[:budget]
                selected = candidates[order]
                picks.extend(selected)
                day = str(t // HOURS)
                days_hits = daily.setdefault(day, {"alerts": 0, "hits": 0})
                days_hits["alerts"] += len(selected)
                days_hits["hits"] += int(y[selected].sum())
            metrics[name]["alert_budgets"][budget] = {
                "alerts": len(picks), "known_label_hits": int(y[picks].sum()),
                "recall_all_known_labels": float(y[picks].sum() / len(red)), "by_day": daily}
    with args.auth.open("rb") as file:
        auth_hash = hashlib.file_digest(file, "sha256").hexdigest()
    with args.red.open("rb") as file:
        red_hash = hashlib.file_digest(file, "sha256").hexdigest()
    summary = {"complete_days": days, "train_days_zero_indexed": [0],
               "test_days_zero_indexed": list(range(2, days)), "candidate_test_windows": len(hour),
               "known_red_destination_windows": len(red), "known_labels_in_candidates": int(y.sum()),
               "events_parsed": events, "last_timestamp_seen": last_time,
               "training_windows": n_train, "epochs": args.epochs,
               "auth_prefix_sha256": auth_hash, "redteam_sha256": red_hash, "metrics": metrics}
    report = json.dumps(summary, indent=2)
    args.output.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--auth", type=Path, required=True)
    cli.add_argument("--red", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--days", type=int, default=7)
    cli.add_argument("--train-windows", type=int, default=60000)
    cli.add_argument("--epochs", type=int, default=5)
    evaluate(cli.parse_args())
