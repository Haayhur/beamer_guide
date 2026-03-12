from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image


def ellipse_points(a, b, phase, num_points=400):
    theta = np.linspace(0.0, 2.0 * np.pi, num_points)
    x = a * np.cos(theta + phase)
    y = b * np.sin(theta + phase)
    return x, y


def orbital_position(a, b, omega, phase, t):
    return np.array([a * np.cos(omega * t + phase), b * np.sin(omega * t + phase)])


def render_frame(frame_index, total_frames, planets, stars, out_path):
    t = 2.0 * np.pi * frame_index / total_frames

    fig = plt.figure(figsize=(6.4, 3.6), dpi=120)
    ax = fig.add_subplot(111)

    bg = "#091523"
    panel = "#0D1B2A"
    orbit_color = "#5B718A"
    text_color = "#E2ECF5"

    fig.patch.set_facecolor(bg)
    ax.set_facecolor(panel)

    # Static star field in the background.
    ax.scatter(
        stars[:, 0],
        stars[:, 1],
        s=stars[:, 2],
        color="#C8DBF0",
        alpha=0.45,
        linewidths=0.0,
        zorder=1,
    )

    # Central star glow.
    for glow_size, alpha in [(1700, 0.10), (850, 0.20), (260, 0.92)]:
        ax.scatter(
            [0.0],
            [0.0],
            s=glow_size,
            color="#FFD166",
            alpha=alpha,
            linewidths=0.0,
            zorder=4,
        )

    for planet in planets:
        orbit_x, orbit_y = ellipse_points(planet["a"], planet["b"], planet["orbit_phase"])
        ax.plot(orbit_x, orbit_y, color=orbit_color, linewidth=0.9, alpha=0.40, zorder=2)

        trail_steps = np.linspace(0.0, 1.7, 28)
        trail = np.array(
            [
                orbital_position(
                    planet["a"],
                    planet["b"],
                    planet["omega"],
                    planet["phase"],
                    t - dt,
                )
                for dt in trail_steps[::-1]
            ]
        )
        trail_alpha = np.linspace(0.06, 0.45, trail.shape[0] - 1)
        for idx in range(trail.shape[0] - 1):
            seg = trail[idx : idx + 2]
            ax.plot(
                seg[:, 0],
                seg[:, 1],
                color=planet["color"],
                linewidth=2.0,
                alpha=trail_alpha[idx],
                zorder=5,
            )

        pos = orbital_position(
            planet["a"],
            planet["b"],
            planet["omega"],
            planet["phase"],
            t,
        )
        ax.scatter(
            [pos[0]],
            [pos[1]],
            s=planet["size"] * 2.6,
            color=planet["glow"],
            alpha=0.22,
            linewidths=0.0,
            zorder=6,
        )
        ax.scatter(
            [pos[0]],
            [pos[1]],
            s=planet["size"],
            color=planet["color"],
            edgecolor="#F4F7FB",
            linewidth=0.5,
            zorder=7,
        )

    # A comet-like accent for motion.
    comet_x = -3.2 + 6.4 * ((frame_index % total_frames) / (total_frames - 1))
    comet_y = 1.1 * np.sin(2.4 * t + 0.4)
    tail = np.array([[comet_x - 0.9, comet_y - 0.18], [comet_x, comet_y]])
    ax.plot(tail[:, 0], tail[:, 1], color="#A9E5FF", linewidth=2.2, alpha=0.65, zorder=6)
    ax.scatter([comet_x], [comet_y], s=42, color="#F6FAFF", zorder=8)

    ax.set_xlim(-3.35, 3.35)
    ax.set_ylim(-1.95, 1.95)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title("Orbital Dance Demo", color=text_color, fontsize=12, pad=8)
    ax.text(-3.14, -1.78, f"Frame {frame_index + 1:03d}/{total_frames}", color="#B9CADE", fontsize=8)
    ax.text(1.82, -1.78, "synthetic sample for Beamer", color="#B9CADE", fontsize=8)

    for spine in ax.spines.values():
        spine.set_edgecolor("#35506A")
        spine.set_linewidth(1.0)

    fig.tight_layout(pad=0.5)
    fig.savefig(out_path)
    plt.close(fig)


def main():
    rng = np.random.default_rng(12)

    frames_dir = Path("frames")
    frames_dir.mkdir(exist_ok=True)

    for path in frames_dir.glob("orbital_dance_*.png"):
        path.unlink()

    num_frames = 96
    stars = np.column_stack(
        [
            rng.uniform(-3.25, 3.25, size=90),
            rng.uniform(-1.85, 1.85, size=90),
            rng.uniform(3.0, 14.0, size=90),
        ]
    )

    planets = [
        {
            "a": 0.95,
            "b": 0.58,
            "omega": 1.65,
            "phase": 0.3,
            "orbit_phase": 0.08,
            "size": 34,
            "color": "#7BDFF2",
            "glow": "#B7F0FF",
        },
        {
            "a": 1.55,
            "b": 0.92,
            "omega": 1.05,
            "phase": 2.1,
            "orbit_phase": 0.30,
            "size": 44,
            "color": "#F7A072",
            "glow": "#FFD7C2",
        },
        {
            "a": 2.18,
            "b": 1.23,
            "omega": 0.74,
            "phase": 4.0,
            "orbit_phase": -0.16,
            "size": 56,
            "color": "#CDB4DB",
            "glow": "#E6D4EE",
        },
        {
            "a": 2.82,
            "b": 1.60,
            "omega": 0.42,
            "phase": 1.0,
            "orbit_phase": 0.12,
            "size": 70,
            "color": "#90BE6D",
            "glow": "#CDE7BF",
        },
    ]

    written_paths = []
    for frame_index in range(num_frames):
        out_path = frames_dir / f"orbital_dance_{frame_index + 1:04d}.png"
        render_frame(frame_index, num_frames, planets, stars, out_path)
        written_paths.append(out_path)

    images = [Image.open(path).convert("P", palette=Image.ADAPTIVE) for path in written_paths]
    images[0].save(
        "orbital_dance.gif",
        save_all=True,
        append_images=images[1:],
        duration=82,
        loop=0,
    )

    print(f"Generated {num_frames} frames in {frames_dir}/")
    print("Generated orbital_dance.gif")


if __name__ == "__main__":
    main()
