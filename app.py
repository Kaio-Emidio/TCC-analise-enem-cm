import streamlit as st
from processamento_de_dados.CriarGrafico import CriarGrafico
from processamento_de_dados.Dados import Dados
from processamento_de_dados.Exportar import criar_tabelas
from processamento_de_dados.Filtrar import Filtrar
import pandas as pd

# ==============================================================================
# 1. CONFIGURAÇÃO INICIAL E PREPARAÇÃO DOS DADOS
# ==============================================================================

st.set_page_config(
    page_title='Análise Temporal Notas do ENEM',
    layout='wide',
)

anos = list(range(2009, 2026))
try:
    with st.spinner('Verificando e preparando os microdados do ENEM...'):
        status_dados = Filtrar.filtrar_colunas(anos)
except (FileNotFoundError, ValueError) as erro:
    st.error(str(erro))
    st.stop()

anos_sem_dependencia = status_dados['anos_sem_dependencia']
anos_sem_dados = status_dados['anos_sem_dados']

if anos_sem_dados:
    st.warning(
        'Microdados ausentes para os anos '
        f'{", ".join(map(str, anos_sem_dados))}. Esses anos serão ignorados. '
        'Para incluí-los, coloque os CSVs correspondentes em microdados_brutos.'
    )

if anos_sem_dependencia:
    st.warning(
        'Contagens por rede escolar indisponíveis para os anos '
        f'{", ".join(map(str, anos_sem_dependencia))}. '
        'Disponibilize os CSVs originais para reprocessar esses dados.'
    )

criar_tabelas(recriar=bool(status_dados['anos_processados']))

# ==============================================================================
# 2. ESTILO (CSS) E CONSTANTES DO DASHBOARD
# ==============================================================================

def carregar_css(caminho):
    with open(caminho) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

carregar_css('style.css')

TELAS = {
    'temporal': 'Exibição temporal',
    'ranking': 'Ranking anual',
    'radar': 'Exibição radar',
    'distribuicao': 'Distribuição das notas',
    'tendencia': 'Kendall e Sen',
    'perfil': 'Perfil do município',
}

AREAS_RADAR = [
    'Ciências da Natureza',
    'Ciências Humanas',
    'Linguagens e Códigos',
    'Matemática',
    'Redação',
]

OPCOES_CIDADES = [
    'Ceará-Mirim',
    'Natal',
    'Parnamirim',
    'Extremoz',
    'São Gonçalo do Amarante',
    'Macaíba',
    'Geral',
]

