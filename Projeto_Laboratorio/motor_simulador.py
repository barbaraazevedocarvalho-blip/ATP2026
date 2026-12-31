import random
import math
from graficos import grafico_fila, grafico_ocupacao, grafico_espera, grafico_gargalos
EVENTO_CHEGADA = "CHEGADA"
EVENTO_SAIDA = "SAIDA"

def gera_intervalo_chegada(taxa_chegada_hora):
    taxa_minuto = taxa_chegada_hora / 60.0
    u = random.random()
    return -math.log(1.0-u) / taxa_minuto

def gera_tempo_servico(tipo_distrib, media, desvio=1.5):
    if tipo_distrib == "exponential":
        return random.expovariate(1.0 / media)

    elif tipo_distrib == "uniform":
        return random.uniform(max(1.0, media - 3.0), media + 3.0)

    elif tipo_distrib == "normal":
        return max(1.0, random.gauss(media, desvio))

    return media

def simula_laboratorio(config):
    tempo_atual = 0.0
    contador_amostras = 0
    amostras_concluidas = 0

    lista_eventos = []
    fila_espera = []
    tempos_chegada = {}
    tempos_inicio = {}
    tempos_espera = []
    tempos_resposta = []
    historico_fila = [(0.0, 0)]
    fila_maxima = 0
    area_fila = 0.0
    
    maquinas = []

    for i in range(config["num_maquinas"]):
        maquina = {
            "id": f"MQ_{i+1}",
            "ocupada": False,
            "amostra_atual": None,
            "inicio_ocupacao": 0.0,
            "tempo_total_trabalho": 0.0,
            "total_processadas": 0
        }

        maquinas.append(maquina)

    t_primeira = gera_intervalo_chegada(config["lambda_rate"])

    if t_primeira <= config["simulation_time"]:
        contador_amostras += 1
        lista_eventos.append((t_primeira, EVENTO_CHEGADA, f"A_{contador_amostras}"))

    lista_eventos.sort(key=lambda ev: ev[0])

    while lista_eventos and (config["drain_queue"] or lista_eventos[0][0] <= config["simulation_time"]):
        
        evento_atual = lista_eventos.pop(0)
        area_fila += len(fila_espera) * (evento_atual[0] - tempo_atual)
        tempo_atual = evento_atual[0]
        tipo_evento = evento_atual[1]
        id_amostra = evento_atual[2]

        if tipo_evento == EVENTO_CHEGADA:
            tempos_chegada[id_amostra] = tempo_atual
            prox_t = tempo_atual + gera_intervalo_chegada(config["lambda_rate"])

            if prox_t <= config["simulation_time"]:
                contador_amostras += 1
                lista_eventos.append((prox_t, EVENTO_CHEGADA, f"A_{contador_amostras}"))

            maquina_livre = None

            for m in maquinas:
                if not m["ocupada"] and maquina_livre is None:
                    maquina_livre = m

            if maquina_livre:
                maquina_livre["ocupada"] = True
                maquina_livre["amostra_atual"] = id_amostra
                maquina_livre["inicio_ocupacao"] = tempo_atual
                tempos_inicio[id_amostra] = tempo_atual

                duracao = gera_tempo_servico(
                    config["service_distribution"],
                    config["mean_service_time"],
                    config["service_std_dev"]
                )

                lista_eventos.append((tempo_atual + duracao, EVENTO_SAIDA, id_amostra, maquina_livre["id"]))

            else:
                fila_espera.append({"id": id_amostra, "tempo_chegada": tempo_atual})

        elif tipo_evento == EVENTO_SAIDA:
            id_maquina = evento_atual[3]

            for m in maquinas:
                if m["id"] == id_maquina:
                    maq = m
            
            tempo_trabalho = tempo_atual - maq["inicio_ocupacao"]
            maq["tempo_total_trabalho"] += tempo_trabalho
            maq["total_processadas"] += 1
            amostras_concluidas += 1
            espera = tempos_inicio[id_amostra] - tempos_chegada[id_amostra]
            resposta = tempo_atual - tempos_chegada[id_amostra]

            tempos_espera.append(espera)
            tempos_resposta.append(resposta)

            if fila_espera:
                proxima = fila_espera.pop(0)
                maq["amostra_atual"] = proxima["id"]
                maq["inicio_ocupacao"] = tempo_atual
                tempos_inicio[proxima["id"]] = tempo_atual

                duracao = gera_tempo_servico(
                    config["service_distribution"],
                    config["mean_service_time"],
                    config["service_std_dev"]
                )

                lista_eventos.append((tempo_atual + duracao, EVENTO_SAIDA, proxima["id"], maq["id"]))

            else:
                maq["ocupada"] = False
                maq["amostra_atual"] = None
        historico_fila.append((tempo_atual, len(fila_espera)))
        fila_maxima = max(fila_maxima, len(fila_espera))
        lista_eventos.sort(key=lambda ev: ev[0])
    tempo_final = max(tempo_atual, config["simulation_time"])
    area_fila += len(fila_espera) * (tempo_final - tempo_atual)
    fila_media = area_fila / tempo_final
    if tempos_espera:
        espera_media = sum(tempos_espera) / len(tempos_espera)
        espera_maxima = max(tempos_espera)
        percentagem_sem_espera = tempos_espera.count(0) / len(tempos_espera) * 100
        resposta_media = sum(tempos_resposta) / len(tempos_resposta)
    else:
        espera_media = 0
        espera_maxima = 0
        percentagem_sem_espera = 0
        resposta_media = 0
    for m in maquinas:
        if m["ocupada"]:
            m["tempo_total_trabalho"] += tempo_final - m["inicio_ocupacao"]
        m["ocupacao"] = m["tempo_total_trabalho"] / tempo_final * 100
    soma_ocupacao = 0
    for m in maquinas:
        soma_ocupacao += m["ocupacao"]
    ocupacao_media = soma_ocupacao / len(maquinas)
    return {
        "amostras_recebidas": contador_amostras,
        "amostras_concluidas": amostras_concluidas,
        "ocupacao_media": ocupacao_media,
        "maquinas": maquinas,
        "tempo_final": tempo_final,
        "espera_media": espera_media,
        "espera_maxima": espera_maxima,
        "percentagem_sem_espera": percentagem_sem_espera,
        "resposta_media": resposta_media,
        "tempos_espera": tempos_espera,
        "fila_media": fila_media,
        "fila_maxima": fila_maxima,
        "historico_fila": historico_fila
    }

