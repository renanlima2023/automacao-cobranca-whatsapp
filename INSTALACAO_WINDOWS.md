# 🪟 Guia de Instalação — Windows

Siga esse guia para ter o sistema rodando no seu computador em menos de 10 minutos.

---

## ✅ Pré-requisitos

- Windows 10 ou 11
- Python 3.10 ou superior instalado
  → Baixe em: https://www.python.org/downloads/
  → **IMPORTANTE:** na instalação, marque a opção "Add Python to PATH"
- Google Chrome instalado (necessário para o envio via WhatsApp Web)

---

## 📦 Passo 1 — Baixar o projeto

Baixe a pasta do projeto e salve em um lugar fácil de achar, por exemplo:

```
C:\projetos\cobranca_whatsapp\
```

---

## 📦 Passo 2 — Instalar as dependências

Abra o **Prompt de Comando** (CMD) ou **PowerShell** dentro da pasta do projeto e execute:

```bash
pip install -r requirements.txt
```

Se der erro de permissão, tente:

```bash
pip install -r requirements.txt --user
```

---

## 🗂️ Passo 3 — Gerar a planilha de teste

```bash
python gerar_dados.py
```

Isso cria o arquivo `data\clientes.xlsx` com 20 clientes fictícios para testar.

---

## 🚀 Passo 4 — Rodar o app

```bash
streamlit run app.py
```

O navegador vai abrir automaticamente com o sistema. Se não abrir, acesse:
```
http://localhost:8501
```

---

## 📲 Passo 5 — Testar o envio real (para o seu próprio número)

1. Abra o app no navegador
2. Na barra lateral, selecione **"📲 Envio real (WhatsApp Web)"**
3. Abra https://web.whatsapp.com no Chrome e faça login com seu celular
4. Edite a planilha `data\clientes.xlsx` e troque o telefone de um cliente pelo seu número
5. Clique em **"Enviar mensagens agora"**

> O Chrome vai abrir automaticamente, acessar o WhatsApp Web e enviar a mensagem.

---

## ❓ Problemas comuns

| Problema | Solução |
|----------|---------|
| `ModuleNotFoundError: pywhatkit` | Execute `pip install pywhatkit` |
| Mensagem não foi enviada | Verifique se o WhatsApp Web está logado no Chrome |
| `streamlit` não reconhecido | Feche e abra o CMD novamente após instalar |
| Planilha com erro ao salvar | Feche o arquivo Excel antes de rodar o pipeline |
| Chrome não abre | Reinstale o Chrome ou instale a extensão correta do driver |

---

## 📁 Estrutura final do projeto

```
cobranca_whatsapp/
├── app.py               ← Rodar isso para abrir o sistema
├── gerar_dados.py       ← Rodar isso para criar dados de teste
├── requirements.txt     ← Dependências
├── README.md            ← Documentação principal
├── INSTALACAO_WINDOWS.md
├── data/
│   └── clientes.xlsx    ← Planilha principal
├── src/
│   └── pipeline.py      ← Lógica de negócio
└── logs/
    └── execucoes.log    ← Histórico de envios
```