# Textos exibidos no topo da aba "Perfil do município".
TEXTOS_MUNICIPIOS = {
    'Natal': """**Síntese do desempenho:** Município de **referência** da análise, ocupando o **1º lugar** em toda a série histórica do ranking anual (2009–2025).

Por ser a capital do estado e concentrar a maior infraestrutura educacional, população diversificada e dinamismo econômico da Grande Natal, mantém as maiores médias regionais. Nos indicadores de tendência, observa-se uma trajetória de crescimento sustentada principalmente pelo avanço em **Redação** e **Matemática**, enquanto **Ciências Humanas** apresenta variação mais moderada.

Os indicadores estatísticos reforçam essa liderança: em **Redação**, Natal apresenta os melhores resultados da região, com Kendall (τ = 0,559) e inclinação de Sen de **8,88 pontos/ano**, demonstrando crescimento consistente e acelerado. Em **Matemática**, registra a maior inclinação de Sen (**3,94 pontos/ano**) e o segundo maior Kendall (τ = 0,559). Já em **Ciências da Natureza** e **Linguagens e Códigos**, apresenta resultados intermediários, com inclinações de **2,78** e **2,66 pontos/ano**, respectivamente. No resultado **Geral**, alcança a maior inclinação de Sen entre os municípios (**4,33 pontos/ano**), evidenciando um ritmo de evolução superior ao dos concorrentes.""",

    'Parnamirim': """**Síntese do desempenho:** Consolida-se na **2ª colocação** do ranking anual ao longo de todo o período analisado (2009–2025), mantendo regularidade logo abaixo da capital.

Entre os municípios vizinhos, Parnamirim é o que mais se aproxima de Natal em porte populacional, dinamismo econômico e estrutura escolar, o que se reflete em resultados consistentemente superiores aos demais municípios da região metropolitana. As métricas de Kendall e Sen apontam tendência **positiva e estável**, especialmente em **Redação** e **Matemática**, garantindo pouca oscilação no ranking.

Na análise estatística, o município apresenta desempenho bastante competitivo. Em **Matemática**, possui o maior Kendall da região (τ = 0,603), acompanhado de inclinação de Sen de **3,59 pontos/ano**. Em **Ciências da Natureza**, ocupa a segunda posição nas duas métricas (τ = 0,618 e **2,58 pontos/ano**), enquanto em **Linguagens e Códigos** registra τ = 0,647 (empatado com Extremoz) e crescimento de **2,81 pontos/ano**. Em **Redação**, mantém a segunda maior tendência pelo Kendall (τ = 0,529), embora sua inclinação de Sen (**8,09 pontos/ano**) fique abaixo de outros municípios. No resultado **Geral**, apresenta τ = 0,706 (empatado com Natal) e a terceira maior inclinação de Sen (**3,98 pontos/ano**), confirmando sua regularidade regional.""",

    'São Gonçalo do Amarante': """**Síntese do desempenho:** Principal caso de **ascensão** no ranking anual (2009–2025), saindo das últimas posições no início da série para se consolidar em **3º lugar**, atrás apenas de Natal e Parnamirim.

Esse avanço sugere melhorias na rede escolar local e maior integração com as oportunidades educacionais da capital. Estatisticamente, a trajetória ascendente é confirmada pelos valores positivos de **Kendall (τ$)** e pela**inclinação de Sen**, impulsionados sobretudo pelo crescimento em **Ciências da Natureza** e **Linguagens e Códigos** — desempenho que eleva a média geral do município acima do ritmo observado nos concorrentes diretos.

Os resultados confirmam o destaque do município nas tendências de crescimento: lidera ambas as métricas em **Ciências da Natureza** (τ = 0,721 e **2,79 pontos/ano**) e em **Linguagens e Códigos** (τ = 0,676 e **3,29 pontos/ano**). Em **Redação**, alcança a segunda maior inclinação de Sen (**8,68 pontos/ano**), ficando atrás apenas de Natal, com Kendall de $0,471$. Em **Matemática**, apresenta resultados intermediários (τ = 0,515 e **3,50 pontos/ano**). No resultado **Geral**, registra o maior Kendall (τ = 0,721) e a segunda maior inclinação de Sen (**4,21 pontos/ano**), demonstrando uma das trajetórias mais consistentes da região.""",

    'Extremoz': """**Síntese do desempenho:** Trajetória marcada por **oscilações (altos e baixos)** ao longo do período (2009–2025), iniciando a série em 5º lugar e alternando posições principalmente entre a **4ª e a 5ª colocação** em disputa direta com Macaíba e Ceará-Mirim.

A análise por área do conhecimento revela ritmos desiguais: enquanto **Redação** e **Linguagens e Códigos** apresentam tendência de alta ao longo dos anos, **Ciências Humanas** demonstra maior instabilidade, o que explica as alternâncias frequentes de posição no ranking anual.

Apesar das oscilações no ranking, os indicadores estatísticos apontam tendências positivas em todas as áreas. Seu melhor desempenho relativo aparece em **Linguagens e Códigos**, com Kendall de $0,647$ (empatado com Parnamirim) e a segunda maior inclinação de Sen (**2,91 pontos/ano**). Em **Redação**, mesmo com Kendall de $0,441$, alcança a terceira maior inclinação da região (**8,48 pontos/ano**). Já em **Ciências da Natureza** e **Matemática**, os avanços são mais modestos (**2,25** e **2,38 pontos/ano**, respectivamente). No resultado **Geral**, registra τ = 0,676 e crescimento de **3,53 pontos/ano**, mantendo-se em posição intermediária.""",

    'Macaíba': """**Síntese do desempenho:** Iniciou a série histórica (2009–2025) em **3º lugar**, mas apresentou perda gradual de posições e forte alternância ao longo das edições, passando a disputar as colocações intermediárias e inferiores (entre **4º e 6º lugar**) com Extremoz e Ceará-Mirim.

Embora tenha registrado momentos pontuais de recuperação no ranking, esses avanços não se sustentaram nas edições seguintes. Nos testes de tendência, essa falta de regularidade se reflete sobretudo em **Ciências Humanas**, evidenciando um comportamento menos estável quando comparado ao de Natal, Parnamirim e São Gonçalo do Amarante.

Os indicadores estatísticos mostram que Macaíba apresenta as tendências de crescimento menos expressivas da região na maior parte das áreas. Ocupa as últimas posições nas duas métricas em **Ciências da Natureza** (τ = 0,456 e **1,92 ponto/ano**), possui a menor inclinação de Sen em **Linguagens e Códigos** (**2,02 pontos/ano**, com τ = 0,485) e o menor crescimento estimado em **Matemática** (**2,03 pontos/ano**, empatado com Ceará-Mirim em τ = 0,397). **Redação** representa seu cenário relativamente mais favorável (τ = 0,456, 4º lugar), embora com a menor inclinação (**7,77 pontos/ano**). No resultado **Geral**, registra os menores valores da região (τ = 0,632 e **2,81 pontos/ano**), reforçando a dificuldade em acompanhar o ritmo dos demais municípios.""",

    'Ceará-Mirim': """**Síntese do desempenho:** Apresenta **inconstância** ao longo da série histórica (2009–2025), marcada por altos e baixos semelhantes aos de Extremoz e por uma perda gradual de posições até ocupar a **6ª colocação** nos anos mais recentes.

Os resultados estatísticos mostram tendências positivas, porém com intensidade de crescimento inferior à da maior parte dos municípios analisados. Em **Ciências da Natureza**, registra Kendall de $0,471$ e a menor inclinação de Sen da região (**1,80 ponto/ano**), indicando um ritmo de evolução mais lento. Em **Linguagens e Códigos**, apresenta τ = 0,559 e crescimento de **2,23 pontos/ano**, ficando à frente apenas de Macaíba.

Em **Matemática**, apesar do Kendall de $0,397$ (empatado com Macaíba), alcança a quarta posição regional na inclinação de Sen (**2,42 pontos/ano**). **Redação** demonstra um cenário relativamente melhor, com crescimento de **8,29 pontos/ano** (4ª posição nessa métrica), embora seu Kendall de $0,441$ indique menor consistência. No resultado **Geral**, apresenta τ = 0,662 e inclinação de Sen de **3,26 pontos/ano**, superando apenas Macaíba nas duas medidas.""",
}

