"""
RTT vs. Speed-of-Light
Networks Assignment - Measurement & Geography

Run with: py rtt_speedoflight.py
Requires: pip install requests matplotlib numpy
"""

import math
import os
import time
import urllib.request

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import requests
from matplotlib.lines import Line2D


TARGETS = {
    "Sendai": {
        "url": "http://www.tohoku.ac.jp",
        "coords": (38.2682, 140.8694),
        "continent": "Asia",
    },
    "Seoul": {
        "url": "http://www.snu.ac.kr",
        "coords": (37.5665, 126.9780),
        "continent": "Asia",
    },
    "New Delhi": {
        "url": "http://www.iitd.ac.in",
        "coords": (28.6139, 77.2090),
        "continent": "Asia",
    },
    "Santiago": {
        "url": "http://www.uchile.cl",
        "coords": (-33.4489, -70.6693),
        "continent": "S. America",
    },
    "Johannesburg": {
        "url": "http://www.wits.ac.za",
        "coords": (-26.2041, 28.0473),
        "continent": "Africa",
    },
    "Berlin": {
        "url": "http://www.fu-berlin.de",
        "coords": (52.5200, 13.4050),
        "continent": "Europe",
    },
    "London": {
        "url": "http://www.imperial.ac.uk",
        "coords": (51.5074, -0.1278),
        "continent": "Europe",
    },
    "Canberra": {
        "url": "http://www.anu.edu.au",
        "coords": (-35.2809, 149.1300),
        "continent": "Oceania",
    },
}

PROBES = 15
FIBER_SPEED_KM_S = 200_000
FIGURES_DIR = "figures"

CONTINENT_COLORS = {
    "Asia": "#e63946",
    "S. America": "#2a9d8f",
    "Africa": "#e9c46a",
    "Europe": "#457b9d",
    "Oceania": "#a8dadc",
}


def measure_rtt(url: str, probes: int = PROBES) -> dict:
    """Measure RTT to a URL using repeated HTTP requests."""
    samples = []
    lost = 0

    for _ in range(probes):
        try:
            start = time.perf_counter()
            with urllib.request.urlopen(url, timeout=3) as response:
                response.read(1)
            elapsed_ms = (time.perf_counter() - start) * 1000
            samples.append(elapsed_ms)
        except Exception:
            lost += 1
        time.sleep(0.2)

    if not samples:
        return {
            "min_ms": None,
            "mean_ms": None,
            "median_ms": None,
            "loss_pct": 100.0,
            "samples": [],
        }

    return {
        "min_ms": float(np.min(samples)),
        "mean_ms": float(np.mean(samples)),
        "median_ms": float(np.median(samples)),
        "loss_pct": (lost / probes) * 100,
        "samples": samples,
    }


def great_circle_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance in km using the Haversine formula."""
    earth_radius_km = 6371

    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)

    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return earth_radius_km * c


def get_my_location() -> tuple[float, float, str]:
    """Return (lat, lon, city) for this machine's public IP."""
    try:
        response = requests.get("https://ipinfo.io/json", timeout=5)
        response.raise_for_status()
        payload = response.json()
        lat, lon = map(float, payload["loc"].split(","))
        return lat, lon, payload.get("city", "Your Location")
    except Exception:
        print("Could not auto-detect location. Defaulting to Boston.")
        return 42.3601, -71.0589, "Boston"


def compute_inefficiency(results: dict, src_lat: float, src_lon: float) -> dict:
    """Annotate each result with distance, theoretical minimum RTT, and ratio."""
    for city, data in results.items():
        dst_lat, dst_lon = data["coords"]
        distance_km = great_circle_km(src_lat, src_lon, dst_lat, dst_lon)
        theoretical_min_ms = 2 * (distance_km / FIBER_SPEED_KM_S) * 1000
        median_ms = data.get("median_ms")
        ratio = median_ms / theoretical_min_ms if median_ms is not None else None

        data["distance_km"] = distance_km
        data["theoretical_min_ms"] = theoretical_min_ms
        data["inefficiency_ratio"] = ratio
        data["high_inefficiency"] = ratio is not None and ratio > 3.0

    return results


