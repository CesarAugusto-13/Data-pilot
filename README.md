## DataPilot

Painel interativo de vendas construído com Streamlit e Plotly, integrado a um assistente de perguntas sobre os dados via OpenRouter (ask_openrouter).

O que o DataPilot faz e de onde vêm os dados

Indicadores consolidados: calcula e exibe receita total (receita_total), total de pedidos (total_pedidos) e ticket médio (ticket_medio) com base no recorte selecionado.

Filtro dinâmico: permite filtrar os dados por categoria através de st.pills na barra lateral.

Visualizações:

Gráfico de linha com área preenchida para receita por mês (receita_por_mes).

Gráfico de barras horizontais com o Top 5 cidades que mais vendem (top_cidades_vendas), reagindo automaticamente ao filtro de categorias.

Conversa com os dados (data_chat): interface de chat que envia perguntas ao modelo via src.llm.ask_openrouter juntamente com os dados carregados.

Origem dos dados: os dados são lidos localmente de data_processed/sales_clean.csv (separador ; e decimal ,), com cache via @st.cache_data.

Estrutura do projeto

.
├── data_processed/
│   └── sales_clean.csv
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── llm.py
│   └── metrics.py
├── .env
└── requirements.txt

Como instalar, configurar o .env e rodar o app

Clone o repositório e entre na pasta do projeto:

git clone <URL_DO_SEU_REPOSITORIO_PUBLICO>
cd <PASTA_DO_PROJETO>

Crie e ative um ambiente virtual (recomendado):

python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
source .venv/bin/activate

Instale as dependências:

pip install -r requirements.txt

Configure o arquivo .env:

Crie um arquivo .env na raiz do projeto com a chave e configurações esperadas por src/llm.py (lembre-se de adicionar .env ao .gitignore para não expor sua chave no GitHub):

OPENROUTER_API_KEY=sua_chave_aqui
# Opcional, conforme implementado em src/llm.py:
# OPENROUTER_MODEL=openrouter/auto

Execute o aplicativo:

python -m streamlit run src/app.py

Ferramentas que o modelo pode chamar e melhoria escolhida

Ferramentas que o modelo pode chamar: no fluxo atual de src/app.py, o chat chama a função ask_openrouter(question, load_data()) em src/llm.py, enviando os dados carregados para o modelo responder às perguntas sobre os indicadores. (Caso você tenha declarado funções/tools específicas de function calling dentro de src/llm.py, liste os nomes delas aqui.)

Melhoria escolhida: adição do gráfico de barras horizontais Top 5 cidades que mais vendem (top_cidades_vendas), respeitando o filtro de categorias selecionado pelo usuário. Além disso, foi corrigido o erro de importação circular e chave duplicada (key="categories") removendo o bloco de auto-recarga (importlib.reload) do final de src/app.py.