OPCOES_DISCIPLINAS = [
    'Geral',
    'Ciências da Natureza',
    'Ciências Humanas',
    'Linguagens e Códigos',
    'Matemática',
    'Redação',
]

PROPORCAO_COLUNAS = [5, 2]  # Conteúdo principal | Painel explicativo
DISCIPLINAS_TENDENCIA = OPCOES_DISCIPLINAS

TEXTOS_EXPLICATIVOS = {
    'temporal': (
        'O que esta análise mostra',
        """
Mostra como a **nota média** dos participantes de cada município mudou ao longo dos anos.

Cada linha é um município: linhas que **sobem** indicam melhora no desempenho e linhas que **descem** indicam queda.

Use o filtro de disciplina para ver a média **Geral** ou de uma prova específica, e o intervalo de anos para ampliar ou reduzir o período.
""",
    ),
    'ranking': (
        'O que esta análise mostra',
        """
Mostra a **posição de cada município** ano a ano em relação aos demais, com base na nota média da disciplina selecionada.

O **1º lugar** (maior média) aparece sempre no topo do gráfico. Linhas que sobem indicam ganho de posições; linhas que descem indicam queda no ranking.

Mesmo ao filtrar poucos municípios, a posição exibida continua considerando a classificação completa entre todos os municípios analisados.
""",
    ),
    'radar': (
        'O que esta análise mostra',
        """
Compara os municípios em **um único ano** (o ano de foco).

No **radar**, cada ponta é uma área do conhecimento: quanto mais longe do centro, maior a nota média do município nela.

As **métricas** à esquerda trazem a média de cada prova no ano de foco, calculada sobre todos os participantes dos microdados, e não só sobre os municípios selecionados.
""",
    ),
    'distribuicao': (
        'O que esta análise mostra',
        """
Mostra como as notas se **espalham** entre os participantes de cada município no ano de foco.

A largura do "violino" indica onde há **mais participantes** concentrados. A caixa interna marca a **mediana** e os quartis.

Formas mais alongadas indicam notas mais dispersas, ou seja, maior diferença entre os melhores e os piores resultados.
""",
    ),
    'tendencia': (
        'Como ler a tabela',
        """
Cada linha resume a série de médias anuais de um município em uma disciplina, a mesma do gráfico de linha.

- **Kendall (τ):** vai de -1 a 1 e indica se as notas tendem a subir ou descer ao longo dos anos. Perto de 1, sobem quase todo ano; perto de -1, caem; perto de 0, não há direção clara.

- **p-valor:** abaixo de 0,05, a tendência é considerada estatisticamente significativa (teste de Mann-Kendall).

- **Inclinação de Sen:** variação típica da nota por ano. É a mediana das inclinações entre todos os pares de anos, por isso é pouco afetada por anos atípicos.

- **Ângulo de Sen:** a inclinação convertida em graus (arco tangente). Positivo indica tendência de alta; negativo, de queda.

### Como o intervalo de anos influencia os resultados?

Os cálculos consideram somente os anos selecionados no filtro de intervalo. Ao ampliar ou reduzir esse período, os indicadores são recalculados e seus valores podem mudar.

Isso ocorre porque a tendência é analisada com base nas médias anuais do período escolhido. Assim, um município pode apresentar crescimento em determinado intervalo e uma tendência diferente quando analisado em um período mais amplo.

**Exemplo:** a tendência entre 2015 e 2018 pode ser diferente daquela observada entre 2015 e 2021.
""",
    ),
}

