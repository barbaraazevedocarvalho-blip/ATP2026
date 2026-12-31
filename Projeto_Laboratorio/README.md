# Simulação de um Laboratório de Análises Clínicas

**Instituição:** Universidade do Minho — Escola de Engenharia  
**Curso:** Licenciatura em Engenharia Biomédica (2.º ano)  
**Unidade Curricular:** Algoritmos e Técnicas de Programação (2026/2027)  
**Coordenação:** José Carlos Ramalho e Luís Filipe Cunha  

---

## 1. Introdução e Objetivos

Este projeto consiste no desenvolvimento de uma aplicação em Python para modelar, simular e analisar o fluxo estocástico de processamento de amostras biológicas (sangue, urina, exsudados, entre outras) num **Laboratório de Análises Clínicas**.

A solução baseia-se numa **Simulação de Eventos Discretos (DES — *Discrete Event Simulation*)**, fundamentada na Teoria das Filas ($M/M/c$ e variantes $M/G/c$), permitindo:
- Modelar a chegada aleatória de amostras segundo um Processo de Poisson;
- Gerir filas de espera (FIFO ou por prioridades clínicas);
- Simular tempos de serviço estocásticos (distribuições Exponencial, Uniforme e Normal truncada);
- Monitorizar métricas de desempenho em tempo contínuo ($W_q$, $W$, $L_q$ e $\rho$);
- Realizar estudos paramétricos para identificação e mitigação de gargalos (*bottlenecks*).

---

## 2. Instalação e Execução

### Pré-requisitos
- Python 3.10 ou superior

### Dependências
As bibliotecas utilizadas encontram-se listadas no ficheiro `requirements.txt`. Para as instalar, execute no terminal:

```bash
pip install -r requirements.txt
```

Conteúdo recomendado para o `requirements.txt`:
```text
numpy>=1.24.0
matplotlib>=3.7.0
FreeSimpleGUI>=5.0.0
```

### Executar a Aplicação
```bash
python main.py
```

---

## 3. Arquitetura da Solução

O projeto segue uma arquitetura modular, separando o motor de simulação, a visualização de dados e a interface gráfica:

```text
├── main.py               # Ponto de entrada da aplicação
├── motor_simulacao.py    # Lógica DES, geração estocástica e cálculo de métricas
├── interface.py          # Interface gráfica interativa (FreeSimpleGUI)
├── graficos.py           # Geração de gráficos analíticos (matplotlib)
├── configs/              # Perfis de simulação guardados em JSON
└── requirements.txt      # Dependências do projeto
```

### Diagrama do Fluxo de Eventos (DES)

```mermaid
flowchart TD
    A[Início da Simulação] --> B[Agendar 1.ª Chegada]
    B --> C{Lista de Eventos vazia?}
    C -- Não --> D[Retirar próximo evento cronológico]
    D --> E{Tipo de Evento?}
    
    E -- CHEGADA --> F[Agendar próxima chegada se t <= T_sim]
    F --> G{Há máquina livre?}
    G -- Sim --> H[Alocar máquina e agendar SAIDA]
    G -- Não --> I[Inserir amostra na fila de espera]
    H --> C
    I --> C
    
    E -- SAIDA --> J[Atualizar métricas da máquina e amostra]
    J --> K{Existem amostras na fila?}
    K -- Sim --> L[Retirar próxima amostra e agendar SAIDA]
    K -- Não --> M[Marcar máquina como livre]
    L --> C
    M --> C
    
    C -- Sim --> N[Calcular KPIs Globais e Individuais]
    N --> O[Gerar Gráficos e Atualizar Dashboard]
```

---

## 4. Modelação Matemática

Todas as grandezas temporais no motor de simulação estão padronizadas em **minutos**.

### 4.1. Processo de Chegada (Poisson)
Dada uma taxa de chegada $\lambda$ em amostras/hora, a conversão para amostras/minuto é:
$$\lambda_{min} = \frac{\lambda_{hora}}{60}$$

O intervalo entre chegadas sucessivas ($\Delta t$) segue uma Distribuição Exponencial, gerada através do método da transformada inversa:
$$\Delta t = -\frac{\ln(U)}{\lambda_{min}}, \quad U \sim \text{Uniforme}(0,1)$$

