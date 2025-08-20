import requests
import pandas as pd
from datetime import datetime, timedelta

# 🔐 Token de autenticação
TOKEN = "MEU TOKEN AQUI" # Substitua pelo seu token real
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# 📦 Função para buscar todas as páginas de um endpoint
def fetch_all_pages(base_url, limit=500):
    all_data = []
    offset = 0

    while True:
        url = f"{base_url}&p_limit={limit}&p_offset={offset}"
        try:
            response = requests.get(url, headers=HEADERS)
            response.raise_for_status()
        except requests.RequestException as e:
            print(f"❌ Erro na requisição: {e}")
            break

        data = response.json()
        if not data:
            break

        all_data.extend(data)
        print(f"✅ Página {offset // limit + 1} carregada ({len(data)} registros)")

        if len(data) < limit:
            break

        offset += limit

    return all_data

# 📆 Função para gerar intervalo mensal
def gerar_intervalos_mensais(data_inicio, data_fim):
    atual = data_inicio.replace(day=1)
    while atual < data_fim:
        proximo = (atual + timedelta(days=32)).replace(day=1)
        yield atual, min(proximo - timedelta(seconds=1), data_fim)
        atual = proximo

# 📁 Loop por mês e concatenação dos dados
data_inicio = datetime(2024, 1, 1)
data_fim = datetime(2025, 8, 18)

df_total = pd.DataFrame()

for inicio, fim in gerar_intervalos_mensais(data_inicio, data_fim):
    inicio_str = inicio.strftime("%Y-%m-%d%%20%H%%3A%M%%3A%S")
    fim_str = fim.strftime("%Y-%m-%d%%20%H%%3A%M%%3A%S")

    url_base = (
        f"https://data.exemplo.io/v1/historico?" # Modifique aqui para o endpoint correto
        f"p_date_column_filter=shift_date"
        f"&p_filter_date_start={inicio_str}"
        f"&p_filter_date_end={fim_str}"
    )

    raw_data = fetch_all_pages(url_base, limit=500)
    linhas = []

    for venda in raw_data:
        id_venda = venda.get("id_sale")
        id_loja = venda.get("id_store")
        histories = venda.get("histories")

        if isinstance(histories, list):
            for h in histories:
                linha = {
                    "MÊS REFERÊNCIA": inicio.strftime('%Y-%m'),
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

    df_mensal = pd.DataFrame(linhas)
    df_total = pd.concat([df_total, df_mensal], ignore_index=True)
    print(f"📥 Status de {inicio.strftime('%Y-%m')} adicionados ({len(df_mensal)} registros)")

# 💾 Salvar tudo em um único Excel
df_total.to_excel("Historico_Status.xlsx", index=False)
print("✅ Arquivo final gerado: Historico_Status.xlsx")