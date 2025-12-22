# AgriMacro Daily Premium Engine

## Visão Geral do Projeto
O **AgriMacro Daily Premium Engine** é um sistema de automação desenvolvido para gerar um relatório diário abrangente sobre o mercado de commodities agrícolas, cash e contratos futuros, com foco em uma análise macroeconômica e fundamentalista.

Este projeto foi desenvolvido para **Felipe**, trader de opções de contratos futuros de commodities agrícolas e produtor rural, para automatizar a coleta de dados, a geração de análises e a preparação de conteúdo para distribuição em website, aplicativo móvel e vídeos diários.

---

## Estrutura do Projeto

```
agrimacro_engine/
├── .github/
│   └── workflows/
│       └── daily_report.yml  # GitHub Action para automação diária
├── src/
│   ├── data_sources/
│   │   ├── cftc_socrata.py   # Coleta de dados COT (CFTC)
│   │   ├── fred_api.py       # Coleta de dados Macro/FX (FRED)
│   │   ├── usda_noaa_api.py  # Coleta de dados USDA/NOAA (Placeholder)
│   │   └── yahoo_finance_api.py # Coleta de cotações de futuros (Yahoo Finance API)
│   ├── models/
│   │   └── data_models.py    # Modelos de dados Pydantic para auditoria
│   ├── report_logic/
│   │   └── report_generator.py # Lógica de cálculo e geração de relatório
│   └── utils/
│       ├── config.py         # Configuração e variáveis de ambiente
│       └── file_manager.py   # Gerenciamento de arquivos e diretórios
├── output/                 # Diretório para relatórios gerados (ex: 2025-12-21/report_pt.md)
├── agrimacro_cli.py        # Ponto de entrada da linha de comando
├── requirements.txt        # Dependências Python
└── README.md               # Este arquivo
```

## Configuração e Instalação

### 1. Pré-requisitos
*   Python 3.11+
*   `pip` (gerenciador de pacotes Python)

### 2. Instalação
```bash
# Navegue para o diretório do projeto
cd agrimacro_engine

# Crie e ative um ambiente virtual
python3.11 -m venv venv
source venv/bin/activate

# Instale as dependências
pip install -r requirements.txt
```

### 3. Variáveis de Ambiente
O sistema requer chaves de API para acessar as fontes de dados. Crie um arquivo `.env` na raiz do diretório `agrimacro_engine` ou exporte as variáveis de ambiente:

```bash
# Exemplo de .env
FRED_API_KEY="SUA_CHAVE_FRED"
USDA_QUICKSTATS_KEY="SUA_CHAVE_USDA"
USDA_MMN_KEY="SUA_CHAVE_USDA_MMN"
CFTC_SOCRATA_APP_TOKEN="SEU_TOKEN_SOCRATA"
NOAA_TOKEN="SEU_TOKEN_NOAA"
```
**Nota:** O módulo de cotações de futuros (`yahoo_finance_api.py`) utiliza o `data_api` interno do ambiente de execução e não requer uma chave de API externa.

## Uso

### Geração Manual do Relatório
Para gerar o relatório para a data atual (ou uma data específica):

```bash
# Para a data de hoje (padrão)
python agrimacro_cli.py run

# Para uma data específica (formato YYYY-MM-DD)
python agrimacro_cli.py run --date 2025-12-20
```

Os relatórios gerados (Markdown, HTML e JSON de dados brutos) serão salvos no diretório `output/YYYY-MM-DD/`.

### Automação com GitHub Actions
O arquivo `.github/workflows/daily_report.yml` configura a automação para rodar o motor diariamente às **10:00 AM EST**.

1.  Crie um repositório Git e faça o push do código.
2.  No seu repositório GitHub, vá em `Settings` -> `Secrets and variables` -> `Actions`.
3.  Adicione as chaves de API listadas acima como **Secrets** do repositório.
4.  O workflow irá rodar automaticamente e commitar os relatórios gerados de volta para o repositório, mantendo um histórico de relatórios diários.

---

## Próximos Passos (Implementação Web e Mídia)

O motor de dados está pronto para ser integrado com as plataformas de distribuição:

1.  **Website Estático (Fase 7):** O próximo passo será inicializar um projeto web estático (Vite + React + TypeScript + TailwindCSS) para consumir o arquivo `full_data.json` e apresentar os resultados de forma visual e interativa.
2.  **App Móvel e Vídeo (Fase 8):** Após o website, serão abordadas as estratégias para o aplicativo móvel e o sistema de geração de vídeos diários para o YouTube.