# ==============================================================================
# 3. ESTADO DA SESSÃO (SESSION STATE)
# ==============================================================================

if 'tela_ativa' not in st.session_state:
    st.session_state['tela_ativa'] = 'temporal'

FILTROS_PADRAO = {
    'filtro_intervalo_anos': (2009, 2025),
    'filtro_ano_foco': 2025,
    'filtro_cidades': [],
    'filtro_disciplina': 'Geral',
    'filtro_disciplinas_tendencia': [],
    'filtro_cidade_perfil': OPCOES_CIDADES[0],
    'filtro_materias_radar': AREAS_RADAR,
}

for chave, valor_padrao in FILTROS_PADRAO.items():
    chave_salva = f'{chave}_salvo'
    if chave_salva not in st.session_state:
        st.session_state[chave_salva] = valor_padrao
    if chave not in st.session_state:
        st.session_state[chave] = st.session_state[chave_salva]

def selecionar_tela(chave):
    st.session_state['tela_ativa'] = chave

# ==============================================================================
# 4. MODAIS (FILTROS E TUTORIAL)
# ==============================================================================

@st.dialog('Filtros da análise')
def abrir_filtros():
    tela = st.session_state['tela_ativa']

    with st.form(key='form_filtros_modal'):
        if tela in ('temporal', 'ranking', 'tendencia'):
            intervalo = st.slider(
                label='Selecione o intervalo de anos desejados',
                min_value=2009,
                max_value=2025,
                value=st.session_state['filtro_intervalo_anos_salvo'],
            )

        if tela in ('radar', 'distribuicao', 'perfil'):
            ano_foco = st.selectbox(
                label='Selecione o ano de foco',
                options=anos,
                index=anos.index(st.session_state['filtro_ano_foco_salvo']),
            )

        if tela == 'perfil':
            cidades_perfil = [c for c in OPCOES_CIDADES if c != 'Geral']
            cidade_atual = st.session_state['filtro_cidade_perfil_salvo']
            indice_atual = (
                cidades_perfil.index(cidade_atual)
                if cidade_atual in cidades_perfil
                else 0
            )

            cidade_perfil_sel = st.selectbox(
                label='Selecione o município',
                options=cidades_perfil,
                index=indice_atual,
            )
        else:
            cidades = st.multiselect(
                label='Selecione os municípios que deseja visualizar',
                options=OPCOES_CIDADES,
                default=st.session_state['filtro_cidades_salvo'],
                placeholder='Todos os municípios (ou selecione específicos)',
            )

        if tela == 'radar':
            materias_radar = st.multiselect(
                label='Selecione as matérias do radar (mínimo 3)',
                options=AREAS_RADAR,
                default=st.session_state['filtro_materias_radar_salvo'],
                placeholder='Selecione pelo menos 3 matérias',
            )

        if tela in ('temporal', 'ranking', 'distribuicao'):
            disciplina = st.selectbox(
                label='Selecione a disciplina que deseja visualizar',
                options=OPCOES_DISCIPLINAS,
                index=OPCOES_DISCIPLINAS.index(
                    st.session_state['filtro_disciplina_salvo']
                ),
            )

        if tela == 'tendencia':
            disciplinas_tend = st.multiselect(
                label='Selecione as disciplinas que deseja visualizar',
                options=DISCIPLINAS_TENDENCIA,
                default=st.session_state['filtro_disciplinas_tendencia_salvo'],
                placeholder='Todas as disciplinas (ou selecione específicas)',
            )

        aplicou = st.form_submit_button(
            label='Aplicar Filtros',
            type='primary',
            use_container_width=True,
        )

    if aplicou:
        if tela == 'radar' and len(materias_radar) < 3:
            st.error('Selecione pelo menos 3 matérias para formar o gráfico de radar.')
            return

        if tela in ('temporal', 'ranking', 'tendencia'):
            st.session_state['filtro_intervalo_anos_salvo'] = intervalo
        if tela in ('radar', 'distribuicao', 'perfil'):
            st.session_state['filtro_ano_foco_salvo'] = ano_foco
        if tela == 'perfil':
            st.session_state['filtro_cidade_perfil_salvo'] = cidade_perfil_sel
        else:
            st.session_state['filtro_cidades_salvo'] = cidades
        if tela == 'radar':
            st.session_state['filtro_materias_radar_salvo'] = materias_radar
        if tela in ('temporal', 'ranking', 'distribuicao'):
            st.session_state['filtro_disciplina_salvo'] = disciplina
        if tela == 'tendencia':
            st.session_state['filtro_disciplinas_tendencia_salvo'] = disciplinas_tend
        st.rerun()

