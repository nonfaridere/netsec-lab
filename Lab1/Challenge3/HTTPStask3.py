from flask import *
import base64
import ssl
app = Flask(__name__)
app.config.update(
        SECRET_KEY = 't34mbr15c0l4',
        SESSION_COOKIE_SECURE = True,
        SESSION_COOKIE_HTTPONLY = True
    )

@app.route("/", methods=["GET"])
def basic():
    return('',200)

@app.route("/whoami", methods=["GET"])
def chisono():
    io = request.environ.get("SSL_CLIENT_CERT")
    cert = base64.b64decode(io.split("-----")[2])
    cert = "student-" + (cert.split(b"student-")[1][:6]).decode() #la giusta quantità di bruteforcing
    return(cert,200)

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
    ssl_context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ssl_context.load_cert_chain('public_certificate.pem', 'private_key.pem')
    ssl_context.load_verify_locations('ca.crt')
    ssl_context.verify_mode = ssl.CERT_REQUIRED

    app.run("0.0.0.0", ssl_context= ssl_context, port=8444)

flag = "netsec{mTLS_wh0_4r3_y0u_dc4618d8}"