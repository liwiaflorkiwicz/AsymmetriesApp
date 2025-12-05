import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import glob
import os
import math

# Define paths for data folders
BASE_DIR = "."
MP_DIR = os.path.join(BASE_DIR, "mediapipe/all")
ML_DIR = os.path.join(BASE_DIR, "mlkit/all")

# Exercises to analyze
ALLOWED = ["PLANK", "SIDE_SQUAT"]


def compute_angle(Ax, Ay, Bx, By, Cx, Cy):
    """Calculates the angle (in degrees) formed by the three points A, B, and C, with B as the vertex."""
    AB = np.array([Ax - Bx, Ay - By])
    CB = np.array([Cx - Bx, Cy - By])

    magAB = np.linalg.norm(AB)
    magCB = np.linalg.norm(CB)

    if magAB == 0 or magCB == 0:
        return np.nan

    # Use dot product formula
    cos_val = np.dot(AB, CB) / (magAB * magCB)
    cos_val = np.clip(cos_val, -1.0, 1.0)
    return np.degrees(np.arccos(cos_val))


# Map required keypoint columns for Left, Right, and App reference angle
ANGLE_MAP = {
    # PLANK hip angle: Angle formed by Shoulder-Hip-Knee
    "Hip": (
        # LEFT coords (A, B, C)
        "left_shoulder_x", "left_shoulder_y", "left_hip_x", "left_hip_y", "left_knee_x", "left_knee_y",
        # RIGHT coords (A, B, C)
        "right_shoulder_x", "right_shoulder_y", "right_hip_x", "right_hip_y", "right_knee_x", "right_knee_y",
        # App column name
        "plank_angle"
    ),

    # SIDE SQUAT knee angle: Angle formed by Ankle-Knee-Hip
    "Knee": (
        # LEFT coords (A, B, C)
        "left_ankle_x", "left_ankle_y", "left_hip_x", "left_hip_y", "left_knee_x", "left_knee_y",
        # RIGHT coords (A, B, C)
        "right_ankle_x", "right_ankle_y", "right_hip_x", "right_hip_y", "right_knee_x", "right_knee_y",
        # App column name
        "squat_angle"
    )
}


def pick_side(row, coords):
    """Detects and returns the coordinates for the side (L or R) that is currently visible (non-NaN)."""
    AxL, AyL, BxL, ByL, CxL, CyL, AxR, AyR, BxR, ByR, CxR, CyR = coords

    # Check if all LEFT coordinates are valid
    left_valid = not any(np.isnan(row[c]) for c in [AxL, AyL, BxL, ByL, CxL, CyL])

    # Check if all RIGHT coordinates are valid
    right_valid = not any(np.isnan(row[c]) for c in [AxR, AyR, BxR, ByR, CxR, CyR])

    if left_valid:
        return ("L", AxL, AyL, BxL, ByL, CxL, CyL)
    elif right_valid:
        return ("R", AxR, AyR, BxR, ByR, CxR, CyR)
    return ("NONE", None, None, None, None, None, None)


def process_folder(folder, model_name):
    """Processes all CSV files in a folder to calculate angular error."""
    rows = []

    # Iterate through all CSV files in the folder
    for file in glob.glob(os.path.join(folder, "*.csv")):
        fname = os.path.basename(file)
        exercise = None

        # Check if the file matches an allowed exercise
        for ex in ALLOWED:
            if ex in fname.upper():
                exercise = ex
                break

        if exercise is None:
            continue

        try:
            df = pd.read_csv(file)
        except Exception:
            continue

        # Process each defined angle for the current file
        for bp, cols in ANGLE_MAP.items():

            (
                AxL, AyL, BxL, ByL, CxL, CyL,
                AxR, AyR, BxR, ByR, CxR, CyR,
                app_col
            ) = cols

            # Ensure all necessary columns exist in the DataFrame
            needed = [AxL, AyL, BxL, ByL, CxL, CyL, AxR, AyR, BxR, ByR, CxR, CyR, app_col]
            if any(col not in df.columns for col in needed):
                continue

            for _, row in df.iterrows():
                # Determine which side (L/R) is visible for calculation
                side, Ax, Ay, Bx, By, Cx, Cy = pick_side(row, cols[:12])

                if side == "NONE":
                    continue

                # Calculate the angle from the raw keypoints
                angle_raw = compute_angle(row[Ax], row[Ay],
                                          row[Bx], row[By],
                                          row[Cx], row[Cy])
                angle_app = row[app_col]

                # Skip if raw angle calculation failed (NaN)
                if np.isnan(angle_raw):
                    continue

                rows.append({
                    "model": model_name,
                    "exercise": exercise,
                    "body_part": bp,
                    "visible_side": side,
                    "angle_raw": angle_raw,
                    "angle_app": angle_app,
                    # Metric: Absolute Error
                    "error": abs(angle_app - angle_raw)
                })

    return pd.DataFrame(rows)


# Run processing for both models
df_mp = process_folder(MP_DIR, "MediaPipe")
df_ml = process_folder(ML_DIR, "ML Kit")
full = pd.concat([df_mp, df_ml], ignore_index=True)

print(full.head())
print("Total angle samples:", len(full))

if full.empty:
    print("No data found!")
    exit()

# Plotting Setup
sns.set_theme(style="whitegrid")
sns.set_context("poster", font_scale=1.0)

# Define palette for models
palette = list(mcolors.TABLEAU_COLORS.values())
models = full["model"].unique()
model_palette = {m: palette[i % len(palette)] for i, m in enumerate(models)}

# Create two subplots (one for each exercise)
fig, axes = plt.subplots(1, 2, figsize=(25, 12))

TITLE_SIZE = 26
LABEL_SIZE = 22
TICK_SIZE = 20
prefixes = ["a", "b"]

for i, ex in enumerate(ALLOWED):
    ax = axes[i]
    subset = full[full["exercise"] == ex]

    if subset.empty:
        ax.text(0.5, 0.5, f"No data for {ex}", ha="center", fontsize=LABEL_SIZE)
        ax.set_axis_off()
        continue

    # Create box plot comparing models based on error
    sns.boxplot(
        data=subset,
        x="model",
        y="error",
        palette=model_palette,
        ax=ax,
        boxprops=dict(alpha=0.65)
    )

    prefix = prefixes[i] if i < len(prefixes) else ""
    ax.set_title(f"{prefix}. Angle Calculation Error – {ex}", fontsize=TITLE_SIZE, fontweight="bold")

    ax.set_ylabel("Error (degrees)", fontsize=LABEL_SIZE)
    ax.set_xlabel("")
    ax.tick_params(axis="both", labelsize=TICK_SIZE)
    # Use log scale to better display distribution of small errors
    ax.set_yscale("log")

plt.tight_layout()
plt.show()