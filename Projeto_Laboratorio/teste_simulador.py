from motor_simulador import simula_laboratorio
from graficos import grafico_fila, grafico_ocupacao, grafico_espera, grafico_gargalos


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