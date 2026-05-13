# Music Theory GraphDB Prototype

This project explores using a Graph Database (modeled via SQLite locally) to suggest chord progressions based on specific musical genres, like Neo-Soul, Jazz, Gospel, and Pop.

## Project Structure

1. **`/data-pipeline`**
   - Python-based ingestion script.
   - Generates and normalizes dummy chord sequences.
   - Calculates weighted probability edges between chords based on genre transitions.
   - Outputs `music_graph.db` (SQLite).
   - Usage:
     ```bash
     cd data-pipeline
     python3 -m venv venv
     source venv/bin/activate
     pip install pandas datasets
     python ingest.py
     ```

2. **`/api`**
   - TypeScript Express server.
   - Exposes REST endpoints to query the music graph.
   - Usage:
     ```bash
     cd api
     npm install
     npx ts-node --esm index.ts
     ```
   - Endpoints:
     - `GET /api/chords`: Returns all available chords in the graph.
     - `GET /api/genres`: Returns all genres present in the graph.
     - `GET /api/next-chords?chord=Cmaj9&genre=Neo-Soul`: Returns weighted next chord suggestions based on genre data.

## Next Steps
- Ingest real data from a larger dataset or Hooktheory API.
- Use a dedicated graph database like Neo4j for more advanced querying (e.g. Cypher pathfinding for longer progression generation).