@st.dialog('Tutorial Dashboard ENEM', width='large')
def abrir_tutorial():
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('### 1. Filtros')
        st.markdown("""
- **Ano de Foco:** Define o ano analisado nos gráficos de **Radar**, **Violino** e nas **Métricas**;
- **Intervalo de Anos:** Define o período temporal do gráfico de Linha e da tabela de Kendall e Sen;
- **Municípios:** Escolher as cidades para comparar;
- **Disciplina:** Alterne entre disciplinas específicas ou a média **Geral**.
- *Lembre-se de clicar em **Aplicar Filtros** para atualizar!*
        """)

    with col2:
        st.markdown('### 2. Gráficos Interativos')
        st.markdown("""
- **Gráfico de Linha:** Acompanhe o crescimento ou queda das médias ao longo do tempo.
- **Radar:** Compare o desempenho relativo em cada área de conhecimento em um ano específico.
- **Violino:** Analise a dispersão e concentração das notas dos alunos em um ano específico.
- **Kendall e Sen:** Tabela que mostra se a nota de cada município tende a subir ou cair ao longo dos anos.
        """)

# ==============================================================================
# 5. CABEÇALHO E NAVEGAÇÃO
# ==============================================================================

with st.container(border=True, key='item_header'):
    # Linha 1: Título
    st.title('Análise Temporal das Notas do ENEM')

    # Linha 2: Caption em largura total
    st.caption("""
        Esse dashboard foi desenvolvido para analisar o desempenho dos alunos de alguns dos municípios que fazem parte da Grande Natal no ENEM ao longo do tempo,
        permitindo comparações entre diferentes municípios e disciplinas.
        Esse projeto é desenvolvido por alunos do curso técnico em informática do IFRN como projeto de conclusão de curso.
        Os filtros disponíveis no botão **Filtros** variam de acordo com a tela selecionada. Para mais ajuda, clique no botão **Tutorial**.
        """)

    st.markdown('---')

    # 6 abas | espaço | Filtros | Tutorial
    c1, c2, c3, c4, c5, c6, _, c_filtro, c_tut = st.columns(
        [1.0, 1.0, 1.0, 1.2, 1.0, 1.1, 0.15, 0.75, 0.75]
    )

    for coluna, (chave, rotulo) in zip(
        [c1, c2, c3, c4, c5, c6], TELAS.items()
    ):
      ativa = st.session_state['tela_ativa'] == chave
      coluna.button(
          rotulo,
          key=f'btn_{chave}',
          use_container_width=True,
          type='primary' if ativa else 'secondary',
          on_click=selecionar_tela,
          args=(chave,),
      )

    with c_filtro:
        if st.button('Filtros', icon=':material/filter_alt:', use_container_width=True):
            abrir_filtros()

    with c_tut:
        if st.button('Tutorial', icon=':material/help_outline:', use_container_width=True):
            abrir_tutorial()

