from processamento_de_dados.Dados import Dados
from processamento_de_dados.Filtrar import Filtrar
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

class CriarGrafico:
    @staticmethod
    def linha(
        cidades: list,
        anos: list,
        materia: str = 'Geral',
        incluir_media_cidades: bool = True,
    ):
        medias_gerais = Dados.media_materias_por_cidade_ano(
            cidades=cidades, anos=anos
        )

        if medias_gerais.empty:
            return px.line(title='Nenhum dado encontrado')

        figura = px.line(
            medias_gerais,
            x='Ano',
            y=materia,
            color='Município',
            line_group='Município',
            markers=True,
            labels={
                'Ano': 'Ano',
                materia: f'Nota média ({materia})',
                'Município': 'Município',
            },
            title=f'Média das notas por município e ano - {materia}',
        )

        if incluir_media_cidades:
            todas_cidades = Dados.media_materias_por_cidade_ano(
                cidades=[], anos=anos
            )
            todas_cidades = todas_cidades[
                todas_cidades['Município'] != 'Geral'
            ]

            if not todas_cidades.empty and materia in todas_cidades.columns:
                media_todas = (
                    todas_cidades.groupby('Ano', as_index=False)[materia]
                    .mean()
                    .round(2)
                )

                figura.add_trace(
                    go.Scatter(
                        x=media_todas['Ano'],
                        y=media_todas[materia],
                        mode='lines+markers',
                        name='Média das cidades',
                        line=dict(
                            dash='dash',
                            width=2.5,
                            color='#8C96A5',
                        ),
                        marker=dict(size=6, symbol='diamond'),
                        hovertemplate='%{y:.2f}',
                    )
                )

        figura.update_xaxes(type='category')
        figura.update_layout(hovermode='x unified')

        return figura

    @staticmethod
    def radar(
        medias_por_municipio: pd.DataFrame,
        ano: int,
        materias: list | None = None,
    ):
        if materias is not None:
            colunas_validas = [
                m for m in materias if m in medias_por_municipio.columns
            ]
            if len(colunas_validas) < 3:
                return px.line_polar(
                    title='Selecione pelo menos 3 matérias para exibir o gráfico de radar'
                )
            medias_por_municipio = medias_por_municipio[
                ['Município'] + colunas_validas
            ]

        medias_por_materia = medias_por_municipio.melt(
            id_vars='Município',
            var_name='Matéria',
            value_name='Nota',
        )

        if medias_por_materia.empty:
            figura = px.line_polar(title=f'Sem dados para o ano {ano}')
            return figura

        figura = px.line_polar(
            medias_por_materia,
            r='Nota',
            theta='Matéria',
            color='Município',
            markers=True,
            line_close=True,
            title=f'Comparativo das áreas de conhecimento em {ano}',
            labels={
                'Nota': 'Nota média',
                'Matéria': 'Área de conhecimento',
                'Município': 'Município',
            },
        )

        menor_nota = medias_por_materia['Nota'].min()
        maior_nota = medias_por_materia['Nota'].max()

        limite_inferior = max(0, menor_nota - 10)
        limite_superior = min(1000, maior_nota + 10)

        # Configuração do zoom e da cor dos números da escala
        figura.update_polars(
            radialaxis=dict(
                visible=True,
                range=[limite_inferior, limite_superior],
                tickfont=dict(
                    color='black',
                    size=12,
                ),
                tickangle=45,
            )
        )

        figura.update_layout(
            height=500,
            autosize=True,
        )

        return figura

    @staticmethod
    def violino(cidades: list, disciplina: str, ano: int):
        disciplinas_provas = [
            'Ciências da Natureza',
            'Ciências Humanas',
            'Linguagens e Códigos',
            'Matemática',
            'Redação',
        ]
        colunas_necessarias = disciplinas_provas + ['Município da Prova']

        # 1. Carrega somente as colunas necessárias para o gráfico
        df = Dados.ler_ano(ano, columns=colunas_necessarias)

        # 2. Filtra pelas cidades e notas objetivas válidas
        df = Dados.filtrar_alunos_por_notas_objetivas(
            Filtrar.filtrar_cidade(cidades, df)
        )
        df = Dados.tratar_zeros_redacao_como_ausentes(df)

        # 3. Mapeia os códigos de município para seus nomes
        df['Município'] = df['Município da Prova'].map(
            Filtrar.codigo_para_municipio()
        )

        # --- CASO ESPECIAL: Se for 'Geral', calcula a média geral de cada aluno ---
        if disciplina == 'Geral':
            for col in disciplinas_provas:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            df['Geral'] = df[disciplinas_provas].mean(axis=1)
        else:
            df[disciplina] = pd.to_numeric(df[disciplina], errors='coerce')

        # 4. Remove linhas sem município ou sem nota na métrica escolhida
        df_filtrado = df.dropna(subset=['Município', disciplina]).copy()
        df_filtrado = df_filtrado[df_filtrado[disciplina].ne(0)]

        if df_filtrado.empty:
            figura = px.violin(
                title=f"Sem dados para '{disciplina}' no ano {ano}"
            )
            return figura

        # 5. Criação do gráfico de violino
        figura = px.violin(
            df_filtrado,
            x='Município',
            y=disciplina,
            color='Município',
            box=True,
            title=f'Distribuição das notas ({disciplina}) por município em {ano}',
            labels={
                disciplina: 'Nota',
                'Município': 'Município da Prova',
            },
        )

        # 6. Cálculo e aplicação do zoom automático
        min_nota = df_filtrado[disciplina].min()
        max_nota = df_filtrado[disciplina].max()

        limite_inferior = max(0, min_nota - 10)
        limite_superior = min(1000, max_nota + 10)

        figura.update_yaxes(
            range=[limite_inferior, limite_superior], showspikes=False
        )
        figura.update_xaxes(showspikes=False)

        # 7. Ajustes de layout
        figura.update_layout(
            height=500,
            autosize=True,
            showlegend=False,
        )

        return figura

    @staticmethod
    def ranking(cidades: list, anos: list, materia: str = 'Geral'):
        # Busca todos os municípios para calcular a posição real no ranking antes de filtrar
        medias_gerais = Dados.media_materias_por_cidade_ano(
            cidades=[], anos=anos
        )

        if medias_gerais.empty:
            return px.line(title='Nenhum dado encontrado')

        medias_validas = medias_gerais.dropna(subset=[materia]).copy()

        if medias_validas.empty:
            return px.line(title=f'Sem dados para ranking em {materia}')

        # Calcula a posição em cada ano (maior nota = 1º lugar)
        medias_validas['Posição'] = (
            medias_validas.groupby('Ano')[materia]
            .rank(ascending=False, method='min')
            .astype(int)
        )

        # Aplica o filtro de municípios após calcular o ranking
        if cidades:
            medias_validas = medias_validas[
                medias_validas['Município'].isin(cidades)
            ]

        if medias_validas.empty:
            return px.line(
                title='Nenhum dado encontrado para os municípios selecionados'
            )

        figura = px.line(
            medias_validas,
            x='Ano',
            y='Posição',
            color='Município',
            line_group='Município',
            markers=True,
            custom_data=[materia],
            labels={
                'Ano': 'Ano',
                'Posição': 'Posição no Ranking',
                'Município': 'Município',
            },
            title=f'Ranking das notas por município e ano - {materia}',
        )

        figura.update_traces(
            line=dict(width=3),
            marker=dict(size=9),
            hovertemplate='%{y}º lugar (Média: %{customdata[0]:.2f})<extra></extra>',
        )

        figura.update_xaxes(type='category')
        figura.update_yaxes(
            autorange='reversed',  # Mantém o 1º lugar no topo
            dtick=1,               # Força apenas posições inteiras
            ticksuffix='º',
        )
        figura.update_layout(
            hovermode='x unified',
            height=500,
            autosize=True,
        )

        return figura