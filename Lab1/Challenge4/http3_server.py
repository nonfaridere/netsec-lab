import asyncio
import ssl
from hashlib import sha256
from aioquic.asyncio import QuicConnectionProtocol, serve
from aioquic.h3.connection import H3Connection
from aioquic.h3.events import HeadersReceived, DataReceived
from aioquic.quic.configuration import QuicConfiguration

class Http3Handler(QuicConnectionProtocol):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._h3 = H3Connection(self._quic)
        self._requests = {}

    def quic_event_received(self, event):
        for h3_event in self._h3.handle_event(event):
            if isinstance(h3_event, HeadersReceived):
                self._requests[h3_event.stream_id] = {
                    "headers": h3_event.headers,
                    "body": b""
                }
                if h3_event.stream_ended:
                    self._handle_request(h3_event.stream_id)

            elif isinstance(h3_event, DataReceived):
                if h3_event.stream_id in self._requests:
                    self._requests[h3_event.stream_id]["body"] += h3_event.data
                
                if h3_event.stream_ended:
                    self._handle_request(h3_event.stream_id)

    def _handle_request(self, stream_id):
        # Retrieve the buffered request data
        request = self._requests.get(stream_id)
        if not request:
            return

        # Parse headers
        headers_dict = {k: v for k, v in request["headers"]}
        path = headers_dict.get(b':path', b'/').decode()
        method = headers_dict.get(b':method', b'GET').decode()
        
        raw_body = request["body"]
        
        if path == '/hash' and method == 'POST':
            response_body = sha256(raw_body).hexdigest().encode()
        else:
            if method == 'POST':
                
                try:
                    text_body = raw_body.decode('utf-8')
                    response_text = f"QUIC received text POST on {path}: {text_body}"
                except UnicodeDecodeError:
                    response_text = f"QUIC received binary POST on {path} ({len(raw_body)} bytes)"
            else:
                response_text = f"HTTP/3"
                
            response_body = response_text.encode()

        # Send response headers
        self._h3.send_headers(
            stream_id=stream_id,
            headers=[
                (b':status', b'200'),
                (b'content-type', b'text/plain'),
                (b'content-length', str(len(response_body)).encode()),
            ],
        )
        # Send response body and close the stream
        self._h3.send_data(stream_id=stream_id, data=response_body, end_stream=True)
        
        # Clean up the completed request from memory
        del self._requests[stream_id]
        
        self.transmit()

async def handle_tcp_request(reader, writer):
    request_line = await reader.readline()
    method, path, request = request_line.split(b" ")
    headers = {}
    
    while True:
        line = await reader.readline()
        if not line or line == b'\r\n':
            break
        header_str = line.decode('utf-8').strip()
        if ':' in header_str:
            key, value = header_str.split(':', 1)
            headers[key.strip().lower()] = value.strip()

    request_body = b""
    if 'content-length' in headers:
        content_length = int(headers['content-length'])
        request_body = await reader.readexactly(content_length)
    
    if(path == b'/proto'):
        request = request.split(b"\r\n")[0]
        body = request + b"\n"
        response = (
            request + b" 200 OK\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n"
            b"Alt-Svc: h3=\":4433\"; ma=3600\r\n"
            b"Connection: close\r\n"
            b"\r\n"
            + body
        )
    elif(path == b'/hash' and (method == b'POST')):
        hash_bytes = sha256(request_body).hexdigest().encode()
        
        response = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: " + str(len(hash_bytes)).encode() + b"\r\n"
            b"Alt-Svc: h3=\":4433\"; ma=3600\r\n"
            b"Connection: close\r\n"
            b"\r\n"
            + hash_bytes
        )
    else:
        body = b"TCP connection successful.\n"
        response = (
            b"HTTP/1.1 200 OK\r\n"
            b"Content-Type: text/plain\r\n"
            b"Content-Length: " + str(len(body)).encode() + b"\r\n"
            b"Alt-Svc: h3=\":4433\"; ma=3600\r\n"
            b"Connection: close\r\n"
            b"\r\n"
            + body
        )
    
    writer.write(response)
    await writer.drain()
    writer.close()
    await writer.wait_closed()

async def main():
    HOST, port = '0.0.0.0', 4433
    ssl_context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ssl_context.load_cert_chain(certfile="server.crt", keyfile="server.key")
    ssl_context.set_alpn_protocols(['http/1.1'])

    tcp_server = await asyncio.start_server(
        handle_tcp_request, HOST, port=port, ssl=ssl_context
    )
    print("TCP Server listening on 0.0.0.0:4433 (HTTPS)")
    
    configuration = QuicConfiguration(is_client=False)
    configuration.load_cert_chain(certfile="server.crt", keyfile="server.key")
    
    await serve(HOST, port, configuration=configuration, create_protocol=Http3Handler)
    print("UDP Server listening on 0.0.0.0:4433 (QUIC)")

    async with tcp_server:
        await tcp_server.serve_forever()

if __name__ == '__main__':
    asyncio.run(main())

flag = "netsec{UDP_bu7_w1th_f33l1ng5_4f495b84}"