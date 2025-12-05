import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import glob
import os

# Configuration
BASE_DIR = "."
MP_DIR = os.path.join(BASE_DIR, "mediapipe/all")
ML_DIR = os.path.join(BASE_DIR, "mlkit/all")

ALLOWED_EXERCISES = ["POSE", "SQUAT", "HAND_RISE"]

# Map body parts to their specific coordinate columns
BODY_MAP = {
    'Shoulder': ('left_shoulder_y', 'right_shoulder_y', 'shoulder_height_diff'),
    'Hip': ('left_hip_y', 'right_hip_y', 'hip_height_diff'),
    'Knee': ('left_knee_y', 'right_knee_y', 'knee_height_diff'),
    'Ankle': ('left_ankle_y', 'right_ankle_y', 'ankle_height_diff'),
    'Elbow': ('left_elbow_y', 'right_elbow_y', 'elbow_height_diff'),
    'Wrist': ('left_wrist_y', 'right_wrist_y', 'wrist_height_diff'),
    'Ear': ('left_ear_y', 'right_ear_y', 'ear_height_diff')
}


def extract_exercise_name(filename):
    """Finds if the file belongs to the allowed exercise list."""
    upper = filename.upper()
    for ex in ALLOWED_EXERCISES:
        if ex in upper:
            return ex
    return None


def process_folder(folder, model_name):
    """Reads all CSVs in a folder and calculates asymmetry error."""
    rows = []
    files = glob.glob(os.path.join(folder, "*.csv"))

    for file in files:
        exercise = extract_exercise_name(os.path.basename(file))
        if exercise is None:
            continue

        try:
            df = pd.read_csv(file)
        except Exception:
            continue

        for bp, (l_col, r_col, app_col) in BODY_MAP.items():
            if l_col not in df or r_col not in df or app_col not in df:
                continue

            # Calculate absolute difference between left and right Y coordinates
            df['raw_diff'] = (df[l_col] - df[r_col]).abs()

            # Normalize MediaPipe data (percent to 0-1)
            if model_name == "MediaPipe":
                df[app_col] = df[app_col] * 0.01

            df['error'] = (df[app_col] - df['raw_diff']).abs()

            for _, row in df.iterrows():

                rows.append({
                    'model': model_name,
                    'exercise': exercise,
                    'body_part': bp,
                    'error': row['error']
                })

    return pd.DataFrame(rows)


# 1. Process Data
df_mp = process_folder(MP_DIR, "MediaPipe")
df_ml = process_folder(ML_DIR, "ML Kit")
full = pd.concat([df_ml, df_mp], ignore_index=True)

if full.empty:
    print("No data found. Please check your folder paths.")
else:
    print(f"Total data points collected: {len(full)}")

    # 2. Setup Visualization
    sns.set_theme(style="whitegrid")
    sns.set_context("poster", font_scale=1.0)  # Scales everything up

    body_parts = list(BODY_MAP.keys())
    unique_models = full['model'].unique()

    # Consistent colors
    palette = list(mcolors.TABLEAU_COLORS.values())
    model_palette = {m: palette[i % len(palette)] for i, m in enumerate(unique_models)}

    # Create grid: 4 rows, 2 columns
    fig, axes = plt.subplots(nrows=4, ncols=2, figsize=(20, 30))
    axes = axes.flatten()

    # Font sizes
    TITLE_SIZE = 24
    LABEL_SIZE = 20
    TICK_SIZE = 20

    # 3. Plot Individual Body Parts
    for i, bp in enumerate(body_parts):
        ax = axes[i]
        subset = full[full['body_part'] == bp]

        if not subset.empty:
            sns.boxplot(data=subset, x='model', y='error', ax=ax,
                        palette=model_palette, boxprops=dict(alpha=0.6))

            ax.set_title(f"Asymmetry Error – {bp}", fontsize=TITLE_SIZE, fontweight='bold')
            ax.set_yscale('log')  # Log scale for better visibility of small errors
        else:
            ax.text(0.5, 0.5, "No Data", ha='center', fontsize=LABEL_SIZE)

        ax.set_xlabel("")
        ax.set_ylabel("Error", fontsize=LABEL_SIZE)
        ax.tick_params(labelsize=TICK_SIZE)

    # 4. Plot Aggregate (All Body Parts)
    ax_all = axes[len(body_parts)]
    sns.boxplot(data=full, x='model', y='error', ax=ax_all,
                palette=model_palette, boxprops=dict(alpha=0.6))

    ax_all.set_title("Asymmetry Error – ALL BODY PARTS", fontsize=TITLE_SIZE, fontweight='bold')
    ax_all.set_yscale('log')
    ax_all.set_xlabel("")
    ax_all.set_ylabel("Error", fontsize=LABEL_SIZE)
    ax_all.tick_params(labelsize=TICK_SIZE)

    # Hide unused subplots
    for j in range(len(body_parts) + 1, len(axes)):
        axes[j].axis('off')

    plt.tight_layout()
    plt.show()