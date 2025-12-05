import pandas as pd
import glob
import os
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

def calculate_static_jitter(df):
    """Calculates how much keypoints shake when they should be still."""
    # Select only x and y coordinate columns
    keypoints = [c for c in df.columns if c.endswith("_x") or c.endswith("_y")]
    if not keypoints:
        return 0.0
    # Return average standard deviation (spread)
    return df[keypoints].std().mean()

def calculate_static_drift(df):
    """Calculates how far keypoints drift away from the starting position."""
    keypoints = [c for c in df.columns if c.endswith("_x") or c.endswith("_y")]
    if not keypoints:
        return 0.0
    # Compare against frame 20 to ignore initial setup movement
    first_frame = df[keypoints].iloc[20]
    return (df[keypoints] - first_frame).abs().mean().mean()

def calculate_dynamic_jitter_accel(df):
    """Calculates smoothness using acceleration (sudden speed changes)."""
    keypoints = [c for c in df.columns if c.endswith("_x") or c.endswith("_y")]
    if not keypoints:
        return 0.0
    # First diff is velocity, second diff is acceleration
    velocity = df[keypoints].diff()
    acceleration = velocity.diff()
    return acceleration.abs().mean().mean()

def analyze_exercises():
    # Find all CSV files in both folders
    file_pattern = 'keypoints_*.csv'
    files_mlkit = glob.glob(os.path.join('mlkit', 'all', '*.csv'))
    files_mp = glob.glob(os.path.join('mediapipe', 'all', '*.csv'))
    files = files_mlkit + files_mp

    if not files:
        print(f"No CSV files found matching: {file_pattern}")
        return

    # Define which exercises belong to which category
    STATIC_KEYWORDS = ['POSE', 'PLANK']
    DYNAMIC_KEYWORDS = ['HAND_RISE', 'SQUAT', 'SIDE_SQUAT']

    results = []

    print(f"Found {len(files)} files. Starting analysis...\n")

    for filename in files:
        try:
            df = pd.read_csv(filename)
            df.columns = df.columns.str.strip()

            base_name = os.path.basename(filename)
            exercise_type = ""
            is_static = False
            is_dynamic = False

            # Determine exercise type based on filename
            if any(kw in base_name for kw in STATIC_KEYWORDS):
                exercise_type = "STATIC"
                is_static = True
            elif any(kw in base_name for kw in DYNAMIC_KEYWORDS):
                exercise_type = "DYNAMIC"
                is_dynamic = True

            row = {
                'Filename': base_name,
                'Type': exercise_type,
                'Static_Jitter': None,
                'Drift': None,
                'Dynamic_Jitter (Accel)': None
            }

            # Calculate metrics based on type
            if is_static:
                row['Static_Jitter'] = calculate_static_jitter(df)
                row['Drift'] = calculate_static_drift(df)
            elif is_dynamic:
                row['Dynamic_Jitter (Accel)'] = calculate_dynamic_jitter_accel(df)

            results.append(row)

        except Exception as e:
            print(f"Error processing {filename}: {e}")

    if not results:
        print("No results to display.")
        return

    results_df = pd.DataFrame(results)

    # Helper to identify model name from filename
    def extract_model_name(filename):
        if 'MEDIAPIPE' in filename.upper():
            return 'MediaPipe'
        elif 'MLKIT' in filename.upper():
            return 'ML Kit'
        else:
            return 'Unknown'

    results_df['Model'] = results_df['Filename'].apply(extract_model_name)

    # Group by Type and Model to get averages
    summary_df = results_df.groupby(['Type', 'Model'])[
        ['Static_Jitter', 'Drift', 'Dynamic_Jitter (Accel)']].mean().reset_index()

    print("=" * 60)
    print("AVERAGE RESULTS BY MODEL")
    print("=" * 60)
    print(summary_df.sort_values(by=['Type', 'Model']).round(4).to_string(index=False))
    print("=" * 60)

    # Plotting setup
    sns.set_theme(style="whitegrid")
    static_data = results_df[results_df['Type'] == 'STATIC']
    dynamic_data = results_df[results_df['Type'] == 'DYNAMIC']

    # Create consistent colors for models
    unique_models = results_df['Model'].unique()
    palette_colors = list(mcolors.TABLEAU_COLORS.values())
    color_map = {model: palette_colors[i % len(palette_colors)] for i, model in enumerate(unique_models)}

    def plot_safe_box(data, x_col, y_col, ax, title, ylabel, log_scale=False):
        if data.empty:
            ax.text(0.5, 0.5, "NO DATA", ha='center', va='center', transform=ax.transAxes, color='red')
            ax.set_title(title)
            return

        # Draw boxplot
        sns.boxplot(data=data, x=x_col, y=y_col, hue=x_col, legend=False,
                    palette={k: color_map[k] for k in data[x_col].unique()},
                    width=0.5, linewidth=1.5, showfliers=True,
                    boxprops=dict(alpha=0.6), ax=ax)

        # Use log scale if data is large/varied
        if log_scale and data[y_col].max() > 0:
            ax.set_yscale('symlog', linthresh=0.1)
            ylabel += ' (Log)'

        ax.set_ylim(bottom=0)
        ax.set_title(title, fontsize=20, fontweight='bold')
        ax.set_ylabel(ylabel, fontsize=18)
        ax.set_xlabel('')
        ax.grid(True, axis='y', which='both', linestyle='--', alpha=0.3)

    # Create 3 subplots
    fig, axes = plt.subplots(1, 3, figsize=(18, 12))

    # 1. Static Jitter (Shaking)
    plot_safe_box(static_data, 'Model', 'Static_Jitter', axes[0],
                  'a. STATIC: Jitter', 'Deviation', log_scale=True)

    # 2. Static Drift (Sliding away)
    plot_safe_box(static_data, 'Model', 'Drift', axes[1],
                  'b. STATIC: Drift', 'Drift Error', log_scale=True)

    # 3. Dynamic Smoothness (Sudden bumps)
    plot_safe_box(dynamic_data, 'Model', 'Dynamic_Jitter (Accel)', axes[2],
                  'c. MOTION: Smoothness', 'Acceleration Error', log_scale=True)

    # Increase label size for readability
    for ax in axes:
        ax.tick_params(axis='x', labelsize=18)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    analyze_exercises()