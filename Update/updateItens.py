import requests
import pandas as pd
from datetime import datetime, timedelta

# 🔐 Token de autenticação
TOKEN = "MEU TOKEN AQUI" # Substitua pelo seu token real
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

ARQUIVO_ITENS = "Itens.xlsx"
COLUNA_DATA = "DATA CRIAÇÃO"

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
def extrair_escolhas(lista):
    if isinstance(lista, list):
        return " + ".join([c.get("desc_sale_item_choice", "") for c in lista if c.get("desc_sale_item_choice")])
    return None

def extrair_valor_adicional(lista):
    if isinstance(lista, list):
        return " + ".join([str(c.get("aditional_price", 0)) for c in lista if c.get("aditional_price")])
    return None

def transformar_itens(raw_data):
    linhas = []

    for venda in raw_data:
        id_venda = venda.get("id_sale")
        items = venda.get("items")

        if isinstance(items, list):
            for item in items:
                linha = {
                    "MÊS REFERÊNCIA": pd.to_datetime(item.get("created_at")).strftime('%Y-%m'),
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

    return pd.DataFrame(linhas)

# 🔄 Atualização incremental
def atualizar_itens():
    print("🔄 Atualizando Itens...")
    data_inicio = ultima_data(ARQUIVO_ITENS, COLUNA_DATA) + timedelta(seconds=1)
    data_fim = datetime.now()

    endpoint = (
        "https://data.exemplo.io/v1/items?" # Modifique aqui para o endpoint correto
        "p_date_column_filter=shift_date"
    )

    raw_data = buscar_dados(endpoint, data_inicio, data_fim)
    if not raw_data:
        print("✅ Nenhum dado novo encontrado.")
        return

    df_novo = transformar_itens(raw_data)
    df_existente = pd.read_excel(ARQUIVO_ITENS)
    df_final = pd.concat([df_existente, df_novo], ignore_index=True)
    df_final.drop_duplicates(subset="ID ITEM VENDA", inplace=True)
    df_final.to_excel(ARQUIVO_ITENS, index=False)
    print(f"✅ {len(df_novo)} novos registros adicionados a {ARQUIVO_ITENS}")

# 🔁 Executar se chamado diretamente
if __name__ == "__main__":
    atualizar_itens()
