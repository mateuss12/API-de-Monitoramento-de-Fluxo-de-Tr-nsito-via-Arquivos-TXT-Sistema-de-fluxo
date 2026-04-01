import sqlite3
import requests
from datetime import datetime

API_URL = "http://127.0.0.1:5000/dados"

conn = sqlite3.connect("dados.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS arquivos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    regional TEXT,
    equipamento TEXT,
    arquivo TEXT UNIQUE,
    data_hora TEXT
)
""")

conn.commit()

# 🔥 BUSCAR DADOS
try:
    response = requests.get(API_URL)
    data = response.json()

    print("DEBUG resposta completa:", data)

    if not data.get("dados"):
        print("⚠️ API sem dados - rode /atualizar primeiro!")
        exit()

except Exception as e:
    print("❌ Erro de conexão:", e)
    exit()

dados = data["dados"]

novos = 0

# 🔥 LOOP CORRETO COM REGIONAL
for regional, equipamentos in dados.items():

    for equipamento, dias in equipamentos.items():

        for dia, arquivos in dias.items():

            # 🔥 SE NÃO TEM ARQUIVO → IGNORA
            if not arquivos:
                continue

            for arquivo in arquivos:

                try:
                    partes = arquivo.replace(".TXT", "").split("_")

                    # 🔥 VALIDAÇÃO FORTE
                    if len(partes) < 4:
                        print(f"⚠️ Arquivo fora do padrão: {arquivo}")
                        continue

                    data_str = partes[2]
                    hora_str = partes[3]

                    data_hora = datetime.strptime(
                        data_str + hora_str,
                        "%Y%m%d%H%M%S"
                    )

                    data_formatada = data_hora.strftime("%Y-%m-%d %H:%M:%S")

                    cursor.execute("""
                        INSERT OR IGNORE INTO arquivos (regional, equipamento, arquivo, data_hora)
                        VALUES (?, ?, ?, ?)
                    """, (regional, equipamento, arquivo, data_formatada))

                    if cursor.rowcount > 0:
                        novos += 1

                except Exception as e:
                    print(f"⚠️ Erro no arquivo {arquivo}: {e}")

conn.commit()

print(f"✅ {novos} novos arquivos inseridos!")
print("📦 Banco atualizado com sucesso!")

conn.close()