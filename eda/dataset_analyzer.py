import os
import glob
from collections import Counter
import matplotlib.pyplot as plt
import seaborn as sns
import librosa
from tqdm import tqdm

class DatasetAnalyzer:
    def __init__(self, data_dir="data"):
        self.audio_dir = os.path.join(data_dir, "labeled", "audio")
        self.label_dir = os.path.join(data_dir, "labeled", "chordlab")
        self.audio_files = sorted(glob.glob(os.path.join(self.audio_dir, "*.mp3")))
        self.label_files = sorted(glob.glob(os.path.join(self.label_dir, "*.lab")))
        
    def check_file_counts(self):
        """Check the number of file in the data folder"""
        print(f"Number of audio files: {len(self.audio_files)}")
        print(f"Number of label files: {len(self.label_files)}")
        return len(self.audio_files), len(self.label_files)
        
    def analyze_chords(self):
        """Read all lab file and calculate duration of each chord"""
        chord_counter = Counter()
        total_duration = 0.0
        
        print("Analyzing chord label files...")
        for lab_file in tqdm(self.label_files):
            with open(lab_file, 'r') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 3:
                        start_time = float(parts[0])
                        end_time = float(parts[1])
                        chord = parts[2]
                        duration = end_time - start_time
                        
                        chord_counter[chord] += duration
                        total_duration += duration
                        
        return chord_counter, total_duration

    def plot_top_chords(self, chord_counter, top_n=20):
        """Draw a bar chart of the Top N most common chords"""
        chords = [item[0] for item in chord_counter.most_common(top_n)]
        durations = [item[1] for item in chord_counter.most_common(top_n)]
        
        plt.figure(figsize=(12, 6))
        sns.barplot(x=durations, y=chords, hue=chords, palette="viridis", legend=False)
        plt.title(f"Top {top_n} most common chords (by total seconds)")
        plt.xlabel("Total durations (seconds)")
        plt.ylabel("Chords")
        plt.tight_layout()
        plt.show()

    def analyze_song_durations(self):
        """Calculate the duration of each song based on the last timestamp in its lab file"""
        durations = []
        print("Analyzing song durations...")
        for lab_file in tqdm(self.label_files):
            with open(lab_file, 'r') as f:
                # Skip empty lines (Specially the empty lines at the ends of the line)
                lines = [line.strip() for line in f if line.strip()]
                if lines:
                    last_line = lines[-1].split()
                    if len(last_line) >= 2:
                        duration = float(last_line[1])
                        durations.append(duration)
        return durations

    def plot_song_durations(self, durations):
        """Draw a histogram of song durations"""
        plt.figure(figsize=(10, 5))
        sns.histplot(durations, bins=30, kde=True, color="coral")
        plt.title("Distribution of Song Durations")
        plt.xlabel("Duration (seconds)")
        plt.ylabel("Number of Songs")
        plt.tight_layout()
        plt.show()

    def analyze_n_chord(self, chord_counter, total_duration):
        """Analyze the proportion of 'N' (No Chord / Silence)"""
        n_duration = chord_counter.get('N', 0.0)
        percentage = (n_duration / total_duration) * 100 if total_duration > 0 else 0
        print(f"Total 'N' (No Chord) duration: {n_duration:.2f} seconds")
        print(f"Percentage of 'N' in dataset: {percentage:.2f}%")
        
        # Plot pie chart
        plt.figure(figsize=(6, 6))
        plt.pie([n_duration, total_duration - n_duration], labels=['N (No Chord)', 'Other Chords'], 
                autopct='%1.1f%%', colors=['#ff9999','#66b3ff'], startangle=90)
        plt.title("Proportion of 'N' (No Chord) in Dataset")
        plt.show()

    def analyze_root_notes(self, chord_counter):
        """Extract root notes (C, C#, D...) from chords and plot distribution"""
        root_counter = Counter()
        for chord, duration in chord_counter.items():
            if chord == 'N':
                continue
            # Extract root note (everything before ':' or '/')
            root = chord.split(':')[0].split('/')[0]
            root_counter[root] += duration
            
        roots = [item[0] for item in root_counter.most_common(12)] # Top 12 notes
        durations = [item[1] for item in root_counter.most_common(12)]
        
        plt.figure(figsize=(12, 5))
        sns.barplot(x=roots, y=durations, hue=roots, palette="Set2", legend=False)
        plt.title("Root Note Distribution (Guitar-friendly keys bias)")
        plt.xlabel("Root Note")
        plt.ylabel("Total Duration (seconds)")
        plt.tight_layout()
        plt.show()
