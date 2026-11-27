from flask import Flask, request, jsonify
import random, string, time

app = Flask(__name__)
stanze = {}

def nuovo_codice():
    return ''.join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=6))

@app.route("/")
def home():
    return "BEHIND YOU SERVER ONLINE"

@app.route("/crea", methods=["POST"])
def crea():
    codice = nuovo_codice()
    stanze[codice] = {"giocatori": {}, "tasks": 0, "start": False, "creata": time.time()}
    return jsonify({"codice": codice})

@app.route("/unisciti", methods=["POST"])
def unisciti():
    d = request.json
    codice = d.get("codice","").upper()
    nome = d.get("nome","TU")
    if codice not in stanze:
        return jsonify({"errore": "Stanza non trovata"}), 404
    stanza = stanze[codice]
    if len(stanza["giocatori"]) >= 4:
        return jsonify({"errore": "Stanza piena"}), 400
    pid = ''.join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=8))
    stanza["giocatori"][pid] = {"nome": nome, "x": 1500, "y": 1000, "vivo": True, "killer": False}
    return jsonify({"id": pid, "codice": codice})

@app.route("/avvia", methods=["POST"])
def avvia():
    d = request.json
    codice = d.get("codice","").upper()
    if codice not in stanze: return jsonify({"errore":"no"}),404
    stanza = stanze[codice]
    giocatori = list(stanza["giocatori"].keys())
    if len(giocatori) < 2:
        return jsonify({"errore":"Servono almeno 2 giocatori"}),400
    killer_id = random.choice(giocatori)
    for pid in giocatori:
        stanza["giocatori"][pid]["killer"] = (pid == killer_id)
        stanza["giocatori"][pid]["vivo"] = True
    stanza["start"] = True
    stanza["tasks"] = 0
    return jsonify({"ok": True, "killer": killer_id})

@app.route("/stato", methods=["GET"])
def stato():
    codice = request.args.get("codice","").upper()
    if codice not in stanze: return jsonify({"errore":"no"}),404
    return jsonify(stanze[codice])

@app.route("/muovi", methods=["POST"])
def muovi():
    d = request.json
    codice = d.get("codice","").upper()
    pid = d.get("id")
    if codice not in stanze or pid not in stanze[codice]["giocatori"]:
        return jsonify({"errore":"no"}),404
    g = stanze[codice]["giocatori"][pid]
    g["x"] = d.get("x", g["x"])
    g["y"] = d.get("y", g["y"])
    if "vivo" in d: g["vivo"] = d["vivo"]
    if "tasks" in d: stanze[codice]["tasks"] = d["tasks"]
    return jsonify({"ok": True})

@app.route("/uccidi", methods=["POST"])
def uccidi():
    d = request.json
    codice = d.get("codice","").upper()
    vittima = d.get("vittima")
    if codice in stanze and vittima in stanze[codice]["giocatori"]:
        stanze[codice]["giocatori"][vittima]["vivo"] = False
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
