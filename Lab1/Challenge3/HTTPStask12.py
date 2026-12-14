from flask import *
import ssl
app = Flask(__name__)
app.config.update(
        SECRET_KEY = 't34mbr15c0l4',
        SESSION_COOKIE_SECURE = True,
        SESSION_COOKIE_HTTPONLY = True
    )

@app.after_request
def log_response_details(response):
    
    print("\n--- DETTAGLI RISPOSTA ---")
    print(f"Stato HTTP: {response.status}")          # Es. "200 OK"
    print(f"Codice Stato: {response.status_code}")    # Es. 200
    print(f"Headers:\n{response.headers}")            # Mostra tutti i metadati
    print(f"Corpo (Data): {response.get_data(as_text=True)}") # Il contenuto effettivo
    print("-------------------------\n")
    return response # È obbligatorio restituire l'oggetto response

@app.route("/", methods=["GET"])
def basic():
    return('',200)

@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data['user']
    passw = data['password']
    if passw != 'netsec' :
        return('', 401)
    session['username'] = username
    
    return('',200)

@app.route("/me", methods=["GET"])
def me():
    if("username" in session.keys()):
        return jsonify(
            {'user':session['username']}
        ), 200
    return('', 401)

if __name__ == "__main__":
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain('public_certificate.pem', 'private_key.pem')

    app.run("0.0.0.0", ssl_context= ssl_context, port=8443)