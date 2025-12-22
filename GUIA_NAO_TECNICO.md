# 📱 Guia Completo para Usuários Não-Técnicos
## AgriMacro Daily Premium Engine + Website

Olá Felipe! Este guia foi criado especialmente para você usar o sistema **sem precisar ser programador**. Você pode seguir tudo pelo seu celular ou computador.

---

## ⚠️ SEGURANÇA: Suas Chaves de API

**IMPORTANTE:** Nunca compartilhe suas chaves de API com ninguém, nem comigo, nem com o ChatGPT.

O sistema funciona assim:
- ✅ **Você controla** as chaves de API (FRED, USDA, CFTC, NOAA)
- ✅ **Você configura** em um local privado (seu servidor ou GitHub)
- ✅ **Ninguém** tem acesso às suas credenciais
- ✅ **O website** apenas consome os dados já processados

---

## 🚀 OPÇÃO 1: Usar GitHub (Recomendado - Automático)

### Passo 1: Criar Conta no GitHub
1. Acesse **github.com**
2. Clique em "Sign up" (canto superior direito)
3. Preencha seu email, crie uma senha e um nome de usuário
4. Confirme seu email

### Passo 2: Fazer Upload do Código
1. No GitHub, clique em "+" (canto superior direito) → "New repository"
2. Nome do repositório: `agrimacro-engine`
3. Descrição: "AgriMacro Daily Premium Engine"
4. Selecione "Public" (para que o website possa acessar)
5. Clique em "Create repository"
6. Siga as instruções para fazer upload dos arquivos (ou use o botão "Upload files")

### Passo 3: Configurar Chaves de API (Privado)
1. No seu repositório, vá em **Settings** (engrenagem)
2. Clique em **Secrets and variables** → **Actions**
3. Clique em **New repository secret**
4. Adicione cada chave:
   - Nome: `FRED_API_KEY` | Valor: sua chave FRED
   - Nome: `USDA_QUICKSTATS_KEY` | Valor: sua chave USDA
   - Nome: `USDA_MMN_KEY` | Valor: sua chave USDA MMN
   - Nome: `CFTC_SOCRATA_APP_TOKEN` | Valor: seu token CFTC
   - Nome: `NOAA_TOKEN` | Valor: seu token NOAA

**Ninguém consegue ver essas chaves** - ficam privadas no GitHub!

### Passo 4: Ativar Automação
1. Vá em **Actions** (abas no topo)
2. Clique em **I understand my workflows, go ahead and enable them**
3. Pronto! O relatório vai gerar **automaticamente todo dia às 10 AM EST**

### Passo 5: Ver os Relatórios Gerados
1. Vá em **Code** (aba principal)
2. Abra a pasta `output` → `YYYY-MM-DD`
3. Clique em `report_pt.md` para ver o relatório em Português

---

## 🚀 OPÇÃO 2: Usar Render.com (Simples, Gratuito)

### Passo 1: Criar Conta
1. Acesse **render.com**
2. Clique em "Sign up"
3. Use sua conta do GitHub para fazer login rápido

### Passo 2: Conectar Repositório
1. Clique em **New +** → **Web Service**
2. Selecione seu repositório `agrimacro-engine`
3. Nome: `agrimacro-engine`
4. Ambiente: **Python 3**
5. Build command: `pip install -r requirements.txt`
6. Start command: `python agrimacro_cli.py run`

### Passo 3: Adicionar Variáveis de Ambiente
1. Scroll down até **Environment**
2. Clique em **Add Environment Variable**
3. Adicione cada chave (mesmas do GitHub):
   - `FRED_API_KEY`
   - `USDA_QUICKSTATS_KEY`
   - etc.

### Passo 4: Deploy
1. Clique em **Create Web Service**
2. Aguarde o deploy completar (2-3 minutos)
3. Pronto! Seu motor está rodando na nuvem

---

## 🌐 WEBSITE: Acessar o Dashboard

