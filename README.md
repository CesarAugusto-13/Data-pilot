# DataPilot

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/) [![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/) [![Plotly](https://img.shields.io/badge/Plotly-Visualiza%C3%A7%C3%A3o-3F4F75?logo=plotly&logoColor=white)](https://plotly.com/) [![OpenRouter](https://img.shields.io/badge/OpenRouter-LLM-6E56CF)](https://openrouter.ai/)

Painel interativo de vendas construído com **Streamlit** e **Plotly**, integrado a um assistente de perguntas sobre os dados via **OpenRouter** (`ask_openrouter`).

---

## Sumário

* [Sobre o projeto e origem dos dados](#sobre-o-projeto-e-origem-dos-dados)
* [Estrutura do projeto](#estrutura-do-projeto)
* [Instalação e configuração do `.env`](#instala%C3%A7%C3%A3o-e-configura%C3%A7%C3%A3o-do-env)
* [Passo a passo para execução](#passo-a-passo-para-execu%C3%A7%C3%A3o)
* [Ferramentas do modelo e melhoria escolhida](#ferramentas-do-modelo-e-melhoria-escolhida)

---

## Sobre o projeto e origem dos dados

O **DataPilot** consolida indicadores de vendas em um único painel interativo, permitindo análise rápida por categoria e período, além de consultas em linguagem natural.

### Principais funcionalidades

* **Indicadores consolidados:** receita total (`receita_total`), total de pedidos (`total_pedidos`) e ticket médio (`ticket_medio`).
* **Filtro dinâmico:** seleção múltipla de categorias via `st.pills` na barra lateral.
* **Visualizações interativas:**
  * Gráfico de linha com área preenchida para **receita por mês** (`receita_por_mes`).
  * Gráfico de barras horizontais com o **Top 5 cidades que mais vendem** (`top_cidades_vendas`), reagindo automaticamente ao filtro de categorias.
* **Conversa com os dados (`data_chat`):** interface de chat que envia perguntas ao modelo via `src.llm.ask_openrouter` juntamente com os dados carregados.

### Origem dos dados

Os dados são lidos localmente a partir do arquivo `data_processed/sales_clean.csv` (separador `;` e decimal `,`), com carregamento otimizado por cache (`@st.cache_data`).

---

## Estrutura do projeto

```text
.
├── data_processed/
│   └── sales_clean.csv
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── llm.py
│   └── metrics.py
├── .env
├── .gitignore
├── README.md
└── requirements.txt
```

---

## Instalação e configuração do `.env`

### 1. Clonar o repositório

```bash
git clone <URL_DO_SEU_REPOSITORIO_PUBLICO>
cd <PASTA_DO_PROJETO>
```

### 2. Criar e ativar um ambiente virtual (recomendado)

```bash
python -m venv .venv
```

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar o arquivo `.env`

Crie um arquivo `.env` na raiz do projeto com as variáveis necessárias:

| Variável | Obrigatória | Descrição |
| :--- | :---: | :--- |
| `OPENROUTER_API_KEY` | Sim | Chave de API para autenticação no OpenRouter. |
| `OPENROUTER_MODEL` | Não | Modelo utilizado (ex.: `openrouter/auto`), conforme `src/llm.py`. |

Exemplo de `.env`:

```env
OPENROUTER_API_KEY=sua_chave_aqui
# OPENROUTER_MODEL=openrouter/auto
```

> \[!IMPORTANT\] Certifique-se de que o arquivo `.env` está listado no seu `.gitignore` para nunca expor sua chave de API no repositório público.

---

## Passo a passo para execução

1. **Verifique os arquivos necessários:**

   * Confirme que `data_processed/sales_clean.csv` existe e contém as colunas esperadas (`categoria`, `mes`, `receita`/valor e uma coluna de cidade como `cidade`).
   * Confirme que existe `src/__init__.py` (pode ser vazio) para que o pacote `src` seja reconhecido corretamente.

2. **Abra o terminal na raiz do projeto** (diretório onde ficam `src/` e `data_processed/`).

3. **Inicie a aplicação Streamlit:**

   ```bash
   python -m streamlit run src/app.py
   ```

4. **Acesse no navegador:**

   * O endereço local será exibido no terminal (por padrão, `http://localhost:8501`).

5. **Interaja com o painel:**

   * Use **Controle** na barra lateral para filtrar por uma ou mais categorias e atualizar os indicadores, o gráfico mensal e o ranking **Top 5 cidades que mais vendem**.
   * Utilize a seção de chat (`data_chat`), quando habilitada em `main()`, para fazer perguntas sobre os dados.

6. **Encerre o servidor:**

   * Pressione `Ctrl + C` no terminal.

---

## Ferramentas do modelo e melhoria escolhida

### Ferramentas que o modelo pode chamar

No fluxo atual de `src/app.py`, a interface de chat chama diretamente a função:

```python
ask_openrouter(question, load_data())
```

definida em `src/llm.py`, enviando a pergunta do usuário junto com os dados carregados para gerar a resposta.

> \[!NOTE\] Caso você tenha declarado ferramentas (*function calling* / *tools*) específicas dentro de `src/llm.py`, adicione nesta seção os nomes e parâmetros correspondentes.

### Melhoria escolhida

* **Ranking Top 5 cidades que mais vendem (`top_cidades_vendas`):** inclusão de um gráfico de barras horizontais integrado ao filtro de categorias da barra lateral.
* **Correção de execução no `src/app.py`:** remoção do bloco de auto-recarga (`importlib.reload`) no final do arquivo que causava erro de importação circular e duplicação de chave (`key="categories"`).