### 4.2. Tempo de Processamento das Máquinas
O tempo de análise ($\Delta t_{proc}$) é configurável segundo três distribuições:
1. **Exponencial:** $\Delta t_{proc} \sim \text{Exp}(\mu)$
2. **Uniforme:** $\Delta t_{proc} \sim \text{Uniforme}(a, b)$
3. **Normal Truncada:** $\Delta t_{proc} = \max(t_{minimo}, \Delta t)$, onde $\Delta t \sim \mathcal{N}(\mu, \sigma)$

### 4.3. Métricas de Desempenho Calculadas
- **Tempo Médio de Espera ($W_q$):** tempo médio em fila antes do processamento.
- **Turnaround Time ($W$):** tempo total médio no laboratório, dado por $W = W_q + W_{servico}$.
- **Dimensão Média da Fila ($L_q$):** comprimento da fila ponderado pelo tempo simulado.
- **Taxa de Ocupação ($\rho$):**
$$\rho = \frac{\sum \text{Tempo Efetivo de Trabalho}}{N_{maquinas} \times T_{simulado}} \times 100\%$$

---

## 5. Análise Crítica de Resultados e Cenários

A tabela seguinte apresenta os resultados típicos obtidos para um turno padrão de 8 horas ($T_{simulado} = 480$ min), com distribuição Normal ($\mu = 8.0$ min, $\sigma = 2.0$ min) e drenagem ativa da fila (`drain_queue = True`):

| Cenário | $\lambda$ (amostras/h) | N.º Máquinas | $W_q$ Médio (min) | $W$ Médio (min) | $\rho$ Global (%) | Observações |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **1. Base (Padrão)** | 20.0 | 4 | ~1.2 | ~9.2 | ~66.7% | Sistema estável; baixa espera. |
| **2. Pico de Procura** | 35.0 | 4 | ~18.5 | ~26.5 | ~96.0% | Saturação iminente; fila crescente. |
| **3. Reforço de Equipamento** | 35.0 | 5 | ~2.4 | ~10.4 | ~93.3% | Redução drástica de $W_q$ com +1 máquina. |
| **4. Alta Velocidade** | 35.0 | 2 ($\mu=4$ min) | ~14.1 | ~18.1 | ~95.0% | Maior eficiência média, menor resiliência a picos. |

### Principais Gráficos Gerados
1. **Evolução da Fila ao Longo do Tempo:** evidencia picos transitórios de acumulação de amostras.
2. **Taxa de Ocupação por Analisador:** permite verificar o balanceamento de carga entre equipamentos.
3. **Histograma dos Tempos de Espera:** mostra a dispersão e a percentagem de amostras atendidas imediatamente ($W_q = 0$).
4. **Estudo Paramétrico de Gargalos ($\lambda \in [10, 60]$ amostras/h):** identifica o ponto de inflexão onde a taxa de chegada ultrapassa a capacidade efetiva de serviço ($c \cdot \mu$), levando a um crescimento exponencial de $W_q$.

---

## 6. Conclusões e Mitigação de Gargalos

A simulação demonstra que, num ambiente clínico estocástico, **operar perto de 100% de capacidade degrada severamente os tempos de resposta**. Mesmo quando a capacidade média parece suficiente, a variabilidade inerente às chegadas (Poisson) e ao processamento gera filas significativas.

**Recomendações para eliminação de gargalos:**
1. **Dimensionamento com margem de segurança:** manter a taxa de ocupação global ($\rho$) abaixo dos **80%–85%** em períodos normais para absorver picos de procura.
2. **Triagem por prioridades:** implementar uma fila prioritária (*Priority Queue*) para garantir que amostras urgentes (ex.: UCI) não sofram os efeitos de saturação provocados por análises de rotina.
3. **Alocação dinâmica de máquinas:** ativar analisadores de reserva em horários de maior afluência matinal nos postos de colheita.

---

## 7. Funcionalidades Extra (Opcional)
Não foram implementadas funcionalidades extra neste projeto; o desenvolvimento focou-se integralmente nos requisitos base especificados no enunciado (motor DES, métricas de teoria das filas, visualização gráfica em matplotlib, interface gráfica em FreeSimpleGUI e validação através de teste_simulador.py).

---

## 8. Autores
- Bárbara Carvalho a114311
- Marta Rodrigues a115121