# ==============================================================================
# 6. COMPONENTES AUXILIARES E LEITURA DOS FILTROS ATIVOS
# ==============================================================================

def painel_explicativo(chave, altura='content'):
    titulo, texto = TEXTOS_EXPLICATIVOS[chave]
    with st.container(border=True, key='item_explicativo', height=altura):
        st.markdown(f'**{titulo}**')
        st.markdown(texto)

def aplicar_fundo_transparente(fig):
    """Remove o fundo padrão do Plotly para destacar a cor do card."""
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
    )
    return fig

ano_inicio, ano_fim = st.session_state['filtro_intervalo_anos_salvo']
ano_de_foco = st.session_state['filtro_ano_foco_salvo']
cidades_selecionadas = st.session_state['filtro_cidades_salvo']
materias_radar_selecionadas = st.session_state['filtro_materias_radar_salvo']
disciplina_selecionada = st.session_state['filtro_disciplina_salvo']
cidade_perfil = st.session_state['filtro_cidade_perfil_salvo']
disciplinas_tendencia_selecionadas = st.session_state['filtro_disciplinas_tendencia_salvo']

# ==============================================================================
# 7. TELAS DO DASHBOARD
# ==============================================================================

def tela_temporal():
    st.subheader('Exibição temporal')
    col_principal, col_explicacao = st.columns(PROPORCAO_COLUNAS, gap='large')

    with col_principal:
        with st.container(border=True, key='item_temporal'):
            anos_selecionados = list(range(ano_inicio, ano_fim + 1))
            grafico_linha = CriarGrafico.linha(
                cidades=cidades_selecionadas,
                anos=anos_selecionados,
                materia=disciplina_selecionada,
            )
            aplicar_fundo_transparente(grafico_linha)
            st.plotly_chart(grafico_linha, use_container_width=True)

    with col_explicacao:
        painel_explicativo('temporal')

def tela_radar():
    st.subheader('Exibição Radar')
    col_principal, col_explicacao = st.columns(PROPORCAO_COLUNAS, gap='large')

    with col_principal:
        with st.container(border=True, key='item_radar'):
            disciplinas_provas = [
                'Ciências da Natureza',
                'Ciências Humanas',
                'Linguagens e Códigos',
                'Matemática',
                'Redação',
                'Município da Prova',
            ]
            dados_ano_selec = Dados.ler_ano(
                ano_de_foco,
                columns=disciplinas_provas,
            )
            estatistica_ano_selec = Dados.estatistica(dados_ano_selec)

            medias_municipais = Dados.medias_por_municipio(
                cidades=cidades_selecionadas,
                ano=ano_de_foco,
            )

            col_metricas, col_radar = st.columns([1, 3])

            with col_metricas:
                for nome in [
                    'Linguagens e Códigos',
                    'Ciências Humanas',
                    'Matemática',
                    'Ciências da Natureza',
                    'Redação',
                ]:
                    st.metric(
                        label=f'Média {nome}',
                        value=estatistica_ano_selec[nome]['media'],
                    )

            with col_radar:
                grafico_radar = CriarGrafico.radar(
                    medias_por_municipio=medias_municipais,
                    ano=ano_de_foco,
                    materias=materias_radar_selecionadas,
                )
                grafico_radar.update_layout(
                    margin=dict(l=40, r=40, t=40, b=40),
                    height=550,
                )
                aplicar_fundo_transparente(grafico_radar)
                st.plotly_chart(grafico_radar, use_container_width=True)

    with col_explicacao:
        painel_explicativo('radar')

def tela_distribuicao():
    st.subheader('Distribuição das Notas')
    col_principal, col_explicacao = st.columns(PROPORCAO_COLUNAS, gap='large')

    with col_principal:
        with st.container(border=True, key='item_distribuicao'):
            grafico_violino = CriarGrafico.violino(
                cidades=cidades_selecionadas,
                ano=ano_de_foco,
                disciplina=disciplina_selecionada,
            )
            aplicar_fundo_transparente(grafico_violino)
            st.plotly_chart(grafico_violino, use_container_width=True)

    with col_explicacao:
        painel_explicativo('distribuicao')

