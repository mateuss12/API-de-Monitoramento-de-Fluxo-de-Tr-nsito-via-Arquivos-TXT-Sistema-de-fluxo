import os
import time
import threading
import requests
from flask import Flask, jsonify, request

# ================= CONFIG =================
BASE_PATH = r"\\192.168.0.5\pcaldasconsilux"
EQUIPAMENTOS = ['6200001', '6200002']

THUNDER_URL = "http://127.0.0.1:5000/dados"  # endpoint que recebe POST
INTERVALO = 60 * 60 * 24  # 24h

app = Flask(__name__)

# ================= FUNÇÕES =================

def listar_txt(caminho):
    if not os.path.exists(caminho):
        return []
    return [f for f in os.listdir(caminho) if f.upper().endswith('.TXT')]

def pastas_ano_2026(equipamento):
    caminho_equip = os.path.join(BASE_PATH, equipamento)
    if not os.path.exists(caminho_equip):
        return []

    pastas = []
    for pasta in os.listdir(caminho_equip):
        caminho_completo = os.path.join(caminho_equip, pasta)

        if (
            os.path.isdir(caminho_completo)
            and pasta.isdigit()
            and len(pasta) == 8
            and pasta.startswith("2026")
        ):
            pastas.append(pasta)

    return sorted(pastas)

def gerar_dados():
    resultado = {}

    for equipamento in EQUIPAMENTOS:
        resultado[equipamento] = {}

        for dia in pastas_ano_2026(equipamento):
            pasta_dia = os.path.join(BASE_PATH, equipamento, dia)
            arquivos = listar_txt(pasta_dia)

            resultado[equipamento][dia] = arquivos

    return resultado

# ================= API =================

@app.route("/dados", methods=["GET", "POST"])
def dados():
    # 👉 GET = você acessa no navegador
    if request.method == "GET":
        return jsonify(gerar_dados())

    # 👉 POST = recebe dados (Thunder / automação)
    elif request.method == "POST":
        dados_recebidos = request.get_json()
        print("📥 Recebido via POST:")
        print(dados_recebidos)
        return jsonify({"status": "ok"})

# ================= ENVIO AUTOMÁTICO =================

def enviar_para_thunder():
    while True:
        try:
            dados = gerar_dados()
            response = requests.post(THUNDER_URL, json=dados)

            if response.status_code == 200:
                print("✅ Dados enviados com sucesso")
            else:
                print(f"❌ Erro ao enviar: {response.status_code}")

        except Exception as e:
            print("❌ Erro geral:", e)

        time.sleep(INTERVALO)

# ================= RUN =================

if __name__ == "__main__":
    # Thread rodando em paralelo
    threading.Thread(target=enviar_para_thunder, daemon=True).start()

    app.run(debug=True)