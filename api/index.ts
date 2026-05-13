import express from 'express';
import type { Request, Response } from 'express';
import sqlite3 from 'sqlite3';
import cors from 'cors';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const port = process.env.PORT || 3000;

app.use(cors());
app.use(express.json());

const dbPath = path.resolve(__dirname, '../data-pipeline/music_graph.db');
const db = new sqlite3.Database(dbPath, (err) => {
    if (err) {
        console.error('Error connecting to database:', err);
    } else {
        console.log(`Connected to SQLite database at ${dbPath}`);
    }
});

app.get('/api/next-chords', (req: Request, res: Response): void => {
    const chord = req.query.chord as string;
    const genre = req.query.genre as string;

    if (!chord) {
        res.status(400).json({ error: 'Missing chord parameter' });
        return;
    }

    let query = `
        SELECT to_node as chord, weight as probability, genre, count
        FROM edges
        WHERE from_node = ?
    `;
    const params: any[] = [chord];

    if (genre) {
        query += ` AND genre = ?`;
        params.push(genre);
    }

    query += ` ORDER BY probability DESC, count DESC`;

    db.all(query, params, (err, rows) => {
        if (err) {
            console.error(err);
            res.status(500).json({ error: 'Database error' });
            return;
        }
        res.json({ current_chord: chord, suggestions: rows });
    });
});

app.get('/api/chords', (req: Request, res: Response): void => {
    db.all('SELECT id as chord FROM nodes ORDER BY id', [], (err, rows) => {
        if (err) {
            console.error(err);
            res.status(500).json({ error: 'Database error' });
            return;
        }
        res.json({ chords: rows.map((r: any) => r.chord) });
    });
});

app.get('/api/genres', (req: Request, res: Response): void => {
    db.all('SELECT DISTINCT genre FROM edges ORDER BY genre', [], (err, rows) => {
        if (err) {
            console.error(err);
            res.status(500).json({ error: 'Database error' });
            return;
        }
        res.json({ genres: rows.map((r: any) => r.genre) });
    });
});

app.listen(port, () => {
    console.log(`Server running at http://localhost:${port}`);
});
