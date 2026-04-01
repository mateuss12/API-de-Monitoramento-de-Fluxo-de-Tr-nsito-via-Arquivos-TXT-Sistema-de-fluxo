import sqlite3

conn = sqlite3.connect("dados.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM arquivos LIMIT 10")
dados = cursor.fetchall()

for linha in dados:
    print(linha)

conn.close()
