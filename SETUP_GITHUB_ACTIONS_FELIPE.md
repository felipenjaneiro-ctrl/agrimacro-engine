# 🚀 Setup GitHub Actions - Guia Personalizado para Felipe

**Usuário GitHub:** `felipenjaneiro-ctrl`  
**Opção:** GitHub Actions (Automático - Roda todo dia às 10 AM EST)

---

## ✅ Passo 1: Criar Repositório no GitHub

### No seu celular ou computador:

1. Acesse **github.com** (faça login se necessário)
2. Clique no **+** (canto superior direito) → **New repository**
3. Preencha assim:
   - **Repository name:** `agrimacro-engine`
   - **Description:** `AgriMacro Daily Premium Engine - Relatório Diário de Commodities`
   - **Visibility:** Selecione **Public** (importante para o website acessar os dados)
   - **Initialize this repository with:** Deixe desmarcado
4. Clique em **Create repository**

Pronto! Você agora tem um repositório vazio.

---

## ✅ Passo 2: Fazer Upload dos Arquivos

### Opção A: Pelo Navegador (Mais Fácil)

1. No seu repositório `agrimacro-engine`, clique em **Add file** → **Upload files**
2. Arraste e solte (ou clique para selecionar) **TODOS** os arquivos da pasta `agrimacro_engine`:
   - `.github/workflows/daily_report.yml`
   - `src/` (pasta inteira com todos os arquivos)
   - `requirements.txt`
   - `agrimacro_cli.py`
   - `README.md`
   - `.env.example`

3. Na mensagem de commit, escreva: `Initial commit: AgriMacro Engine`
4. Clique em **Commit changes**

**Resultado esperado:** Você verá a estrutura de pastas no GitHub.

### Opção B: Pelo Git (Se souber usar)

```bash
cd agrimacro_engine
git init
git add .
git commit -m "Initial commit: AgriMacro Engine"
git branch -M main
git remote add origin https://github.com/felipenjaneiro-ctrl/agrimacro-engine.git
git push -u origin main
```

---

## ✅ Passo 3: Adicionar Suas Chaves de API (PRIVADO)

**IMPORTANTE:** Ninguém consegue ver essas chaves. Ficam 100% privadas no GitHub!

### Passo a Passo:

1. No seu repositório, vá em **Settings** (engrenagem, canto superior direito)
2. No menu esquerdo, clique em **Secrets and variables** → **Actions**
3. Clique em **New repository secret**

### Adicione CADA chave assim:

#### Secret 1: FRED API Key
- **Name:** `FRED_API_KEY`
- **Secret:** Cole sua chave FRED aqui
- Clique em **Add secret**

#### Secret 2: USDA QuickStats Key
- **Name:** `USDA_QUICKSTATS_KEY`
- **Secret:** Cole sua chave USDA QuickStats aqui
- Clique em **Add secret**

#### Secret 3: USDA MMN Key
- **Name:** `USDA_MMN_KEY`
- **Secret:** Cole sua chave USDA MMN aqui
- Clique em **Add secret**

#### Secret 4: CFTC Socrata Token
- **Name:** `CFTC_SOCRATA_APP_TOKEN`
- **Secret:** Cole seu token CFTC Socrata aqui
- Clique em **Add secret**

#### Secret 5: NOAA Token
- **Name:** `NOAA_TOKEN`
- **Secret:** Cole seu token NOAA aqui
- Clique em **Add secret**

**Resultado esperado:** Você verá 5 secrets listados (sem mostrar os valores).

---

## ✅ Passo 4: Ativar GitHub Actions

1. No seu repositório, vá em **Actions** (abas no topo)
2. Você verá uma mensagem: *"Workflows aren't being run on this repository"*
3. Clique em **I understand my workflows, go ahead and enable them**

**Resultado esperado:** GitHub Actions está ativado!

---

## ✅ Passo 5: Testar o Workflow

### Opção A: Executar Manualmente (Recomendado)

1. Vá em **Actions** (abas no topo)
2. No menu esquerdo, clique em **Daily Report**
3. Clique em **Run workflow** → **Run workflow** (novamente)
4. Aguarde 2-3 minutos

Você verá um ícone amarelo (rodando) e depois verde (sucesso) ou vermelho (erro).

### Opção B: Esperar até Amanhã às 10 AM EST

O workflow roda automaticamente todo dia às 10 AM EST.

---

## ✅ Passo 6: Ver os Relatórios Gerados

1. No seu repositório, vá em **Code** (aba principal)
2. Abra a pasta `output`
3. Abra a pasta com a data (ex: `2025-12-21`)
4. Você verá:
   - `report_pt.md` - Relatório em Português
   - `report_en.md` - Relatório em Inglês
   - `full_data.json` - Dados brutos em JSON

### Para Ver o Relatório:
- Clique em `report_pt.md` para ler no GitHub (formatado)
- Ou clique em **Raw** para copiar o conteúdo

---

## ✅ Passo 7: Conectar Website aos Dados

Agora que os dados estão sendo gerados, o website pode consumir o arquivo `full_data.json`.

### Próximo passo:
- O website lerá automaticamente o `full_data.json` do seu repositório
- Os dados aparecerão no Market Snapshot
- Tudo atualiza todo dia às 10 AM EST

---

## 🆘 Solução de Problemas

### Problema: Workflow não roda
**Solução:**
1. Verifique se GitHub Actions está ativado (Passo 4)
2. Verifique se os 5 secrets foram adicionados corretamente
3. Clique em **Run workflow** manualmente

### Problema: Erro no workflow (ícone vermelho)
**Solução:**
1. Clique no workflow com erro
2. Clique em **Run workflow** → veja o log
3. Procure pela mensagem de erro (ex: "API key inválida")
4. Corrija o secret e tente novamente

### Problema: Arquivo `output/` não aparece
**Solução:**
1. Execute o workflow manualmente (Passo 5)
2. Aguarde 2-3 minutos
3. Atualize a página (F5)
4. A pasta `output` deve aparecer

### Problema: Dados antigos no website
**Solução:**
1. Limpe o cache do navegador (Ctrl+Shift+Delete)
2. Ou abra em modo anônimo (Ctrl+Shift+N)

---

## 📋 Checklist Final

- [ ] Criei repositório `agrimacro-engine`
- [ ] Fiz upload de todos os arquivos
- [ ] Adicionei 5 secrets (FRED, USDA QuickStats, USDA MMN, CFTC, NOAA)
- [ ] Ativei GitHub Actions
- [ ] Testei o workflow manualmente
- [ ] Vi o relatório em `output/YYYY-MM-DD/report_pt.md`
- [ ] Website está acessível

**Quando tudo estiver marcado, você está 100% pronto!** ✅

---

## 📞 Próximas Etapas

Depois de confirmar que tudo funciona:

1. **Adicionar seus vídeos:** Crie conteúdo no YouTube e compartilhe os IDs
2. **Integrar dados ao website:** O website lerá automaticamente o `full_data.json`
3. **Promover:** Compartilhe o link do website com seus clientes/seguidores

---

**Criado com ❤️ para Felipe**  
**Data:** 21 de Dezembro de 2025  
**Versão:** 1.0