def make_plots(results: dict):
    """Produce the required figures and save them to FIGURES_DIR."""
    os.makedirs(FIGURES_DIR, exist_ok=True)
    valid = {city: data for city, data in results.items() if data.get("median_ms") is not None}
    cities = sorted(valid, key=lambda city: valid[city]["distance_km"])

    x = np.arange(len(cities))
    medians = [valid[city]["median_ms"] for city in cities]
    theoretical = [valid[city]["theoretical_min_ms"] for city in cities]
    width = 0.38

    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(x - width / 2, medians, width=width, color="#457b9d", label="Measured median RTT")
    ax.bar(
        x + width / 2,
        theoretical,
        width=width,
        color="#e9c46a",
        label="Theoretical minimum RTT",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(cities, rotation=30, ha="right")
    ax.set_xlabel("City")
    ax.set_ylabel("RTT (ms)")
    ax.set_title("Measured RTT vs. Theoretical Fiber Minimum")
    ax.legend()
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/fig1_rtt_comparison.png", dpi=150, bbox_inches="tight")
    plt.close()

    fig, ax = plt.subplots(figsize=(10, 7))
    for city in cities:
        data = valid[city]
        color = CONTINENT_COLORS.get(data["continent"], "#333333")
        ax.scatter(data["distance_km"], data["median_ms"], color=color, s=80)
        ax.annotate(
            city,
            (data["distance_km"], data["median_ms"]),
            textcoords="offset points",
            xytext=(6, 6),
            fontsize=9,
        )

    sorted_pairs = sorted(
        (valid[city]["distance_km"], valid[city]["theoretical_min_ms"]) for city in cities
    )
    ax.plot(
        [distance for distance, _ in sorted_pairs],
        [theor_ms for _, theor_ms in sorted_pairs],
        linestyle="--",
        color="black",
        linewidth=1.5,
        label="Theoretical minimum",
    )

    legend_handles = [
        mpatches.Patch(color=color, label=continent)
        for continent, color in CONTINENT_COLORS.items()
        if any(valid[city]["continent"] == continent for city in cities)
    ]
    legend_handles.append(
        Line2D([0], [0], color="black", linestyle="--", label="Theoretical minimum")
    )
    ax.legend(handles=legend_handles)
    ax.set_xlabel("Great-circle distance (km)")
    ax.set_ylabel("Measured median RTT (ms)")
    ax.set_title("Distance vs. RTT")
    ax.grid(True, linestyle="--", alpha=0.35)
    plt.tight_layout()
    plt.savefig(f"{FIGURES_DIR}/fig2_distance_scatter.png", dpi=150, bbox_inches="tight")
    plt.close()

    print(f"Figures saved to {FIGURES_DIR}/")


def main():
    src_lat, src_lon, src_city = get_my_location()
    print(f"Your location: {src_city} ({src_lat:.4f}, {src_lon:.4f})\n")

    results = {}
    for city, info in TARGETS.items():
        print(f"Probing {city} ({info['url']}) ...", end=" ", flush=True)
        stats = measure_rtt(info["url"])
        results[city] = {**stats, "coords": info["coords"], "continent": info["continent"]}
        median_ms = stats.get("median_ms")
        if median_ms is None:
            print("unreachable")
        else:
            print(f"median={median_ms:.1f} ms  loss={stats['loss_pct']:.0f}%")

    results = compute_inefficiency(results, src_lat, src_lon)

    print(f"\n{'City':<14} {'Dist km':>8} {'Median ms':>10} {'Theor. ms':>10} {'Ratio':>7}")
    print("-" * 55)
    for city, data in sorted(results.items(), key=lambda item: item[1].get("distance_km", 0)):
        dist = data.get("distance_km", 0)
        median_ms = data.get("median_ms")
        theor = data.get("theoretical_min_ms")
        ratio = data.get("inefficiency_ratio")
        flag = " !" if data.get("high_inefficiency") else ""
        print(
            f"{city:<14} {dist:>8.0f} "
            f"{(f'{median_ms:.1f}' if median_ms is not None else 'N/A'):>10} "
            f"{(f'{theor:.1f}' if theor is not None else 'N/A'):>10} "
            f"{(f'{ratio:.2f}' if ratio is not None else 'N/A'):>7}{flag}"
        )

    make_plots(results)


if __name__ == "__main__":
    main()