config = {
    "lambda_rate": 20.0,
    "num_maquinas": 4,
    "service_distribution": "normal",
    "mean_service_time": 8.0,
    "service_std_dev": 2.0,
    "simulation_time": 480,
    "drain_queue": True
}

resultados = simula_laboratorio(config)

print("RESULTADOS DA SIMULAÇÃO")
print("-----------------------")
print("Amostras recebidas:", resultados["amostras_recebidas"])
print("Amostras concluídas:", resultados["amostras_concluidas"])
print("Amostras pendentes:", resultados["amostras_recebidas"] - resultados["amostras_concluidas"])
print("Duração da simulação:", round(resultados["tempo_final"], 2), "min")
print("Espera média:", round(resultados["espera_media"], 2), "min")
print("Espera máxima:", round(resultados["espera_maxima"], 2), "min")
print("Amostras sem espera:", round(resultados["percentagem_sem_espera"], 2), "%")
print("Tempo médio de resposta:", round(resultados["resposta_media"], 2), "min")
print("Fila média:", round(resultados["fila_media"], 2))
print("Fila máxima:", resultados["fila_maxima"])
print("Ocupação média:", round(resultados["ocupacao_media"], 2), "%")
print("\nRESULTADOS POR MÁQUINA")

for m in resultados["maquinas"]:
    print(m["id"])
    print("Amostras processadas:", m["total_processadas"])
    print("Tempo de trabalho:", round(m["tempo_total_trabalho"], 2), "min")
    print("Ocupação:", round(m["ocupacao"], 2), "%")  
    
grafico_fila(resultados)    
grafico_ocupacao(resultados)
grafico_espera(resultados)

numeros_maquinas = [1, 2, 3, 4, 5, 6]
esperas_medias = []

for n in numeros_maquinas:
    config_teste = config.copy()
    config_teste["num_maquinas"] = n
    resultados_teste = simula_laboratorio(config_teste)
    esperas_medias.append(resultados_teste["espera_media"])

grafico_gargalos(numeros_maquinas, esperas_medias)