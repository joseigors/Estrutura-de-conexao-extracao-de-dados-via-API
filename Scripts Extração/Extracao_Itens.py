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

# 🔄 Extrair escolhas como texto
def extrair_escolhas(lista):
    if isinstance(lista, list):
        return " + ".join([c.get("desc_sale_item_choice", "") for c in lista if c.get("desc_sale_item_choice")])
    return None

# Extrair valor adicional no item
def extrair_valor_adicional(lista):
    if isinstance(lista, list):
        return " + ".join([str(c.get("aditional_price", 0)) for c in lista if c.get("aditional_price")])
    return None

# 📆 Função para gerar intervalo mensal
def gerar_intervalos_mensais(data_inicio, data_fim):
    atual = data_inicio.replace(day=1)
    while atual < data_fim:
        proximo = (atual + timedelta(days=32)).replace(day=1)
        yield atual, min(proximo - timedelta(seconds=1), data_fim)
        atual = proximo

# 📁 Loop por mês e concatenação dos dados
data_inicio = datetime(2024, 1, 1, 0, 0, 0)
data_fim = datetime(2025, 8, 18, 23, 59, 59)

df_total = pd.DataFrame()

for inicio, fim in gerar_intervalos_mensais(data_inicio, data_fim):
    inicio_str = inicio.strftime("%Y-%m-%d%%20%H%%3A%M%%3A%S")
    fim_str = fim.strftime("%Y-%m-%d%%20%H%%3A%M%%3A%S")

    url_base = (
        f"https://data.exemplo.io/v1/items?"
        f"p_date_column_filter=shift_date"
        f"&p_filter_date_start={inicio_str}"
        f"&p_filter_date_end={fim_str}"
    )

    raw_data = fetch_all_pages(url_base, limit=500)
    linhas = []

    for venda in raw_data:
        id_venda = venda.get("id_sale")
        items = venda.get("items")

        if isinstance(items, list):
            for item in items:
                linha = {
                    "MÊS REFERÊNCIA": inicio.strftime('%Y-%m'),
                    "ID VENDA": id_venda,
                    "ID ITEM VENDA": item.get("id_sale_item"),
                    "DESCRIÇÃO ITEM": item.get("desc_sale_item"),
                    "QUANTIDADE": item.get("quantity"),
                    "PREÇO UNITÁRIO": item.get("unit_price"),
                    "STATUS": item.get("status"),
                    "OBSERVAÇÕES": item.get("notes"),
                    "DATA CRIAÇÃO": item.get("created_at"),
                    "DATA ATUALIZAÇÃO": item.get("updated_at"),
                    "DATA FINALIZAÇÃO": item.get("done_at"),
                    "ITEM EXCLUÍDO": item.get("deleted"),
                    "DATA EXCLUSÃO": item.get("deleted_at"),
                    "EXCLUÍDO POR": item.get("deleted_by"),
                    "AUTORIZADO POR": item.get("delete_authorized_by"),
                    "CRIADO POR": item.get("created_by"),
                    "ID ITEM LOJA": item.get("id_store_item"),
                    "ID VARIAÇÃO": item.get("id_store_variation"),
                    "ID GARÇOM": item.get("id_store_waiter"),
                    "ID VENDA ORIGEM": item.get("id_sale_from"),
                    "ID VENDA DESTINO": item.get("id_sale_to"),
                    "SEQUÊNCIA GRUPO": item.get("group_sequence"),
                    "MOTIVO CANCELAMENTO": item.get("id_store_cancellation_reason"),
                    "CÓDIGO INTEGRAÇÃO": item.get("integration_code"),
                    "ESCOLHAS / SABORES": extrair_escolhas(item.get("choices", [])),
                    "VALOR ADICIONAL": extrair_valor_adicional(item.get("choices", []))
                }
                linhas.append(linha)

    df_mensal = pd.DataFrame(linhas)
    df_total = pd.concat([df_total, df_mensal], ignore_index=True)
    print(f"📥 Dados de {inicio.strftime('%Y-%m')} adicionados ({len(df_mensal)} registros)")

# 💾 Salvar tudo em um único Excel
df_total.to_excel("Itens.xlsx", index=False)
print("✅ Arquivo final gerado: Itens.xlsx")