import FreeSimpleGUI as sg
import json
from motor_simulador import simula_laboratorio
from graficos import grafico_fila, grafico_ocupacao, grafico_espera, grafico_gargalos


def criar_janela():
    sg.theme("LightBlue2")

    coluna_config = [
        [sg.Text("Parâmetros do Laboratório", font=("Helvetica", 12, "bold"))],
        [sg.Text("Taxa de chegada (amostras/hora):", size=(26, 1)), sg.Input("20.0", key="-LAMBDA-", size=(10, 1))],
        [sg.Text("Número de máquinas:", size=(26, 1)), sg.Input("4", key="-MAQUINAS-", size=(10, 1))],
        [sg.Text("Distribuição do tempo:", size=(26, 1)), sg.Combo(["normal", "exponential", "uniform"], default_value="normal", key="-DISTRIB-", readonly=True, size=(12, 1))],
        [sg.Text("Tempo médio de análise (min):", size=(26, 1)), sg.Input("8.0", key="-MEDIA-", size=(10, 1))],
        [sg.Text("Desvio-padrão (min):", size=(26, 1)), sg.Input("2.0", key="-DESVIO-", size=(10, 1))],
        [sg.Text("Duração da simulação (min):", size=(26, 1)), sg.Input("480", key="-TEMPO-", size=(10, 1))],
        [sg.Checkbox("Processar fila após fim das chegadas (drain_queue)", default=True, key="-DRAIN-")],
        [sg.HorizontalSeparator()],
        [sg.Button("Iniciar Simulação", key="-INICIAR-", button_color=("white", "green")),
         sg.Button("Limpar Dados", key="-LIMPAR-")],
        [sg.Button("Carregar Perfil (JSON)", key="-CARREGAR-"),
         sg.Button("Gravar Perfil (JSON)", key="-GRAVAR-")],
    ]

    coluna_resultados = [
        [sg.Text("Indicadores de Desempenho (KPIs)", font=("Helvetica", 12, "bold"))],
        [sg.Text("Amostras recebidas:", size=(22, 1)), sg.Text("-", key="-R_RECEBIDAS-")],
        [sg.Text("Amostras concluídas:", size=(22, 1)), sg.Text("-", key="-R_CONCLUIDAS-")],
        [sg.Text("Espera média (min):", size=(22, 1)), sg.Text("-", key="-R_ESPERA_MED-")],
        [sg.Text("Espera máxima (min):", size=(22, 1)), sg.Text("-", key="-R_ESPERA_MAX-")],
        [sg.Text("Amostras sem espera (%):", size=(22, 1)), sg.Text("-", key="-R_SEM_ESPERA-")],
        [sg.Text("Tempo médio resposta (min):", size=(22, 1)), sg.Text("-", key="-R_RESPOSTA-")],
        [sg.Text("Fila média:", size=(22, 1)), sg.Text("-", key="-R_FILA_MED-")],
        [sg.Text("Fila máxima:", size=(22, 1)), sg.Text("-", key="-R_FILA_MAX-")],
        [sg.Text("Ocupação média (%):", size=(22, 1)), sg.Text("-", key="-R_OCUPACAO-")],
        [sg.HorizontalSeparator()],
        [sg.Text("Gráficos", font=("Helvetica", 12, "bold"))],
        [sg.Button("Evolução da Fila", key="-G_FILA-"),
         sg.Button("Ocupação das Máquinas", key="-G_OCUPACAO-")],
        [sg.Button("Histograma de Espera", key="-G_ESPERA-"),
         sg.Button("Estudo de Gargalos", key="-G_GARGALOS-")],
    ]

    layout = [
        [sg.Column(coluna_config), sg.VerticalSeparator(), sg.Column(coluna_resultados)],
        [sg.HorizontalSeparator()],
        [sg.Button("Sair", key="-SAIR-")]
    ]

    return sg.Window("Simulação de Laboratório de Análises Clínicas", layout)


def ler_config(values):
    return {
        "lambda_rate": float(values["-LAMBDA-"]),
        "num_maquinas": int(values["-MAQUINAS-"]),
        "service_distribution": values["-DISTRIB-"],
        "mean_service_time": float(values["-MEDIA-"]),
        "service_std_dev": float(values["-DESVIO-"]),
        "simulation_time": float(values["-TEMPO-"]),
        "drain_queue": bool(values["-DRAIN-"])
    }


