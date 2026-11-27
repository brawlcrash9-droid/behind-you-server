from flask import Flask, request, jsonify
import random
import time

app = Flask(__name__)

# Stanze in memoria: { "4832": {"giocatori": [...], "creata": ...} }
stanze = {}
posizioni = {}

@app.route("/")
def home():
    return jsonify({"stato": "online", "gioco": "Behind You", "stanze_attive": len(stanze)})

@app.route("/pos", methods=["POST"])
def ricevi_pos():
    try:
        dati = request.get_json(force=True, silent=True) or {}
        posizioni["ultimo"] = {"x": dati.get("x", 0), "y": dati.get("y", 0), "time": time.time()}
        return jsonify({"ok": True})
    except Exception as e:
        return jsonify({"ok": False, "errore": str(e)})

@app.route("/crea", methods=["POST"])
def crea_stanza():
    # Crea un codice di 4 cifre che non esiste già
    while True:
        codice = str(random.randint(1000, 9999))
        if codice not in stanze:
            break
    stanze[codice] = {
        "giocatori": [],
        "creata": time.time(),
        "iniziata": False
    }
    print(f"STANZA CREATA: {codice}")
    return jsonify({"ok": True, "codice": codice})

@app.route("/unisciti", methods=["POST"])
def unisciti_stanza():
    dati = request.get_json(force=True, silent=True) or {}
    codice = str(dati.get("codice", "")).strip().upper()
    nome = dati.get("nome", "Giocatore")

    if codice not in stanze:
        return jsonify({"ok": False, "errore": "Stanza non trovata"}), 404

    stanza = stanze[codice]
    # Aggiungi giocatore se non c'è già
    if nome not in stanza["giocatori"]:
        stanza["giocatori"].append(nome)

    return jsonify({"ok": True, "codice": codice, "giocatori": stanza["giocatori"]})

@app.route("/stanza/<codice>", methods=["GET"])
def info_stanza(codice):
    codice = str(codice).strip().upper()
    if codice not in stanze:
        return jsonify({"ok": False, "errore": "Stanza non trovata"}), 404
    return jsonify({"ok": True, "codice": codice, "giocatori": stanze[codice]["giocatori"], "iniziata": stanze[codice]["iniziata"]})

@app.route("/inizia", methods=["POST"])
def inizia():
    dati = request.get_json(force=True, silent=True) or {}
    codice = str(dati.get("codice", "")).strip().upper()
    if codice not in stanze:
        return jsonify({"ok": False}), 404
    stanze[codice]["iniziata"] = True
    return jsonify({"ok": True})

@app.route("/posizioni", methods=["GET"])
def tutte_pos():
    return jsonify(posizioni)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
