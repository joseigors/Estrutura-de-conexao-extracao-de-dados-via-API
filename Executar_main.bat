@echo off
REM Navega até o diretório do projeto
cd "CAMINHO_DO_PROJETO"

REM Ativa o ambiente virtual
call env\Scripts\activate.bat

REM Executa o script principal e salva o log
python nome_do_script.py >> log_execucao.txt 2>&1

REM Mantém a janela aberta após execução
pause
