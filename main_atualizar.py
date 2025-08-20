import Update.updateVendas as updateVendas, Update.updateItens as updateItens, Update.updateHistórico as updateHistórico

def main():
    print("🚀 Iniciando atualização incremental dos dados...\n")

    # 🔄 Atualizar vendas
    updateVendas.atualizar_vendas()
    updateItens.atualizar_itens()
    updateHistórico.atualizar_historico()


    print("\n✅ Processo concluído com sucesso.")

if __name__ == "__main__":
    main()
