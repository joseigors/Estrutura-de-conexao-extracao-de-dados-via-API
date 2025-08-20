import requests
import pandas as pd

# 🔐 Token de autenticação
TOKEN = "MEU TOKEN AQUI" # Substitua pelo seu token real
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

# 📦 Função para buscar todas as páginas de um endpoint
def fetch_all_pages(base_url, limit=1000):
    all_data = []
    offset = 0

    while True:
        url = f"{base_url}&p_limit={limit}&p_offset={offset}"
        response = requests.get(url, headers=HEADERS)

        if response.status_code != 200:
            print(f"❌ Erro {response.status_code} ao acessar {url}")
            break

        data = response.json()
        if not data:
            break

        all_data.extend(data)
        print(f"✅ Página {offset // limit + 1} carregada ({len(data)} registros)")

        if len(data) < limit:
            break

        offset += limit

    return pd.json_normalize(all_data, sep="_") if all_data else pd.DataFrame()

# ==========================
# 1️⃣ VENDAS
# ==========================
url_vendas_base = (
    "https://data.exemplo.io/v1/vendas?"
    "p_date_column_filter=shift_date"
    "&p_filter_date_start=2021-01-01%2020%3A00%3A00"
    "&p_filter_date_end=2025-08-14%2022%3A00%3A00"
)
df_vendas = fetch_all_pages(url_vendas_base, limit=1000)

# Mapeamento de pagamentos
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

df_vendas_final = df_vendas[list(colunas_vendas.keys())].rename(columns=colunas_vendas)

# 🔹 Extrair somente o desc_store_payment_type de cada pagamento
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

df_vendas_final["PAGAMENTO"] = df_vendas_final["PAGAMENTO"].apply(extrair_tipos_pagamento)

# 🔹 Aplicar mapeamento e manter original se não existir no mapa
df_vendas_final["PAGAMENTO"] = df_vendas_final["PAGAMENTO"].apply(
    lambda x: " + ".join(mapa_pagamento.get(t, t) for t in x.split(" + ")) if isinstance(x, str) else x
)

df_vendas_final.to_excel("Vendas.xlsx", index=False)
print("✅ Arquivos gerados: Vendas.xlsx")
