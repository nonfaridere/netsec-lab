from socketserver import BaseRequestHandler, ThreadingTCPServer

dizionario = {
    'key': 'ciao'
}

class handler(BaseRequestHandler):
    bufferino = ''

    def pingu(self):
        self.request.send(b'PONG\n')

    def eco(self, msg):
        self.request.send((msg + '\n').encode())

    def settino(self, msg):
        parti = msg.split(" ", 1)
        if len(parti) == 2 and parti[0] != "" and parti[1] != "":
            key, answer = parti
            dizionario.update({key: answer})
            self.request.send(b'OK\n')
        else:
            self.request.send(b'ERR\n') 

    def gettino(self, msg):
        if msg != '':
            # Prende la chiave
            key = msg.split()[0]
            if key in dizionario:
                self.request.send((dizionario[key] + "\n").encode())
            else:
                self.request.send(b'NOT_FOUND\n')
        else:
            self.request.send(b'ERR\n') 

    def handle(self):
        while True:
            data = self.request.recv(1024)
            if not data:
                break  
            
            self.bufferino += data.decode('utf-8', errors='ignore')
            
            while '\n' in self.bufferino:
                chunk, self.bufferino = self.bufferino.split("\n", 1)
                chunk = chunk.strip() 
                
                if not chunk:
                    continue
                if chunk.startswith('PING'):
                    self.pingu()
                elif chunk.startswith('ECHO '):
                    self.eco(chunk[5:])
                elif chunk.startswith('SET '):
                    self.settino(chunk[4:])
                elif chunk.startswith('GET '):
                    self.gettino(chunk[4:])
                else:
                    self.request.send(b'ERR\n') 



if __name__ == "__main__":
    HOST, PORT = '10.8.0.4', 9001

    ThreadingTCPServer.allow_reuse_address = True
    with ThreadingTCPServer((HOST, PORT), handler) as server:
        print(f"Server avviato sulla porta {PORT}...")
        server.serve_forever()


flag = "netsec{0n3_l1n3_4t_4_t1m3_27d74bc3}"