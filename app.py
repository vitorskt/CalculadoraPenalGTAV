from flask import Flask, render_template, request, redirect, url_for
import os
import re
import datetime
import requests
from crimes_data import CRIMES

app = Flask(__name__)

# -------------------------------------------------------------
# A URL DO WEBHOOK DO DISCORD
# -------------------------------------------------------------
DISCORD_WEBHOOK_URL = str(os.getenv("DISCORD_WEBHOOK_URL", None))
BOT_TOKEN = str(os.getenv("BOT_TOKEN", None))
GUILD_ID = "1430610783049355438"


def get_crime_nome(crime_id):
    """
    Função auxiliar para encontrar o nome completo do crime
    """
    for categoria in CRIMES.values():
        for crime in categoria:
            if crime["id"] == crime_id:
                return crime["nome"]
    return f"ID Desconhecido ({crime_id})"


def enviar_para_discord(dados_forms, resultado):
    """
    Função responsável por criar o payload e enviar para o Discord
    """
    # Lista de crimes formatada
    lista_crimes = "\n".join([f"• {crime['nome']}" for crime in resultado['crimes']])
    if not lista_crimes:
        lista_crimes = "Nenhum crime selecionado."

    # Informações do formulário
    detento = dados_forms.get("detento")
    id_detento = dados_forms.get("id_detento")

    # -------------------------------------------------------------
    # Coleta dos oficiais e conversão para menção
    # -------------------------------------------------------------
    oficiais_brutos = [dados_forms.get(f"oficial{i}") for i in range(1, 9) if dados_forms.get(f"oficial{i}")]

    oficiais_mencoes = []
    for oficial_bruto in oficiais_brutos:
        discord_id = extrair_id_discord(oficial_bruto)
        if discord_id:
            # Formato de menção do Discord: <@ID>
            oficiais_mencoes.append(f"<@{discord_id}>")
        else:
            # Se não conseguiu extrair o ID (caso o valor seja 'Selecione'), usa o texto bruto
            oficiais_mencoes.append(oficial_bruto)

    oficiais_para_webhook = oficiais_mencoes
    # -------------------------------------------------------------

    itens = dados_forms.get("itens")
    dinheiro = dados_forms.get("dinheiro")
    advogado_nome = dados_forms.get("advogado_nome")
    observacoes = dados_forms.get("observacoes")
    
    # -------------------------------------------------------------
    # Coleta dos atenuantes para exibição
    # -------------------------------------------------------------
    advogado_presente = "Sim" if dados_forms.get("advogado") else "Não"
    confessou = "Sim" if dados_forms.get("reu_confesso") else "Não"
    primario = "Sim" if dados_forms.get("reu_primario") else "Não"
    # -------------------------------------------------------------

    # -------------------------------------------------------------
    # MUDANÇA: Formatação da fiança para o Discord
    # -------------------------------------------------------------
    fianca_display = "Inafiançável"
    if resultado['fianca'] != "Inafiançável":
        # Formata o número para o padrão R$
        fianca_display = f"R$ {resultado['fianca']}"
    # -------------------------------------------------------------

    # Campos do Embed
    embed = {
        "title": f"Registro de Penal: {detento} (ID: {id_detento})",
        "color": 16711680 if resultado['pena_total'] > 40 else 3447003,
        "fields": [
            {
                "name": "🚨 Crimes Cometidos",
                "value": lista_crimes,
                "inline": False
            },
            {
                "name": "⚖️ Resultado da Penal",
                "value": (
                    f"**Pena Total:** {resultado['pena_total']} meses\n"
                    f"**Multa:** R$ {resultado['multa']}\n"
                    f"**Fiança:** {fianca_display}"
                ),
                "inline": True
            },
            {
                "name": "📝 Observações",
                "value": observacoes if observacoes else "Nenhuma.",
                "inline": True
            },
            # -------------------------------------------------------------
            # NOVO CAMPO DE ATENUANTES
            # -------------------------------------------------------------
            {
                "name": "📉 Atenuantes Aplicados",
                "value": (
                    f"**Advogado Presente:** {advogado_presente}\n"
                    f"**Réu Confesso:** {confessou}\n"
                    f"**Réu Primário:** {primario}"
                ),
                "inline": False # Ocupa a largura inteira
            },
            # -------------------------------------------------------------
            {
                "name": "👮 Oficiais Envolvidos",
                "value": "\n".join(oficiais_para_webhook) if oficiais_para_webhook else "Nenhum oficial registrado.",
                "inline": False
            },
            {
                "name": "💼 Outras Informações",
                "value": (
                    f"**Advogado:** {advogado_nome if advogado_nome else 'N/A'}\n"
                    f"**Dinheiro Sujo:** {dinheiro}\n"
                    f"**Itens Apreendidos:** {itens if itens else 'Nenhum.'}"
                ),
                "inline": False
            }
        ],
        "footer": {
            "text": "Calculadora de Penal | PMPE"
        },
        "timestamp": datetime.datetime.now().isoformat()
    }

    # Monta o payload final
    payload = {
        "username": "Calculadora Penal",
        "embeds": [embed]
    }

    # envia a requisição para o DC
    try:
        response = requests.post(
            DISCORD_WEBHOOK_URL,
            json=payload,
            headers={'Content-Type': 'application/json'}
        )
        response.raise_for_status()  # Lança uma exceção para erros HTTP
        print("Webhook enviado com sucesso para o Discord.")
        return True
    except requests.exceptions.RequestException as e:
        print(f"Erro ao enviar o Webhook do Discord: {e}")
        return False


