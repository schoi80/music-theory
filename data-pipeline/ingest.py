import sqlite3
import pandas as pd
from datasets import load_dataset
from collections import defaultdict
import json

def normalize_chord(chord):
    if not isinstance(chord, str):
        return None
    chord = chord.strip()
    if chord == 'N': return None
    return chord

def main():
    print("Loading Chord dataset...")
    # Generate a more extensive dummy dataset that models Neo-Soul/R&B accurately based on the chat

    neo_soul_songs = [
        "Cmaj9 Am9 Dm11 G7b9",
        "E7b9 Am9 Dm11 G7b9",
        "Em11 Ebm11 Dm11 G7b9 Cmaj9",
        "Ab7b9 G7b9 Cmaj9 Am9",
        "Dm11 G7b9 Cmaj9 A7b9 Dm11",
        "Fm9 Bb13 Ebmaj9 C7b9 Fm9",
        "Am9 D13 Gmaj9 E7b9 Am9",
    ]

    pop_songs = [
        "C G Am F",
        "G D Em C",
        "C Am F G",
        "F G C Am",
        "Am F C G",
    ]

    gospel_songs = [
        "Cmaj7 F9 Bbmaj7 Eb9 Abmaj7",
        "C7 F7 C7 G7 F7 C7",
        "Ab7b9 G7b9 Cmaj9",
    ]

    jazz_songs = [
        "Dm7 G7 Cmaj7",
        "Am7 D7 Gmaj7",
        "Em7 A7 Dmaj7",
        "Cmaj7 A7b9 Dm7 G7",
    ]

    df_data = []
    for s in neo_soul_songs:
        df_data.append({'genre': 'Neo-Soul', 'chords': s.split()})
    for s in pop_songs:
        df_data.append({'genre': 'Pop', 'chords': s.split()})
    for s in gospel_songs:
        df_data.append({'genre': 'Gospel', 'chords': s.split()})
    for s in jazz_songs:
        df_data.append({'genre': 'Jazz', 'chords': s.split()})

    df = pd.DataFrame(df_data)

    print(f"Dummy Dataset created. Total songs: {len(df)}")

    transitions = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))
    nodes_set = set()

    for idx, row in df.iterrows():
        genre = row.get('genre', 'Pop')
        chords = row.get('chords', [])

        prev_chord = None
        for raw_chord in chords:
            chord = normalize_chord(raw_chord)
            if not chord: continue
            nodes_set.add(chord)
            if prev_chord:
                transitions[genre][prev_chord][chord] += 1
            prev_chord = chord

    print(f"Found {len(nodes_set)} unique chords.")

    db_path = "music_graph.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS nodes (
        id TEXT PRIMARY KEY,
        name TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS edges (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        from_node TEXT,
        to_node TEXT,
        genre TEXT,
        weight REAL,
        count INTEGER,
        FOREIGN KEY(from_node) REFERENCES nodes(id),
        FOREIGN KEY(to_node) REFERENCES nodes(id)
    )
    ''')

    cursor.execute('DELETE FROM edges')
    cursor.execute('DELETE FROM nodes')

    nodes_data = [(chord, chord) for chord in nodes_set]
    cursor.executemany("INSERT INTO nodes (id, name) VALUES (?, ?)", nodes_data)

    edges_data = []
    for genre, from_chords in transitions.items():
        for from_chord, to_chords in from_chords.items():
            total_transitions = sum(to_chords.values())
            for to_chord, count in to_chords.items():
                probability = count / total_transitions
                edges_data.append((from_chord, to_chord, genre, probability, count))

    cursor.executemany('''
    INSERT INTO edges (from_node, to_node, genre, weight, count)
    VALUES (?, ?, ?, ?, ?)
    ''', edges_data)

    conn.commit()
    conn.close()

    print(f"Database seeded successfully with {len(edges_data)} edges in {db_path}.")

if __name__ == "__main__":
    main()
