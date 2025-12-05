import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


def parse_sus_csv(filepath):
    """Reads a custom CSV format where scores are marked with an 'x'."""
    data = []
    current_participant = None
    current_scores = {}

    if not os.path.exists(filepath):
        return pd.DataFrame()

    with open(filepath, 'r') as f:
        lines = f.readlines()

    for line in lines:
        parts = line.strip().split(',')
        if not parts:
            continue

        # Identify Participant ID (first column is a number)
        if parts[0].isdigit():
            # Save the previous participant before starting a new one
            if current_participant is not None and current_scores:
                current_scores['Participant'] = current_participant
                data.append(current_scores)

            current_participant = int(parts[0])
            current_scores = {}

        # Identify Question rows (starts with Q)
        elif len(parts) > 1 and parts[0].startswith('Q'):
            # Look for 'x' in columns to determine score (header offset is 2)
            for i in range(2, len(parts)):
                if parts[i].strip().lower() == 'x':
                    current_scores[parts[0]] = i - 1
                    break

    # Add the final participant
    if current_participant is not None and current_scores:
        current_scores['Participant'] = current_participant
        data.append(current_scores)

    return pd.DataFrame(data)


# 1. Load and Parse Data
csv_file = 'app_sus.csv'
df = parse_sus_csv(csv_file)

if df.empty:
    print("No data found or file could not be parsed.")
else:
    print("Data loaded successfully.")
    print(df.head())

    # 2. Plot Histograms
    plt.figure(figsize=(15, 6))
    sns.set_style("whitegrid")

    questions = [
        ('Q1', 'Q1: Unnecessarily Complex', '#83a7bf'),
        ('Q2', 'Q2: Easy to Use', '#ebb27f'),
        ('Q3', 'Q3: Confident Navigating', '#d5d5d5')
    ]

    for i, (col_name, title, color) in enumerate(questions):
        plt.subplot(1, 3, i + 1)

        # Count frequencies of each score (ensuring 1-10 range exists)
        counts = df[col_name].value_counts().reindex(range(1, 11), fill_value=0)

        # Create bar plot
        plt.bar(counts.index, counts.values, color=color, edgecolor='black', alpha=0.8)

        # Formatting
        plt.title(title, fontsize=16, fontweight='bold')
        plt.xlabel('Score (1-10)', fontsize=16)
        plt.ylabel('Number of Participants', fontsize=16)
        plt.xticks(range(1, 11), fontsize=12)
        plt.yticks(fontsize=12)

        # Add some headroom for the bars
        plt.ylim(0, max(counts.values) + 2)

    plt.suptitle(f'Usability Study Results (N={len(df)})', fontsize=20)
    plt.tight_layout()
    plt.subplots_adjust(top=0.85)

    plt.show()