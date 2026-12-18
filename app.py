from flask import Flask, render_template
from database import init_db, get_db_connection
from flask import request, jsonify
app = Flask(__name__)
@app.route("/")
def home ():
    return render_template("index.html")
@app.route("/api/spettacoli", methods=["GET"])

def elenco_spettacoli():
    conn = get_db_connection()
    
    spettacoli = conn.execute(
        "SELECT * FROM spettacoli"
    ).fetchall()

    conn.close()

    return jsonify([dict(spettacolo) for spettacolo in spettacoli])

@app.route("/api/prenotazioni", methods=["POST"])
def crea_prenotazione():
    dati = request.get_json(silent=True) or {}

    nome = dati.get("nome")
    email = dati.get("email")
    spettacolo_id = dati.get("spettacolo_id")
    rappresentazione_id = dati.get("rappresentazione_id")

    if not nome or not email or not spettacolo_id or not rappresentazione_id:
        return jsonify({
            "errore": "Tutti i campi sono obbligatori"
        }), 400

    conn = get_db_connection()

    rappresentazione = conn.execute(
        """SELECT id FROM rappresentazioni
        WHERE id = ? AND spettacolo_id = ?""",
        (rappresentazione_id, spettacolo_id)
    ).fetchone()

    if rappresentazione is None:
        conn.close()
        return jsonify({
            "errore": "Rappresentazione non trovata"
        }),404

    conn.execute(
        """INSERT INTO prenotazioni 
        (nome, email, spettacolo_id, rappresentazione_id)
           VALUES (?, ?, ?, ?)""",
        (nome, email, spettacolo_id, rappresentazione_id)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "messaggio": "Prenotazione registrata correttamente"
    }), 201

@app.route("/api/prenotazioni", methods=["GET"])
def elenco_prenotazioni():

    conn = get_db_connection()
    
    prenotazioni = conn.execute("""
      SELECT
      prenotazioni.id,
      prenotazioni.nome,
      prenotazioni.email,
      spettacoli.titolo,
      prenotazioni.data_prenotazione,
      rappresentazioni.data,
      rappresentazioni.citta,
      rappresentazioni.paese,
      rappresentazioni.teatro
      FROM prenotazioni
      JOIN spettacoli
      ON prenotazioni.spettacolo_id = spettacoli.id
      JOIN rappresentazioni
      ON prenotazioni.rappresentazione_id = rappresentazioni.id
      ORDER BY prenotazioni.data_prenotazione DESC
    """).fetchall()

    conn.close()

    return jsonify([dict(prenotazione) for prenotazione in prenotazioni])

@app.route("/api/rappresentazioni/<int:spettacolo_id>", methods=["GET"])
def elenco_rappresentazioni(spettacolo_id):
    conn = get_db_connection()

    rappresentazioni = conn.execute(
        """SELECT id, data, citta, paese, teatro
        FROM rappresentazioni 
        WHERE spettacolo_id = ?
        ORDER BY data""",
    (spettacolo_id,)
    ).fetchall()

    conn.close()

    return jsonify([dict(rappresentazione) for rappresentazione in rappresentazioni])

@app.route("/amministrazione")
def amministrazione ():

    conn = get_db_connection()

    totale_prenotazioni = conn.execute("""
        SELECT COUNT(*)
        FROM prenotazioni
        JOIN rappresentazioni
        ON prenotazioni.rappresentazione_id = rappresentazioni.id
    """).fetchone()[0]

    prenotazioni = conn.execute("""
         SELECT 
         prenotazioni.id,
         prenotazioni.nome,
         prenotazioni.email,
         spettacoli.titolo,
         prenotazioni.data_prenotazione,
         rappresentazioni.data,
         rappresentazioni.citta,
         rappresentazioni.paese,
         rappresentazioni.teatro
         FROM prenotazioni
         JOIN spettacoli
         ON prenotazioni.spettacolo_id = spettacoli.id
         JOIN rappresentazioni
         ON prenotazioni.rappresentazione_id = rappresentazioni.id
         ORDER BY prenotazioni.data_prenotazione DESC
    """).fetchall()
    
    conn.close()

    return render_template(
        "amministrazione.html",
        prenotazioni=prenotazioni,
        totale_prenotazioni=totale_prenotazioni
    )

if __name__=="__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)