def buscar_oficiais_discord():
    """
    Busca a lista de membros do servidor usando o token do Bot.
    """
    if not BOT_TOKEN or not GUILD_ID:
        print("ERRO: BOT_TOKEN ou GUILD_ID não configurados.")
        return []

    headers = {
        "Authorization": f"Bot {BOT_TOKEN}"
    }
    url = f"https://discord.com/api/v10/guilds/{GUILD_ID}/members?limit=1000"

    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        membros = response.json()

        lista_oficiais = []
        for m in membros:
            nome_display = m.get('nick') or m['user']['username']
            discord_id = m['user']['id']
            lista_oficiais.append((nome_display, f"{nome_display} (ID: {discord_id})"))

        return lista_oficiais

    except requests.exceptions.RequestException as e:
        print(f"Erro ao buscar membros do Discord (verifique o token/ID e intents): {e}")
        return []


def extrair_id_discord(texto):
    """
    Extrai o ID numérico da string de formulário no formato 'Nome (ID: 123456789)'
    """
    match = re.search(r'ID:\s*(\d+)', texto)
    if match:
        return match.group(1)
    return None


@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    crimes_selecionados = []

    if request.method == "POST":

        dados_forms = request.form

        crimes_ids = dados_forms.getlist("crimes")
        advogado_atenuante = dados_forms.get("advogado")
        reu_primario = dados_forms.get("reu_primario")
        reu_confesso = dados_forms.get("reu_confesso")

        # -------------------------------------------------------------
        # NOVO: Lógica de cálculo de soma
        # -------------------------------------------------------------
        pena_base = 0
        multa_base = 0
        fianca_base = 0
        is_inafiancavel = False

        for categoria in CRIMES.values():
            for crime in categoria:
                if crime["id"] in crimes_ids:
                    crimes_selecionados.append(crime)

                    pena_base += crime["pena"]
                    multa_base += crime.get("multa", 0)  # Soma a multa do crime

                    if crime.get("inafiancavel", False):
                        is_inafiancavel = True
                    else:
                        fianca_base += crime.get("fianca", 0)  # Soma a fiança

        # Aplicar atenuantes SOMENTE à pena
        pena_com_atenuantes = pena_base
        if advogado_atenuante:
            pena_com_atenuantes *= 0.8
        if reu_primario:
            pena_com_atenuantes *= 0.9
        if reu_confesso:
            pena_com_atenuantes *= 0.85

        pena_total_final = round(pena_com_atenuantes)

        # Define a fiança final
        fianca_calculada = "Inafiançável" if is_inafiancavel else round(fianca_base)

        resultado = {
            "crimes": crimes_selecionados,
            "pena_total": pena_total_final,
            "multa": round(multa_base),  # Usa a multa base somada
            "fianca": fianca_calculada  # Usa a fiança base somada ou "Inafiançável"
        }
        # -------------------------------------------------------------

        if enviar_para_discord(dados_forms, resultado):
            return redirect(url_for('index'))
        else:
            pass # Idealmente, aqui deveria haver um feedback para o usuário

    oficiais_disponiveis = buscar_oficiais_discord()

    return render_template("index.html",
                           crimes=CRIMES,
                           resultado=resultado,
                           oficiais=oficiais_disponiveis)

if __name__ == "__main__":
    app.run(debug=True)