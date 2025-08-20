import pandas as pd
import requests
from datetime import datetime, timedelta


# 🔐 Token de autenticação
TOKEN = "MEU TOKEN AQUI" # Substitua pelo seu token real
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

ARQUIVO_HISTORICO = "Historico_Status.xlsx"
COLUNA_DATA = "DATA STATUS"

# 🔍 Última data registrada
def ultima_data(arquivo, coluna_data):
    try:
        df = pd.read_excel(arquivo)
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        return df[coluna_data].max()
    except Exception:
        return datetime(2024, 1, 1, 0, 0, 0)

# 📦 Buscar dados novos via API
def buscar_dados(endpoint, data_inicio, data_fim, limit=500):
    todos = []
    offset = 0

    while True:
        url = (
            f"{endpoint}"
            f"&p_limit={limit}&p_offset={offset}"
            f"&p_filter_date_start={data_inicio.strftime('%Y-%m-%d%%20%H%%3A%M%%3A%S')}"
            f"&p_filter_date_end={data_fim.strftime('%Y-%m-%d%%20%H%%3A%M%%3A%S')}"
        )
        try:
            r = requests.get(url, headers=HEADERS)
            r.raise_for_status()
            dados = r.json()
        except Exception as e:
            print(f"❌ Erro ao buscar dados: {e}")
            break

        if not dados:
            break

        todos.extend(dados)
        offset += limit

        if len(dados) < limit:
            break

    return todos

# 🔄 Transformar dados
def transformar_historico(raw_data):
    linhas = []

    for venda in raw_data:
        id_venda = venda.get("id_sale")
        id_loja = venda.get("id_store")
        histories = venda.get("histories")

        if isinstance(histories, list):
            for h in histories:
                linha = {
                    "MÊS REFERÊNCIA": pd.to_datetime(h.get("created_at")).strftime('%Y-%m'),
                    "ID VENDA": id_venda,
                    "ID LOJA": id_loja,
                    "STATUS": h.get("desc_store_sale_status"),
                    "DATA STATUS": h.get("created_at"),
                    "DURAÇÃO (segundos)": h.get("duration_time_seconds"),
                    "ORDEM STATUS": h.get("order"),
                    "ID HISTÓRICO": h.get("id_sale_status_history"),
                    "MOTIVO CANCELAMENTO": h.get("desc_cancellation_reason"),
                    "USUÁRIO": h.get("user", {}).get("full_name"),
                    "EMAIL USUÁRIO": h.get("user", {}).get("email"),
                    "AUTORIZADO POR": (h.get("authorized_by") or {}).get("full_name"),
                    "EMAIL AUTORIZADOR": (h.get("authorized_by") or {}).get("email")
                }
                linhas.append(linha)

    return pd.DataFrame(linhas)

# 🔄 Atualização incremental
def atualizar_historico():
    print("🔄 Atualizando Histórico de Status...")
    data_inicio = ultima_data(ARQUIVO_HISTORICO, COLUNA_DATA) + timedelta(seconds=1)
    data_fim = datetime.now()

    endpoint = (
        "https://data.exemplo.io/v1/historico?" # Modifique aqui para o endpoint correto
        "p_date_column_filter=shift_date"
    )

    raw_data = buscar_dados(endpoint, data_inicio, data_fim)
    if not raw_data:
        print("✅ Nenhum dado novo encontrado.")
        return

    df_novo = transformar_historico(raw_data)
    df_existente = pd.read_excel(ARQUIVO_HISTORICO)
    df_final = pd.concat([df_existente, df_novo], ignore_index=True)
    df_final.drop_duplicates(subset="ID HISTÓRICO", inplace=True)
    df_final.to_excel(ARQUIVO_HISTORICO, index=False)
    print(f"✅ {len(df_novo)} novos registros adicionados a {ARQUIVO_HISTORICO}")

# 🔁 Executar se chamado diretamente
if __name__ == "__main__":
    atualizar_historico()