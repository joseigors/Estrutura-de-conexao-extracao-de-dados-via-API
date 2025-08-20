# 📡 Estrutura de Conexão com API Simples

Este projeto oferece uma base modular e reutilizável para realizar extrações de dados via API REST, com foco em organização, escalabilidade e automação.

## 🚀 Funcionalidades

- Extração completa de dados com paginação
- Atualização incremental baseada em data
- Transformação e limpeza dos dados
- Exportação para arquivos `.xlsx`
- Integração com agendadores de tarefas para automação (Opicional)

## 📁 Estrutura dos scripts

- `main.py` — Orquestra a execução dos módulos de extração e atualização
- `updatevendas.py` — Atualiza dados de vendas incrementando ao histórico
- `updateitens.py` — Atualiza itens vendidos com base em data de criação
- `updatehistorico.py` — Atualiza o histórico de status das vendas
- `config.py` *(opcional)* — Centraliza token e cabeçalhos de autenticação

## Automação
- Para agendar a execução automática:
- Crie um arquivo .bat que ativa o ambiente e executa main.py
- Use o Agendador de Tarefas do sistema para definir horários de execução

## 🧪 Requisitos

- Python 3.10+
- Bibliotecas necessárias listadas em `requirements.txt`

Instale com:

```bash
pip install -r requirements.txt