### Onde Está o Website?
- **URL:** https://agrimacro-web-report.manus.space (ou similar)
- **Funcionalidades:**
  - 📊 Market Snapshot (tabela com todas as commodities)
  - 📈 Gráficos de análise individual
  - 📝 Comentário de mercado
  - 🎓 Biblioteca de vídeo-aulas

### Como Usar o Website
1. Acesse a URL do website
2. Veja o **Market Snapshot** com os preços atuais
3. Clique em **"Vídeo-Aulas"** para assistir tutoriais
4. Compartilhe o link com seus clientes/seguidores

---

## 📚 PÁGINA DE VÍDEO-AULAS (Estratégia Educacional)

### O que Tem Lá?
- ✅ Introdução ao mercado de commodities
- ✅ Como interpretar o relatório AgriMacro
- ✅ Análise técnica em futuros agrícolas
- ✅ Estratégias de trading com spreads
- ✅ Análise de posicionamento (COT)
- ✅ Impacto macroeconômico
- ✅ Gestão de risco para produtores
- ✅ Trading de opções

### Como Adicionar Seus Próprios Vídeos
1. Crie uma conta no YouTube
2. Faça upload de seus vídeos lá
3. Copie o ID do vídeo (parte após `v=` na URL)
4. Envie para mim, e adiciono à biblioteca

**Exemplo:**
- URL: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`
- ID: `dQw4w9WgXcQ`

---

## 🔄 FLUXO COMPLETO (Dia a Dia)

### Manhã (10 AM EST)
1. ✅ GitHub Actions executa automaticamente
2. ✅ Motor coleta dados de CME, FRED, CFTC, USDA, NOAA
3. ✅ Gera relatório em Markdown (Português e Inglês)
4. ✅ Salva dados em JSON

### Tarde
1. 📱 Você acessa o website
2. 📊 Vê o Market Snapshot atualizado
3. 📝 Lê a análise de mercado
4. 🎓 Compartilha vídeo-aulas com seguidores

### Noite
1. 📺 Cria vídeo no YouTube (opcional)
2. 🔗 Adiciona à biblioteca de vídeo-aulas
3. 📢 Promove para sua audiência

---

## ❓ PERGUNTAS FREQUENTES

### P: Preciso pagar por algo?
**R:** Não! GitHub, Render e o website são gratuitos. Você só paga se quiser domínio personalizado.

### P: E se eu quiser um domínio próprio (ex: agrimacro.com.br)?
**R:** Custa ~$12/ano. Você compra em GoDaddy ou Namecheap e aponta para o website.

### P: Como faço para atualizar o código?
**R:** Faça upload dos arquivos novamente no GitHub. O sistema atualiza automaticamente.

### P: Posso usar do celular?
**R:** Sim! GitHub, Render e o website funcionam perfeitamente no celular.

### P: O que fazer se o relatório não gerar?
**R:** 
1. Verifique se as chaves de API estão corretas
2. Vá em GitHub → Actions → veja o log de erro
3. Procure a mensagem de erro e corrija

### P: Posso compartilhar o website com clientes?
**R:** Sim! Envie o link. Eles podem acessar gratuitamente e ver os relatórios.

---

## 🆘 SUPORTE

Se tiver dúvidas:
1. Releia este guia (responde 90% das perguntas)
2. Procure a seção relevante
3. Teste passo-a-passo

**Você consegue!** 💪

---

## 📋 CHECKLIST DE SETUP

- [ ] Criei conta no GitHub
- [ ] Fiz upload do código `agrimacro_engine`
- [ ] Adicionei as 5 chaves de API nos Secrets
- [ ] Ativei o GitHub Actions
- [ ] Acessei o website
- [ ] Vi o Market Snapshot
- [ ] Cliquei em "Vídeo-Aulas"
- [ ] Compartilhei o link com alguém

**Quando tudo estiver marcado, você está pronto!** ✅

---

**Criado com ❤️ para Felipe**
**AgriMacro Daily Premium Engine v1.0**
