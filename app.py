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
    'Ceará-Mirim': '''Ceará-Mirim tem mostrado uma trajetória de queda no ranking anual das cidades analisadas. 
    No início, o município estava na quarta posição, em disputa com Macaíba e Extremoz. Com o passar dos anos, 
    seu desempenho foi se piorando em relação aos demais municípios, resultando na perda de posições até 
    atingir o último lugar do ranking. Essa evolução ressalta uma mudança crescente entre os resultados 
    de Ceará-Mirim e os das outras cidades da região metropolitana. Por isso, acompanhar sua evolução ao longo
    das edições do ENEM é fundamental para entender como o rendimento dos estudantes do município varia no período analisado. 
    Além de entender os valores de Kendall e Sen para entender se essas quedas tem valor estatistico ou não.''',

    'Natal': '''Natal é a cidade número 1 do ranking anual das cidades e por ser a capital do estado do 
    Rio Grande do Norte e por isso é esperado os melhores resultados da região, e por causa ela foi 
    escolhida como a cidade de referência para comparação com as demais cidades da região metropolitana. 
    Natal é uma cidade com uma população diversificada e uma economia em crescimento, o que pode influenciar 
    positivamente o desempenho dos estudantes no ENEM. Além disso, a cidade possui uma infraestrutura educacional 
    relativamente bem desenvolvida, com várias escolas de qualidade e programas de apoio ao ensino, o que contribui para melhores resultados acadêmicos.''',
    
    'Parnamirim': '''Parnamirim é a segunda cidade do ranking anual das cidades e 
    é uma cidade que tem mostrado um desempenho consistente no ENEM ao longo dos anos. 
    Isso ocorre pois das cidades analisadas, Parnamirim é a cidade que mais se aproxima de Natal em termos de população e infraestrutura educacional,
    além de ter uma economia em crescimento e ser próxima a Natal, o que pode proporcionar melhores oportunidades educacionais para os estudantes. 
    ''',

    'Extremoz': '''Extremoz começou a análise ocupando a quinta posição do ranking anual. 
    Contudo, com o decorrer dos anos, o município teve mudanças em sua classificação, chegando a 
    disputar colocação com Ceará-Mirim e Macaíba. Essa rivalidade mostrou-se especialmente 
    significativa na quarta posição, que registrou alternâncias entre esses municípios ao longo das edições do ENEM.
    Nos anos mais próximos, a comparação passou a se concentrar sobretudo em Macaíba, enquanto Ceará-Mirim apresentou 
    uma queda mais perceptivél.''',

    'São Gonçalo do Amarante': '''São Gonçalo do Amarante é uma cidade que tem mostrado um nível de ascenção no ranking anual das cidades analisadas, 
    saindo do último lugar e se consolidando no terceiro lugar ficando atrás apenas de Natal e Parnamirim. É perceptível que a cidade possa tem investido 
    em infraestrutura escolar, o que lhe concendeu um lugar estável no grupo com melhores resultados junto de Natal e Parnamirim. Além disso, a proximidade 
    com Natal pode proporcionar acesso a recursos educacionais adicionais, como cursos preparatórios e atividades extracurriculares, que podem influenciar positivamente 
    os resultados acadêmicos ocupando a terceira posição no ranking anual das cidades analisadas.''',

    'Macaíba': '''Macaíba começou a análise ocupando a terceira posição do ranking anual. No entanto, ao longo das edições do ENEM,
    o município teve uma trajetória marcada por oscilações, perdendo posições gradativamente e começando a disputar colocações com Extremoz 
    e Ceará-Mirim. Em determinados anos, chegou a ficar na quinta e até na sexta posição, mostrando variações em seu desempenho relativo aos demais municípios.
    Mesmo diante dessas quedas, Macaíba também registrou períodos de recuperação, nos quais logrou melhorar sua classificação. Entretanto, 
    essas melhoras nem sempre se mantiveram nos anos subsequentes, levando o município a alternar entre momentos de ascensão e de declínio no ranking. 
    Tais mudanças revelam uma trajetória menos estável quando comparada à de Natal e Parnamirim.''',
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
    'filtro_cidade_perfil': OPCOES_CIDADES[0],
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
      cidade_perfil_sel = st.selectbox(
          label='Selecione o município',
          options=OPCOES_CIDADES,
          index=OPCOES_CIDADES.index(
              st.session_state['filtro_cidade_perfil_salvo']
          ),
      )
    else:
      cidades = st.multiselect(
          label='Selecione os municípios que deseja visualizar',
          options=OPCOES_CIDADES,
          default=st.session_state['filtro_cidades_salvo'],
          placeholder='Todos os municípios (ou selecione específicos)',
      )

    if tela in ('temporal', 'ranking', 'distribuicao'):
      disciplina = st.selectbox(
          label='Selecione a disciplina que deseja visualizar',
          options=OPCOES_DISCIPLINAS,
          index=OPCOES_DISCIPLINAS.index(
              st.session_state['filtro_disciplina_salvo']
          ),
      )

    aplicou = st.form_submit_button(
        label='Aplicar Filtros',
        type='primary',
        use_container_width=True,
    )

  if aplicou:
    if tela in ('temporal', 'ranking', 'tendencia'):
      st.session_state['filtro_intervalo_anos_salvo'] = intervalo
    if tela in ('radar', 'distribuicao', 'perfil'):
      st.session_state['filtro_ano_foco_salvo'] = ano_foco
    if tela == 'perfil':
      st.session_state['filtro_cidade_perfil_salvo'] = cidade_perfil_sel
    else:
      st.session_state['filtro_cidades_salvo'] = cidades
    if tela in ('temporal', 'ranking', 'distribuicao'):
      st.session_state['filtro_disciplina_salvo'] = disciplina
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
disciplina_selecionada = st.session_state['filtro_disciplina_salvo']
cidade_perfil = st.session_state['filtro_cidade_perfil_salvo']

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
                    linhas = []
                    for municipio, grupo in medias.groupby('Município'):
                        anos_do_municipio = grupo['Ano'].astype(int)
                        for disciplina in DISCIPLINAS_TENDENCIA:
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
    st.subheader(f'{cidade_perfil} — {ano_de_foco}')

    texto_cidade = TEXTOS_MUNICIPIOS.get(cidade_perfil)
    if texto_cidade:
        with st.container(border=True):
            st.markdown(texto_cidade)

    ALTURA_CARD_PERFIL = 300
    materias_ordem = [
        'Geral',
        'Ciências da Natureza',
        'Ciências Humanas',
        'Linguagens e Códigos',
        'Matemática',
        'Redação',
    ]
    colunas_areas = [
        'Ciências da Natureza',
        'Ciências Humanas',
        'Linguagens e Códigos',
        'Matemática',
        'Redação',
    ]

    anos_serie = list(range(ano_inicio, ano_fim + 1))
    medias_serie = Dados.media_materias_por_cidade_ano(
        cidades=[cidade_perfil],
        anos=anos_serie,
    )
    medias_ano_foco = Dados.medias_por_municipio(
        cidades=[cidade_perfil],
        ano=ano_de_foco,
    )

    if not medias_ano_foco.empty:
        areas_presentes = [c for c in colunas_areas if c in medias_ano_foco.columns]
        if areas_presentes:
            medias_ano_foco = medias_ano_foco.copy()
            medias_ano_foco['Geral'] = medias_ano_foco[areas_presentes].mean(axis=1)

    for inicio_linha in (0, 3):
        cols = st.columns(3, gap='medium')
        for col, materia in zip(cols, materias_ordem[inicio_linha : inicio_linha + 3]):
            with col:
                with st.container(
                    border=True,
                    key=f'item_perfil_{materia}',
                    height=ALTURA_CARD_PERFIL,
                ):
                    st.markdown(f'**{materia}**')

                    media_valor = 'N/A'
                    if not medias_ano_foco.empty and materia in medias_ano_foco.columns:
                        serie_m = medias_ano_foco[materia].dropna()
                        if not serie_m.empty:
                            media_valor = f'{serie_m.iloc[0]:.2f}'
                    elif not medias_serie.empty and materia in medias_serie.columns:
                        linha_ano = medias_serie[
                            (medias_serie['Município'] == cidade_perfil)
                            & (medias_serie['Ano'].astype(str) == str(ano_de_foco))
                        ]
                        if not linha_ano.empty and pd.notna(linha_ano[materia].iloc[0]):
                            media_valor = f'{linha_ano[materia].iloc[0]:.2f}'

                    tau_txt = 'N/A'
                    p_txt = 'N/A'
                    sen_txt = 'N/A'

                    if not medias_serie.empty:
                        grupo_cid = medias_serie[medias_serie['Município'] == cidade_perfil]
                        if len(grupo_cid) >= 3 and materia in grupo_cid.columns:
                            anos_x = grupo_cid['Ano'].astype(int)
                            notas_y = grupo_cid[materia]
                            tau, p_val = Dados.kendall(anos_x, notas_y)
                            sen = Dados.inclinacao_sen(anos_x, notas_y)

                            tau_txt = f'{tau:.3f}' if pd.notna(tau) else 'N/A'
                            p_txt = f'{p_val:.4f}' if pd.notna(p_val) else 'N/A'
                            sen_txt = f'{sen:.2f}' if pd.notna(sen) else 'N/A'

                    m1_esq, m1_dir = st.columns(2, gap='small')
                    with m1_esq:
                        st.metric(label='Kendall (τ)', value=tau_txt)
                    with m1_dir:
                        st.metric(label='p-valor', value=p_txt)

                    m2_esq, m2_dir = st.columns(2, gap='small')
                    with m2_esq:
                        st.metric(label='Inclinação de Sen', value=sen_txt)
                    with m2_dir:
                        st.metric(label=f'Média ({ano_de_foco})', value=media_valor)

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
