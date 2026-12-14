from flask import Flask, request

app = Flask(__name__)
latest_token = ""

@app.route("/", methods=["GET"])
def index():
    return "Onion service active", 200, {"Content-Type": "text/plain"}

@app.route("/claim", methods=["GET", "POST"])
def claim():
    global latest_token
    if request.method == "POST":
        latest_token = request.get_data(as_text=True)
        return "OK", 200, {"Content-Type": "text/plain"}
    return latest_token, 200, {"Content-Type": "text/plain"}

@app.after_request
def log_response_details(response):
    print("\n--- DETTAGLI RISPOSTA ---")
    print(f"Stato HTTP: {response.status}")          # Es. "200 OK"
    print(f"Codice Stato: {response.status_code}")    # Es. 200
    print(f"Headers:\n{response.headers}")            # Mostra tutti i metadati
    print(f"Corpo (Data): {response.get_data(as_text=True)}") # Il contenuto effettivo
    print("-------------------------\n")
    return response # È obbligatorio restituire l'oggetto response

if __name__ == "__main__":
    HOST, PORT = '0.0.0.0', 8090
    app.run(host=HOST, port=PORT)