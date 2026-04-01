import os
from datetime import datetime, timedelta
from flask import Flask, jsonify

app = Flask(__name__)

# 🔥 CONFIG DAS REGIONAIS (COM DIFERENÇA DE ESTRUTURA)
REGIONAIS = {
    "Pcaldas": {
        "path": r"\\192.168.0.5\pcaldasconsilux",
        "tipo": "normal",
        "equipamentos": ['6200001', '6200002']
    },
    "Cruz das almas": {
        "path": r"\\192.168.0.5\cruzconsilux",
        "tipo": "consilux",
        "equipamentos": ['6400001', '6400002']
    },
     "Itabira": {
        "path": r"\\192.168.0.5\itabiraconsilux",
        "tipo": "normal",
        "equipamentos": ['5900001', '5900002']
    },
    "Jequie": {
        "path": r"\\192.168.0.5\jequieconsilux",
        "tipo": "normal",
        "equipamentos": ['2700001', '2700002', '2700003', '2700004']
    },  
    "vila velha": {
        "path": r"\\192.168.0.5\vilavelhaconsilux",
        "tipo": "consilux",
        "equipamentos": ['6300008', '6300009', '6300010', '6300011', '6300019', '6300026']
    },
}


# 🔥 VARIÁVEIS GLOBAIS
dados_salvos = None
ultima_atualizacao = None


# 🔥 GERAR DIAS DO MÊS ATUAL
def dias_do_mes():
    hoje = datetime.today()
    primeiro_dia = hoje.replace(day=1)

    if hoje.month == 12:
        prox_mes = datetime(hoje.year + 1, 1, 1)
    else:
        prox_mes = datetime(hoje.year, hoje.month + 1, 1)

    ultimo_dia = prox_mes - timedelta(days=1)

    dias = []
    dia_atual = primeiro_dia

    while dia_atual <= ultimo_dia:
        dias.append(dia_atual.strftime("%Y%m%d"))
        dia_atual += timedelta(days=1)

    return dias


# 🔥 LISTAR ARQUIVOS
def listar_txt(caminho):
    if not os.path.exists(caminho):
        return []
    return [f for f in os.listdir(caminho) if f.upper().endswith('.TXT')]


# 🔥 ATUALIZAR DADOS
@app.route("/atualizar", methods=["GET"])
def atualizar():
    global dados_salvos, ultima_atualizacao

    resultado = {}
    dias = dias_do_mes()

    for regional, config in REGIONAIS.items():
        resultado[regional] = {}

        for equipamento in config["equipamentos"]:
            resultado[regional][equipamento] = {}

            for dia in dias:

                # 🔥 TRATAMENTO DA DIFERENÇA DE ESTRUTURA
                if config["tipo"] == "consilux":
                    pasta = os.path.join(config["path"], "CONSILUX", equipamento, dia)
                else:
                    pasta = os.path.join(config["path"], equipamento, dia)

                arquivos = listar_txt(pasta)

                resultado[regional][equipamento][dia] = arquivos

    dados_salvos = resultado
    ultima_atualizacao = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    return jsonify({
        "mensagem": "Dados atualizados com sucesso!",
        "ultima_atualizacao": ultima_atualizacao
    })


# 🔥 CONSULTAR DADOS
@app.route("/dados", methods=["GET"])
def dados():
    return jsonify({
        "dados": dados_salvos,
        "ultima_atualizacao": ultima_atualizacao
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)