def tela_ranking():
    st.subheader('Ranking anual por município')
    col_principal, col_explicacao = st.columns(PROPORCAO_COLUNAS, gap='large')

    with col_principal:
        with st.container(border=True, key='item_ranking'):
            anos_selecionados = list(range(ano_inicio, ano_fim + 1))
            grafico_ranking = CriarGrafico.ranking(
                cidades=cidades_selecionadas,
                anos=anos_selecionados,
                materia=disciplina_selecionada,
            )
            aplicar_fundo_transparente(grafico_ranking)
            st.plotly_chart(grafico_ranking, use_container_width=True)

    with col_explicacao:
        painel_explicativo('ranking')

def tela_tendencia():
    st.subheader('Tendência das notas: Kendall e Sen')
    col_principal, col_explicacao = st.columns(PROPORCAO_COLUNAS, gap='large')
    ALTURA_CARD = 600

    with col_principal:
        with st.container(border=True, key='item_tendencia', height=ALTURA_CARD):
            anos_selecionados = list(range(ano_inicio, ano_fim + 1))

            if len(anos_selecionados) < 3:
                st.info(
                    'Selecione um intervalo de pelo menos 3 anos nos filtros '
                    'para calcular a tendência (Kendall e Sen).'
                )
            else:
                medias = Dados.media_materias_por_cidade_ano(
                    cidades=cidades_selecionadas,
                    anos=anos_selecionados,
                )

                if medias.empty:
                    st.info('Nenhum dado encontrado para os filtros selecionados.')
                else:
                    disciplinas_exibir = (
                        disciplinas_tendencia_selecionadas
                        if disciplinas_tendencia_selecionadas
                        else DISCIPLINAS_TENDENCIA
                    )

                    linhas = []
                    for municipio, grupo in medias.groupby('Município'):
                        anos_do_municipio = grupo['Ano'].astype(int)
                        for disciplina in disciplinas_exibir:
                            notas = grupo[disciplina]
                            tau, p_valor = Dados.kendall(anos_do_municipio, notas)
                            linhas.append({
                                'Município': municipio,
                                'Disciplina': disciplina,
                                'Kendall (τ)': tau,
                                'p-valor': p_valor,
                                'Inclinação de Sen (pts/ano)': Dados.inclinacao_sen(
                                    anos_do_municipio, notas
                                ),
                            })

                    df_resultado = pd.DataFrame(linhas)

                    def destacar_p_valor(row):
                        if pd.notna(row['p-valor']) and row['p-valor'] > 0.05:
                            return ['background-color: rgba(255, 75, 75, 0.16)'] * len(row)
                        return [''] * len(row)

                    df_estilizado = df_resultado.style.apply(destacar_p_valor, axis=1)

                    st.dataframe(
                        df_estilizado,
                        use_container_width=True,
                        hide_index=True,
                        height=ALTURA_CARD - 45,
                        column_config={
                            'Kendall (τ)': st.column_config.NumberColumn(format='%.3f'),
                            'p-valor': st.column_config.NumberColumn(format='%.4f'),
                            'Inclinação de Sen (pts/ano)': st.column_config.NumberColumn(
                                format='%.2f'
                            ),
                        },
                    )

    with col_explicacao:
        painel_explicativo('tendencia', altura=ALTURA_CARD)