def atualizar_kpis(window, resultados):
    window["-R_RECEBIDAS-"].update(str(resultados["amostras_recebidas"]))
    window["-R_CONCLUIDAS-"].update(str(resultados["amostras_concluidas"]))
    window["-R_ESPERA_MED-"].update(str(round(resultados["espera_media"], 2)))
    window["-R_ESPERA_MAX-"].update(str(round(resultados["espera_maxima"], 2)))
    window["-R_SEM_ESPERA-"].update(str(round(resultados["percentagem_sem_espera"], 2)))
    window["-R_RESPOSTA-"].update(str(round(resultados["resposta_media"], 2)))
    window["-R_FILA_MED-"].update(str(round(resultados["fila_media"], 2)))
    window["-R_FILA_MAX-"].update(str(resultados["fila_maxima"]))
    window["-R_OCUPACAO-"].update(str(round(resultados["ocupacao_media"], 2)))


def limpar_kpis(window):
    chaves = [
        "-R_RECEBIDAS-", "-R_CONCLUIDAS-", "-R_ESPERA_MED-",
        "-R_ESPERA_MAX-", "-R_SEM_ESPERA-", "-R_RESPOSTA-",
        "-R_FILA_MED-", "-R_FILA_MAX-", "-R_OCUPACAO-"
    ]
    for chave in chaves:
        window[chave].update("-")


def iniciar_interface():
    window = criar_janela()
    resultados = None
    ultima_config = None
    a_correr = True

    while a_correr:
        event, values = window.read()

        if event == sg.WIN_CLOSED or event == "-SAIR-":
            a_correr = False

        elif event == "-INICIAR-":
            try:
                config = ler_config(values)
                resultados = simula_laboratorio(config)
                ultima_config = config
                atualizar_kpis(window, resultados)
            except ValueError:
                sg.popup_error("Verifica se todos os campos numéricos têm valores válidos!")

        elif event == "-LIMPAR-":
            resultados = None
            ultima_config = None
            limpar_kpis(window)
            window["-LAMBDA-"].update("20.0")
            window["-MAQUINAS-"].update("4")
            window["-DISTRIB-"].update("normal")
            window["-MEDIA-"].update("8.0")
            window["-DESVIO-"].update("2.0")
            window["-TEMPO-"].update("480")
            window["-DRAIN-"].update(True)

        elif event == "-GRAVAR-":
            try:
                config = ler_config(values)
                caminho = sg.popup_get_file("Gravar perfil JSON", save_as=True, file_types=(("JSON Files", "*.json"),))
                if caminho:
                    with open(caminho, "w", encoding="utf-8") as f:
                        json.dump(config, f, indent=4)
                    sg.popup("Perfil gravado com sucesso!")
            except ValueError:
                sg.popup_error("Erro nos valores de configuração.")

        elif event == "-CARREGAR-":
            caminho = sg.popup_get_file("Carregar perfil JSON", file_types=(("JSON Files", "*.json"),))
            if caminho:
                with open(caminho, "r", encoding="utf-8") as f:
                    config = json.load(f)
                window["-LAMBDA-"].update(str(config["lambda_rate"]))
                window["-MAQUINAS-"].update(str(config["num_maquinas"]))
                window["-DISTRIB-"].update(config["service_distribution"])
                window["-MEDIA-"].update(str(config["mean_service_time"]))
                window["-DESVIO-"].update(str(config["service_std_dev"]))
                window["-TEMPO-"].update(str(config["simulation_time"]))
                window["-DRAIN-"].update(bool(config["drain_queue"]))

        elif event == "-G_FILA-":
            if resultados is not None:
                grafico_fila(resultados)
            else:
                sg.popup("Executa primeiro uma simulação!")

        elif event == "-G_OCUPACAO-":
            if resultados is not None:
                grafico_ocupacao(resultados)
            else:
                sg.popup("Executa primeiro uma simulação!")

        elif event == "-G_ESPERA-":
            if resultados is not None:
                grafico_espera(resultados)
            else:
                sg.popup("Executa primeiro uma simulação!")

        elif event == "-G_GARGALOS-":
            if ultima_config is not None:
                numeros_maquinas = [1, 2, 3, 4, 5, 6]
                esperas_medias = []
                for n in numeros_maquinas:
                    config_teste = ultima_config.copy()
                    config_teste["num_maquinas"] = n
                    res_teste = simula_laboratorio(config_teste)
                    esperas_medias.append(res_teste["espera_media"])
                grafico_gargalos(numeros_maquinas, esperas_medias)
            else:
                sg.popup("Executa primeiro uma simulação!")

    window.close()