import sqlite3

def get_db_connection():
    conn = sqlite3.connect("nexus.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()

    conn.execute("""
       CREATE TABLE IF NOT EXISTS spettacoli (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       titolo TEXT NOT NULL,
       descrizione TEXT
       )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS prenotazioni (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT NOT NULL,
        email TEXT NOT NULL,
        spettacolo_id INTEGER NOT NULL,
        data_prenotazione TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (spettacolo_id) REFERENCES spettacoli(id)
        )
    """)

    conn.execute("""
    CREATE TABLE IF NOT EXISTS rappresentazioni (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       spettacolo_id INTEGER NOT NULL,
       data TEXT NOT NULL,
       citta TEXT NOT NULL,
       paese TEXT NOT NULL,
       teatro TEXT NOT NULL,
       FOREIGN KEY (spettacolo_id) REFERENCES spettacoli(id)
       )
    """)

    colonne = conn.execute(
        "PRAGMA table_info(prenotazioni)"
    ).fetchall()

    if not any(colonna["name"] == "rappresentazione_id" for colonna in colonne):
        conn.execute("""
           ALTER TABLE prenotazioni
           ADD COLUMN rappresentazione_id INTEGER
           REFERENCES rappresentazioni(id)
        """)

    numero_spettacoli = conn.execute(
        "SELECT COUNT(*) FROM spettacoli"
    ).fetchone()[0]

    if numero_spettacoli == 0:
        spettacoli = [
            ("Frammenti di noi", "Una riflessione sulla ricerca dell'identità personale."),
            ("Il peso del silenzio", "Uno spettacolo dedicato all'attenzione e all'importanza del silenzio."),
            ("Il ritmo del tempo", "Una creazione che riflette su cos'è il tempo e come viene percepito.")
        ]

        conn.executemany(
            "INSERT INTO spettacoli (titolo, descrizione) VALUES (?, ?)",
            spettacoli
        )

    numero_rappresentazioni = conn.execute(
            "SELECT COUNT(*) FROM rappresentazioni"
        ).fetchone()[0]

    if numero_rappresentazioni == 0:
        rappresentazioni = [
            (1,"2027-03-15", "Roma", "Italia", "Teatro Argentina"),
            (1,"2027-03-22", "Parigi","Francia", "Théâtre de la Ville"),
            (1,"2027-04-5", "Milano", "Italia", "Piccolo Teatro"),
            
            (2,"2027-04-18", "Napoli", "Italia", "Teatro Bellini"),
            (2,"2027-04-26", "Berlino", "Germania", "Volksbühne"),
            (2,"2027-05-8", "Torino", "Italia", "Teatro Carignano"),
            
            (3,"2027-05-16","Firenze", "Italia", "Teatro della Pergola"),
            (3,"2027-05-24", "Londra", "Regano Unito", "Sadler's Wells"),
            (3,"2027-06-02", "Venezia", "Italia", "Teatro Goldoni")
            ]
        
        conn.executemany(""" 
            INSERT INTO rappresentazioni
            (spettacolo_id, data, citta, paese, teatro)
            VALUES(?, ?, ?, ?, ?)
        """, rappresentazioni)
            
    conn.commit()
    conn.close()