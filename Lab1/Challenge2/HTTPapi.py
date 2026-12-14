import socket
import json
from urllib.parse import urlparse, parse_qs

TextArray = ["a"]
Index = 1

def http_response(status_code, body = '', content_type = "text/plain; charset=utf-8"):
    reasons = {
        200: "OK",
        201: "Created",
        204: "No Content",
        400: "Bad Request",
        404: "Not Found",
        405: "Method Not Allowed",
        415: "Unsupported Media Type"
    }
    
    reason = reasons.get(status_code, "OK")

    if isinstance(body, str):
        body = body.encode("utf-8")

    response = (
        f"HTTP/1.1 {status_code} {reason}\r\n"
        f"Content-Type: {content_type}\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"\r\n"
    )
    response = response.encode("utf-8") + body
    return response

def handle_request(request_bytes):
    global Index
    global TextArray
    try:
        parts = request_bytes.split(b"\r\n\r\n", 1)
        header_part = parts[0].decode("iso-8859-1")
        body_bytes = parts[1] if len(parts) > 1 else b""
        
        lines = header_part.split("\r\n")
        request_line = lines[0]
        method, target, _ = request_line.split()


        headers = {}
        for line in lines[1:]:
            if ":" in line:
                key, val = line.split(":", 1)
                headers[key.strip().lower()] = val.strip()

        parsed = urlparse(target)
        path = parsed.path
        
        if path == "/":
            return http_response(200, b'OK', "text/plain; charset=utf-8")

        if path.startswith('/echo'):
            query_params = parse_qs(parsed.query)
            msg = query_params.get("msg", ["non worka"])
            messaggino = msg[0]
            
            body = f'{{"msg": "{messaggino}"}}'.encode("utf-8")
            return http_response(200, body, "application/json")

        if path == "/notes" or path == "/notes/":
            if method == "POST":
                content_type = headers.get("content-type", "")
                if not content_type.lower().startswith("application/json"):
                    return http_response(415, b"Unsupported Media Type", "text/plain; charset=utf-8")
                
                try:
                    data = json.loads(body_bytes.decode("utf-8"))
                except (json.JSONDecodeError, UnicodeDecodeError):
                    return http_response(400, b"Malformed JSON", "text/plain; charset=utf-8")
                
                if not isinstance(data, dict) or "text" not in data or not isinstance(data["text"], str):
                    return http_response(400, b"Missing or non-string text", "text/plain; charset=utf-8")
                
                TextArray.append(data["text"])
                body = f'{{"id": {Index}}}'.encode("utf-8")
                Index += 1
                return http_response(201, body, "application/json")
            else:
                return http_response(405, b"Method Not Allowed", "text/plain; charset=utf-8")


        elif path.startswith('/notes/'):
            id_str = path[len("/notes/"):].strip("/")
            
            if not id_str.isdigit():
                return http_response(404, b"Not Found", "text/plain; charset=utf-8")
            
            idpreso = int(id_str)
            
            if idpreso < 0 or idpreso >= len(TextArray) or TextArray[idpreso] is None:
                return http_response(404, b"Not Found", "text/plain; charset=utf-8")
            
            if method == "GET":
                body = json.dumps({"id": idpreso, "text": TextArray[idpreso]}).encode("utf-8")
                return http_response(200, body, "application/json")
            
            elif method == "DELETE":
                TextArray[idpreso] = None
                return http_response(204, b"", "application/json")
            
            else:
                return http_response(405, b"Method Not Allowed", "text/plain; charset=utf-8")

        return http_response(404, b'Not Found')

    except Exception as e:
        print(f"Error handling request: {e}")
        return http_response(400, b"Bad Request", "text/plain; charset=utf-8")

def serve():
    HOST, PORT = "0.0.0.0", 8080
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((HOST, PORT))
        server.listen(5)

        print(f"Listening on http://{HOST}:{PORT}")

        while True:
            client, _ = server.accept()
            with client:
                request = client.recv(4096)
                response = handle_request(request)
                client.sendall(response)

if __name__ == "__main__":
    serve()


flag = "netsec{1m_4_t34p0t_418_e26b256b}"