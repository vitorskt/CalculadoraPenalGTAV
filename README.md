# RecifeRP - Calculadora Penal RP

Esta aplicação web, desenvolvida em Python com o framework Flask, funciona como uma **Calculadora Penal** para o Roleplay (RP) de GTA V da Polícia Militar de Pernambuco (PMPE).

Seu objetivo é simplificar o cálculo de penas, multas e fianças com base nos crimes selecionados, atenuantes e dados do detento, enviando automaticamente o registro formatado para um canal do Discord.

## 🌟 Funcionalidades Principais

* **Cálculo Automático:** Soma a pena base (em meses), a multa e a fiança total dos crimes selecionados.
* **Atenuantes:** Aplica automaticamente as reduções de pena (Advogado, Réu Primário, Confesso).
* **Integração Discord:** Envio de um `Embed` formatado e profissional para um canal específico, mencionando os oficiais envolvidos e os dados da prisão.
* **Lista de Oficiais Dinâmica:** Busca os membros/oficiais do servidor Discord para preencher os campos de presença.

## 📁 Estrutura do Projeto

A aplicação Flask requer a seguinte organização de arquivos:
/ (Pasta Raiz do Projeto)

├── app.py                      # Lógica principal (Flask, cálculos e integração Discord)

├── crimes_data.py              # Dicionário Python com os dados de todos os crimes

├── requirements.txt            # Lista de dependências (Flask, requests, discord.py)

├── .env (Opcional)             # Variáveis de ambiente

├── /templates

│   └── index.html              # Template do formulário da Calculadora

└── /static

└── style.css               # Estilos e Layout (CSS) da aplicação

## 🛠️ Requisitos e Configuração

Para rodar o projeto, você precisará ter o Python 3.x instalado e configurar o seu servidor Discord.

### 1. Dependências Python

Instale as bibliotecas necessárias usando o `requirements.txt`:

pip install -r requirements.txt

### 2. Configuração do Discord

O projeto exige a configuração de um **Webhook** e de um **Aplicativo/Bot** para buscar os oficiais.

#### a. Webhook (Para Enviar Registros)

1.  No seu Servidor Discord, vá para **Configurações do Canal** (onde os registros serão postados).
2.  Acesse **Integrações** > **Webhooks**.
3.  Crie um novo Webhook e **Copie a URL do Webhook**.

#### b. Aplicativo/Bot (Para Listar Oficiais)

1.  Acesse o https://discord.com/developers/applications e crie um novo aplicativo.
2.  Vá na aba **Bot** e ative as seguintes `Intents` (Intenções de Gateway Privilegiadas):
    * ✅ **PRESENCE INTENT**
    * ✅ **SERVER MEMBERS INTENT**
3.  **Copie o Bot Token** (na seção *Token*).
4.  **Copie o ID do Servidor (Guild ID)** onde o Bot está instalado.

### 3. Variáveis de Ambiente e Ajustes

Defina as seguintes variáveis no seu ambiente de hospedagem ou em um arquivo **`.env`** na raiz do projeto:

| Variável | Descrição | Exemplo |
| :--- | :--- | :--- |
| `DISCORD_WEBHOOK_URL` | URL do Webhook para envio dos registros. | `https://discord.com/api/webhooks/...` |
| `BOT_TOKEN` | Token de autenticação do seu Bot. | `MTIzNDU2Nzg5MDEyMzQ1Njc4O.ABCDEFGHIJ.klmnopqrstuvw` |

#### Ajuste do ID do Servidor

O código `app.py` utiliza um ID de servidor fixo. **É obrigatório** que você substitua o valor de exemplo pelo seu **Guild ID** real:

# No arquivo app.py, localize e altere:
GUILD_ID = "SEU_ID_DE_SERVIDOR_AQUI"

### 4. Para executar o projeto, execute o comando abaixo:
  python app.py
