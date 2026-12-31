import matplotlib.pyplot as plt

def grafico_fila(resultados):
    tempos = []
    tamanhos = []

    for elemento in resultados["historico_fila"]:
        tempos.append(elemento[0])
        tamanhos.append(elemento[1])

    tempos.append(resultados["tempo_final"])
    tamanhos.append(tamanhos[-1])

    plt.figure()
    plt.step(tempos, tamanhos, where="post")
    plt.xlabel("Tempo (min)")
    plt.ylabel("Número de amostras em espera")
    plt.title("Evolução da fila de espera")
    plt.show()

def grafico_ocupacao(resultados):
    nomes = []
    ocupacoes = []

    for m in resultados["maquinas"]:
        nomes.append(m["id"])
        ocupacoes.append(m["ocupacao"])

    plt.figure()
    plt.bar(nomes, ocupacoes)
    plt.xlabel("Máquinas")
    plt.ylabel("Ocupação (%)")
    plt.title("Ocupação das máquinas")
    plt.ylim(0, 100)
    plt.show()

def grafico_espera(resultados):
    tempos = resultados["tempos_espera"]

    plt.figure()
    plt.hist(tempos, bins=10, edgecolor="black")
    plt.xlabel("Tempo de espera (min)")
    plt.ylabel("Número de amostras")
    plt.title("Distribuição dos tempos de espera")
    plt.show()

def grafico_gargalos(numeros_maquinas, esperas_medias):
    plt.figure()
    plt.plot(numeros_maquinas, esperas_medias, marker="o")
    plt.xlabel("Número de máquinas")
    plt.ylabel("Tempo médio de espera (min)")
    plt.title("Estudo dos gargalos")
    plt.xticks(numeros_maquinas)
    plt.show()