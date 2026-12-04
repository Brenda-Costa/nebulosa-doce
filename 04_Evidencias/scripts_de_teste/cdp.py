# -*- coding: utf-8 -*-
"""
Controle do navegador Microsoft Edge pelo "Chrome DevTools Protocol" (CDP).

Usado para testar o jogo e tirar as capturas de tela: abre o Edge sem janela
(modo headless), carrega a página, aperta teclas de verdade (os mesmos eventos
keydown/keyup que um teclado gera), lê variáveis do jogo e salva prints em PNG.

Só usa a biblioteca padrão do Python (o WebSocket foi escrito à mão).
"""
import base64
import json
import os
import socket
import struct
import subprocess
import tempfile
import time
import urllib.request

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


class WebSocket:
    def __init__(self, url):
        assert url.startswith("ws://")
        resto = url[5:]
        host_porta, caminho = resto.split("/", 1)
        host, porta = host_porta.split(":")
        self.sock = socket.create_connection((host, int(porta)), timeout=60)
        chave = base64.b64encode(os.urandom(16)).decode()
        pedido = (f"GET /{caminho} HTTP/1.1\r\nHost: {host_porta}\r\nUpgrade: websocket\r\n"
                  f"Connection: Upgrade\r\nSec-WebSocket-Key: {chave}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(pedido.encode())
        resposta = b""
        while b"\r\n\r\n" not in resposta:
            resposta += self.sock.recv(1)
        assert b" 101 " in resposta.split(b"\r\n")[0], resposta

    def enviar(self, texto):
        dados = texto.encode()
        cab = bytearray([0x81])
        n = len(dados)
        if n < 126:
            cab.append(0x80 | n)
        elif n < 65536:
            cab.append(0x80 | 126)
            cab += struct.pack(">H", n)
        else:
            cab.append(0x80 | 127)
            cab += struct.pack(">Q", n)
        mascara = os.urandom(4)
        cab += mascara
        self.sock.sendall(bytes(cab) + bytes(b ^ mascara[i % 4] for i, b in enumerate(dados)))

    def _ler(self, n):
        buf = b""
        while len(buf) < n:
            parte = self.sock.recv(n - len(buf))
            if not parte:
                raise ConnectionError("conexão fechada")
            buf += parte
        return buf

    def receber(self):
        mensagem = b""
        while True:
            b1, b2 = self._ler(2)
            fim, opcode = b1 & 0x80, b1 & 0x0F
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._ler(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._ler(8))[0]
            dados = self._ler(n)
            if opcode == 9:  # ping
                continue
            mensagem += dados
            if fim:
                return mensagem.decode()


TECLAS = {
    "ArrowLeft": 37, "ArrowUp": 38, "ArrowRight": 39, "ArrowDown": 40,
    " ": 32, "Enter": 13, "p": 80, "h": 72, "a": 65, "d": 68, "w": 87, "s": 83,
}
CODIGOS = {" ": "Space", "Enter": "Enter", "p": "KeyP", "h": "KeyH", "a": "KeyA", "d": "KeyD", "w": "KeyW", "s": "KeyS"}


class Navegador:
    def __init__(self, largura=1280, altura=900, porta=9333):
        self.pasta = tempfile.mkdtemp(prefix="edge_cdp_")
        self.proc = subprocess.Popen([
            EDGE, "--headless=new", f"--remote-debugging-port={porta}", f"--user-data-dir={self.pasta}",
            f"--window-size={largura},{altura}", "--autoplay-policy=no-user-gesture-required",
            "--no-first-run", "--hide-scrollbars", "about:blank"],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(100):
            try:
                lista = json.load(urllib.request.urlopen(f"http://127.0.0.1:{porta}/json/list"))
                pagina = [p for p in lista if p["type"] == "page"][0]
                break
            except Exception:
                time.sleep(0.1)
        self.ws = WebSocket(pagina["webSocketDebuggerUrl"])
        self.id = 0
        self.eventos = []
        self.cmd("Page.enable")
        self.cmd("Runtime.enable")
        self.tamanho(largura, altura)

    def cmd(self, metodo, **params):
        self.id += 1
        meu = self.id
        self.ws.enviar(json.dumps({"id": meu, "method": metodo, "params": params}))
        while True:
            msg = json.loads(self.ws.receber())
            if msg.get("id") == meu:
                if "error" in msg:
                    raise RuntimeError(f"{metodo}: {msg['error']}")
                return msg.get("result", {})
            self.eventos.append(msg)

    def tamanho(self, largura, altura, escala=1):
        self.cmd("Emulation.setDeviceMetricsOverride", width=largura, height=altura,
                 deviceScaleFactor=escala, mobile=False)

    def abrir(self, url, espera=1.0):
        self.eventos = []
        self.cmd("Page.navigate", url=url)
        fim = time.time() + 15
        while time.time() < fim:
            if self.js("document.readyState") == "complete":
                break
            time.sleep(0.1)
        time.sleep(espera)

    def js(self, expressao):
        r = self.cmd("Runtime.evaluate", expression=expressao, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError(r["exceptionDetails"].get("exception", {}).get("description", r))
        return r.get("result", {}).get("value")

    def erros_console(self):
        erros = []
        for e in self.eventos:
            if e.get("method") == "Runtime.exceptionThrown":
                erros.append(e["params"]["exceptionDetails"].get("exception", {}).get("description", "erro"))
            if e.get("method") == "Runtime.consoleAPICalled" and e["params"]["type"] in ("error", "warning"):
                erros.append(" ".join(str(a.get("value", a.get("description"))) for a in e["params"]["args"]))
        return erros

    def tecla(self, nome, evento="keyDown"):
        cod = TECLAS[nome]
        p = dict(type=evento, windowsVirtualKeyCode=cod, nativeVirtualKeyCode=cod,
                 key=nome, code=CODIGOS.get(nome, nome))
        if evento == "keyDown" and nome in (" ", "Enter"):
            p["text"] = "\r" if nome == "Enter" else " "
        self.cmd("Input.dispatchKeyEvent", **p)

    def apertar(self, nome, segurar=0.05):
        self.tecla(nome, "keyDown")
        time.sleep(segurar)
        self.tecla(nome, "keyUp")

    def digitar(self, texto):
        self.cmd("Input.insertText", text=texto)

    def clicar(self, seletor):
        caixa = self.js(f"(function(){{var r=document.querySelector({json.dumps(seletor)}).getBoundingClientRect();"
                        f"return [r.x+r.width/2, r.y+r.height/2];}})()")
        for tipo in ("mousePressed", "mouseReleased"):
            self.cmd("Input.dispatchMouseEvent", type=tipo, x=caixa[0], y=caixa[1], button="left", clickCount=1)

    def print(self, caminho, seletor=None, pagina_inteira=False):
        params = {"format": "png"}
        if seletor:
            r = self.js(f"(function(){{var r=document.querySelector({json.dumps(seletor)}).getBoundingClientRect();"
                        f"return [r.x, r.y, r.width, r.height];}})()")
            params["clip"] = {"x": r[0], "y": r[1], "width": r[2], "height": r[3], "scale": 1}
        if pagina_inteira:
            alt = self.js("document.documentElement.scrollHeight")
            larg = self.js("document.documentElement.scrollWidth")
            params["clip"] = {"x": 0, "y": 0, "width": larg, "height": alt, "scale": 1}
            params["captureBeyondViewport"] = True
        dados = self.cmd("Page.captureScreenshot", **params)["data"]
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "wb") as arq:
            arq.write(base64.b64decode(dados))
        return caminho

    def fechar(self):
        try:
            self.cmd("Browser.close")
        except Exception:
            pass
        self.proc.wait(timeout=10)
