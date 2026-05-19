# 📲 Automação de Cobrança via WhatsApp

Pipeline Python para automatizar o envio de mensagens de cobrança personalizadas via WhatsApp, com controle de inadimplência em planilha Excel.

---

## 🎯 Problema de Negócio

Empresas de pequeno e médio porte perdem tempo e receita com processos manuais de cobrança. Identificar clientes em atraso, personalizar mensagens e atualizar o controle de status é repetitivo e propenso a erros humanos.

**Este projeto automatiza todo esse fluxo em um único comando.**

---

## ⚙️ O que o pipeline faz

```
Excel (clientes.xlsx)
        │
        ▼
  [ Leitura + Tipagem ]
        │
        ▼
  [ Filtro de Inadimplentes ]
  ├── 🔴 Críticos  → > 90 dias  → mensagem urgente
  ├── 🟡 Atenção   → 30–90 dias → mensagem de negociação
  └── 🟢 Recentes  → < 30 dias  → mensagem leve
        │
        ▼
  [ Geração de Mensagem Personalizada ]
        │
        ▼
  [ Envio via WhatsApp ]  ←── pywhatkit (ou simulação)
        │
        ▼
  [ Atualização de Status na Planilha ]
        │
        ▼
  [ Log de Execução ]
```

---

## 📁 Estrutura do Projeto

```
cobranca_whatsapp/
├── data/
│   └── clientes.xlsx       # Planilha principal (input + output)
├── src/
│   └── pipeline.py         # Pipeline principal
├── logs/
│   └── execucoes.log       # Histórico de execuções
├── gerar_dados.py          # Gerador de dados sintéticos para teste
├── requirements.txt        # Dependências
└── README.md
```

---

## 🚀 Como usar

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Gerar dados de teste

```bash
python gerar_dados.py
```

Isso cria o arquivo `data/clientes.xlsx` com 20 clientes fictícios distribuídos em diferentes faixas de atraso.

### 3. Rodar o pipeline (modo simulação)

```bash
python src/pipeline.py
```

Por padrão, o pipeline roda em **modo simulação** — nenhuma mensagem real é enviada. Tudo é registrado no log.

### 4. Ativar envio real (opcional)

No arquivo `src/pipeline.py`, altere a configuração:

```python
CONFIG = {
    "usar_pywhatkit": True,   # ← mude para True
    "hora_envio": 10,
    "minuto_envio": 30,
    ...
}
```

> ⚠️ O WhatsApp Web precisa estar aberto e logado no navegador.

---

## 📊 Planilha de Controle

A planilha `clientes.xlsx` possui duas abas:

| Aba | Descrição |
|-----|-----------|
| **Clientes** | Base de dados com status atualizado automaticamente |
| **Resumo** | Painel com KPIs calculados via fórmulas Excel |

### Campos da aba Clientes

| Campo | Descrição |
|-------|-----------|
| `ID` | Identificador único |
| `Nome` | Nome completo do cliente |
| `Telefone` | DDD + número (sem formatação) |
| `Email` | E-mail para referência |
| `Servico` | Descrição do serviço contratado |
| `Valor (R$)` | Valor da cobrança |
| `DataVencimento` | Data de vencimento da fatura |
| `DiasAtraso` | Calculado automaticamente pelo pipeline |
| `Status` | `Pendente` → `Enviado` → `Pago` / `Negociando` |
| `DataEnvio` | Preenchido automaticamente após envio |
| `Observacao` | Campo livre para anotações manuais |

### Status possíveis

| Status | Significado |
|--------|-------------|
| `Pendente` | Aguardando envio |
| `Enviado` | Mensagem enviada (não reenvia) |
| `Pago` | Cliente regularizou |
| `Negociando` | Em acordo (não reenvia) |
| `Erro no Envio` | Falha técnica no envio |

---

## 📈 KPIs do Painel (aba Resumo)

- Total de clientes na base
- Clientes em atraso (qualquer faixa)
- Críticos (> 90 dias)
- Atenção (30–90 dias)
- Recentes (< 30 dias)
- **Valor total em aberto (R$)**
- Mensagens enviadas
- Confirmações de pagamento

---

## 🛠️ Tecnologias utilizadas

| Tecnologia | Uso |
|------------|-----|
| `Python 3.10+` | Linguagem principal |
| `pandas` | Leitura, filtros e manipulação de dados |
| `openpyxl` | Criação e formatação da planilha Excel |
| `pywhatkit` | Envio via WhatsApp Web (opcional) |
| `logging` | Registro de execuções |

---

## 💡 Evoluções possíveis

- [x] Interface web com Streamlit para operação sem código ✅
- [ ] Dashboard Power BI conectado à planilha (aging de carteira, taxa de recuperação)
- [ ] Agendamento automático com `schedule` ou Windows Task Scheduler
- [ ] Integração com Google Sheets via API
- [ ] Envio por e-mail como canal alternativo (smtplib)
- [ ] Relatório automático em PDF após cada execução

---

## ⚠️ Aviso Legal

Esta ferramenta deve ser utilizada em conformidade com os Termos de Uso do WhatsApp e o Código de Defesa do Consumidor. O envio de mensagens em massa não autorizado pode resultar no banimento da conta. Use com responsabilidade.

---

## 👨‍💻 Autor

**Renan Lima**
Desenvolvido como projeto de portfólio em Análise de Dados e Automação com Python.

[![GitHub](https://img.shields.io/badge/GitHub-renanlima2023-181717?style=flat&logo=github)](https://github.com/renanlima2023)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Renan%20Lima-0077B5?style=flat&logo=linkedin)](https://www.linkedin.com/in/renan-slima)
