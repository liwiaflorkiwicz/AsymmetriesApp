import pandas as pd
import matplotlib.pyplot as plt
import glob
import os
import seaborn as sns
import matplotlib.colors as mcolors


def analyze_performance():
    # Look for performance CSV files in the current folder
    file_pattern = 'perf_stats_*.csv'
    files = glob.glob(file_pattern)

    if not files:
        print(f"No files found matching: {file_pattern}")
        return

    print(f"Found {len(files)} files. Loading data...")

    # Load and merge all CSVs into one list
    dataframes = []
    for filename in files:
        try:
            df = pd.read_csv(filename)
            df.columns = df.columns.str.strip()
            dataframes.append(df)
        except Exception as e:
            print(f"Error reading {filename}: {e}")

    if not dataframes:
        print("No valid data found.")
        return

    # Combine into a single table
    full_data = pd.concat(dataframes, ignore_index=True)

    # Helper to group variations of names (e.g. "MLKit v1", "ml_kit") together
    def standardize_name(name):
        clean_name = str(name).lower().replace(" ", "").replace("_", "").strip()
        if "mlkit" in clean_name:
            return "ML Kit"
        elif "mediapipe" in clean_name:
            return "MediaPipe"
        else:
            return name

    full_data['Model'] = full_data['Model'].apply(standardize_name)

    # Print average performance numbers
    means = full_data.groupby('Model')[['FPS', 'AvgLatency_ms']].mean()
    print("\nAVERAGE PERFORMANCE:")
    print(means.round(2))

    # Setup colors and style
    unique_models = full_data['Model'].unique()
    palette = list(mcolors.TABLEAU_COLORS.values())
    color_map = {model: palette[i % len(palette)] for i, model in enumerate(unique_models)}

    sns.set_theme(style="whitegrid", font_scale=1.1)

    # Create two side-by-side plots
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # 1. FPS Plot
    sns.boxplot(
        data=full_data, x='Model', y='FPS',
        palette=color_map, hue='Model', legend=False,
        ax=axes[0], boxprops=dict(alpha=0.6)
    )
    axes[0].set_title('a. FPS Distribution', fontsize=16, fontweight='bold')
    axes[0].set_ylabel('Frames Per Second')
    axes[0].set_xlabel('')

    # 2. Latency Plot
    sns.boxplot(
        data=full_data, x='Model', y='AvgLatency_ms',
        palette=color_map, hue='Model', legend=False,
        ax=axes[1], boxprops=dict(alpha=0.6)
    )
    axes[1].set_title('b. Latency Distribution', fontsize=16, fontweight='bold')
    axes[1].set_ylabel('Milliseconds (ms)')
    axes[1].set_xlabel('')

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    analyze_performance()