def tela_perfil():
    st.subheader(f'Perfil do Município: {cidade_perfil} ({ano_de_foco})')

    anos_serie = list(range(ano_inicio, ano_fim + 1))
    medias_serie = Dados.media_materias_por_cidade_ano(
        cidades=[cidade_perfil],
        anos=anos_serie,
    )
    medias_ano_foco = Dados.medias_por_municipio(
        cidades=[cidade_perfil],
        ano=ano_de_foco,
    )

    colunas_areas = [
        'Ciências da Natureza',
        'Ciências Humanas',
        'Linguagens e Códigos',
        'Matemática',
        'Redação',
    ]
    materias_ordem = ['Geral'] + colunas_areas

    if not medias_ano_foco.empty:
        areas_presentes = [c for c in colunas_areas if c in medias_ano_foco.columns]
        if areas_presentes:
            medias_ano_foco = medias_ano_foco.copy()
            medias_ano_foco['Geral'] = medias_ano_foco[areas_presentes].mean(axis=1)

    # --- BLOCO SUPERIOR: Relatório analítico à esquerda | Gráfico do município à direita ---
    col_relatorio, col_grafico = st.columns([1.15, 1], gap='large')

    with col_relatorio:
        with st.container(border=True, key='item_perfil_texto', height=374):
            st.markdown(f'### Relatório Analítico — {cidade_perfil}')
            texto_cidade = TEXTOS_MUNICIPIOS.get(
                cidade_perfil,
                'Selecione um município nos filtros para visualizar o relatório.',
            )
            st.markdown(texto_cidade)

    with col_grafico:
        with st.container(border=True, key='item_perfil_grafico'):
            grafico_cidade = CriarGrafico.linha(
                cidades=[cidade_perfil],
                anos=anos_serie,
                materia='Geral',
            )
            grafico_cidade.update_layout(
                height=340,
                showlegend=True,
                legend=dict(
                    orientation='h',
                    yanchor='bottom',
                    y=1.02,
                    xanchor='right',
                    x=1,
                    title_text='',
                ),
                title=f'Evolução da Média Geral — {cidade_perfil} ({ano_inicio}–{ano_fim})',
            )
            aplicar_fundo_transparente(grafico_cidade)
            st.plotly_chart(grafico_cidade, use_container_width=True)

    # --- BLOCO INFERIOR: Cartões compactos de indicadores por área ---
    st.markdown(f'#### Indicadores por Área ({ano_inicio}–{ano_fim} | Foco em {ano_de_foco})')
    cols = st.columns(6, gap='small')

    for col, materia in zip(cols, materias_ordem):
        with col:
            with st.container(border=True, key=f'item_perfil_{materia}'):
                st.markdown(f'**{materia}**')

                media_valor = 'N/A'
                if not medias_ano_foco.empty and materia in medias_ano_foco.columns:
                    serie_m = medias_ano_foco[materia].dropna()
                    if not serie_m.empty:
                        media_valor = f'{serie_m.iloc[0]:.2f}'

                tau_txt, p_txt, sen_txt = 'N/A', 'N/A', 'N/A'
                if not medias_serie.empty:
                    grupo_cid = medias_serie[medias_serie['Município'] == cidade_perfil]
                    if len(grupo_cid) >= 3 and materia in grupo_cid.columns:
                        anos_x = grupo_cid['Ano'].astype(int)
                        notas_y = grupo_cid[materia]
                        tau, p_val = Dados.kendall(anos_x, notas_y)
                        sen = Dados.inclinacao_sen(anos_x, notas_y)

                        tau_txt = f'{tau:.3f}' if pd.notna(tau) else 'N/A'
                        p_txt = f'{p_val:.4f}' if pd.notna(p_val) else 'N/A'
                        sen_txt = f'{sen:+.2f}' if pd.notna(sen) else 'N/A'

                        if p_txt != 'N/A' and p_val > 0.05:
                            p_txt += '  \n :red[**:material/warning: Não Significativo**]'

                st.metric(label=f'Média {ano_de_foco}', value=media_valor)
                st.caption(
                    f'**Kendall (τ):** {tau_txt}  \n'
                    f'**Sen:** {sen_txt} pts/ano  \n'
                    f'**p-valor:** {p_txt}'
                )

# ==============================================================================
# 8. RENDERIZAÇÃO DA TELA ATIVA
# ==============================================================================

RENDERIZADORES = {
    'temporal': tela_temporal,
    'ranking': tela_ranking,
    'radar': tela_radar,
    'distribuicao': tela_distribuicao,
    'perfil': tela_perfil,
    'tendencia': tela_tendencia,
}

RENDERIZADORES[st.session_state['tela_ativa']]()

# ==============================================================================
# 9. RODAPÉ
# ==============================================================================

st.markdown('---')
st.markdown(
    """
    <div style="text-align: center; font-size: 0.85rem; opacity: 0.85; padding-bottom: 1rem; line-height: 1.6;">
        <strong>Análise Temporal Notas do ENEM</strong> — Projeto de Conclusão de Curso (IFRN)<br>
        <strong>Alunos:</strong> Kaio Emidio Fernandes Evangelista e Vinícius Gabriel Palhares do Nascimento<br>
        <strong>Orientador:</strong> João Freire Dantas Neto
    </div>
    """,
    unsafe_allow_html=True,
)
