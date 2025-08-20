import pandas as pd
import requests
from datetime import datetime, timedelta

# 🔐 Token de autenticação
TOKEN = "MEU TOKEN AQUI" # Substitua pelo seu token real
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# 📁 Arquivos existentes
ARQUIVO_VENDAS = "Vendas.xlsx"
COLUNA_DATA = "DATA DA VENDA"

# 🔍 Buscar última data registrada
def ultima_data(arquivo, coluna_data):
    try:
        df = pd.read_excel(arquivo)
        df[coluna_data] = pd.to_datetime(df[coluna_data])
        return df[coluna_data].max()
    except Exception:
        return datetime(2021, 1, 1, 20, 0, 0)

# 📦 Buscar dados novos via API
def buscar_dados(endpoint, data_inicio, data_fim, limit=1000):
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

    return pd.json_normalize(todos, sep="_") if todos else pd.DataFrame()

# 🔧 Transformar dados
def transformar_vendas(df):
    colunas_vendas = {
        "id_sale": "ID_VENDA",
        "partner_sale_cod_sale2": "PEDIDO",
        "created_at": "DATA DA VENDA",
        "customer_name": "CLIENTE",
        "payments": "PAGAMENTO",
        "store_shift_desc_store_shift": "TURNO",
        "total_amount_items": "ITENS",
        "delivery_delivery_fee": "ENTREGA",
        "total_increase": "ACRÉSCIMO",
        "total_discount": "DESCONTO",  
        "total_amount": "TOTAL"
    }

    mapa_pagamento = {
        "PIX_ENTREGA": "Pix na Entrega",
        "PIX": "Pix",
        "DINHEIRO": "Dinheiro",
        "DEBITO": "Débito",
        "CREDITO": "Crédito",
        "VALE": "Vale",
        "FIADO": "Fiado",
        "PAGO_ONLINE": "Pago Online",
        "PAGO_ONLINE_PIX": "Pago Online via Pix",
        "NAO_CADASTRADO": "Pagamento não cadastrado",
        "VOUCHER_DESC": "Voucher Parceiro Desconto",
        "VOUCHER_ENTREGA": "Voucher Parceiro Entrega"
    }

    df_final = df[list(colunas_vendas.keys())].rename(columns=colunas_vendas)

    def extrair_tipos_pagamento(lista):
        if isinstance(lista, list):
            tipos = []
            for pagamento in lista:
                if isinstance(pagamento, dict):
                    tipo = pagamento.get("desc_store_payment_type")
                    if tipo:
                        tipos.append(tipo)
            return " + ".join(tipos) if tipos else None
        return None

    df_final["PAGAMENTO"] = df_final["PAGAMENTO"].apply(extrair_tipos_pagamento)

    df_final["PAGAMENTO"] = df_final["PAGAMENTO"].apply(
        lambda x: " + ".join(mapa_pagamento.get(t, t) for t in x.split(" + ")) if isinstance(x, str) else x
    )

    return df_final

# 🔄 Atualização incremental com proteção contra duplicatas
def atualizar_vendas():
    print("🔄 Atualizando Vendas...")
    data_inicio = ultima_data(ARQUIVO_VENDAS, COLUNA_DATA) + timedelta(seconds=1)
    data_fim = datetime.now()

    endpoint = (
        "https://data.exemplo.io/v1/vendas?" # Modifique aqui para o endpoint correto
        "p_date_column_filter=shift_date"
    )

    novos_dados = buscar_dados(endpoint, data_inicio, data_fim)
    if novos_dados.empty:
        print("✅ Nenhum dado novo encontrado.")
        return

    df_novo = transformar_vendas(novos_dados)
    df_existente = pd.read_excel(ARQUIVO_VENDAS)

    # Concatenar e remover duplicatas
    df_final = pd.concat([df_existente, df_novo], ignore_index=True)
    duplicadas = df_final[df_final.duplicated(subset="ID_VENDA", keep=False)]

    if not duplicadas.empty:
        print(f"⚠️ {len(duplicadas)} vendas duplicadas detectadas:")
        print(duplicadas["ID_VENDA"].unique().tolist())

    df_final.drop_duplicates(subset="ID_VENDA", keep="last", inplace=True)
    df_final.to_excel(ARQUIVO_VENDAS, index=False)
    print(f"✅ {len(df_novo)} novos registros adicionados a {ARQUIVO_VENDAS}")

# 🔁 Executar se chamado diretamente
if __name__ == "__main__":
    atualizar_vendas()