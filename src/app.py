import pandas as pd
import plotly.express as px
import streamlit as st

from src.llm import ask_openrouter
from src.metrics import (
    receita_por_mes,
    receita_total,
    ticket_medio,
    total_pedidos,
)


@st.cache_data
def load_data():
    return pd.read_csv("data_processed/sales_clean.csv", sep=";", decimal=",")


def top_cidades_vendas(df: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    city_col = next((c for c in ("cidade", "municipio", "city") if c in df.columns), None)
    value_col = next(
        (c for c in ("receita", "valor_total", "valor", "total") if c in df.columns),
        None,
    )
    if city_col is None or value_col is None:
        return pd.DataFrame(columns=["cidade", "receita"])

    grouped = (
        df.groupby(city_col, as_index=False)[value_col]
        .sum()
        .rename(columns={city_col: "cidade", value_col: "receita"})
        .sort_values("receita", ascending=False)
        .head(top_n)
        .sort_values("receita", ascending=True)
    )
    return grouped


def render_dashboard(filtered_df: pd.DataFrame):
    data = receita_por_mes(filtered_df)
    top_cities = top_cidades_vendas(filtered_df, top_n=5)

    revenue_panel, secondary_panel = st.columns([1.65, 1])
    revenue_panel.metric(
        ":violet-badge[:material/paid: Receita total]",
        f"R$ {receita_total(filtered_df):,.2f}",
        border=True,
        height=280,
        chart_data=data["receita"],
        chart_type="area",
        delta_color="violet",
    )
    with secondary_panel:
        st.metric(
            ":blue-badge[:material/receipt_long: Pedidos]",
            total_pedidos(filtered_df),
            border=True,
            height=132,
        )
        st.metric(
            ":green-badge[:material/bar_chart: Ticket médio]",
            f"R$ {ticket_medio(filtered_df):,.2f}",
            border=True,
            height=132,
        )
    st.space("small")

    fig = px.line(data, x="mes", y="receita", markers=True)
    fig.update_traces(
        line={"color": "#cba6f7", "width": 3},
        marker={"color": "#b4befe", "size": 7},
        fill="tozeroy",
        fillcolor="rgba(203, 166, 247, 0.08)",
    )
    fig.update_layout(
        height=380,
        margin={"l": 20, "r": 20, "t": 20, "b": 16},
        hovermode="x unified",
        xaxis_title=None,
        yaxis_title=None,
    )
    fig.update_yaxes(tickprefix="R$ ", tickformat="~s")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/show_chart: Receita por mês")
            st.badge("Mensal", color="blue")

        st.plotly_chart(
            fig,
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": False},
        )

    st.space("small")

    with st.container(border=True):
        with st.container(
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.subheader(":material/location_city: Top 5 cidades que mais vendem")
            st.badge("Ranking", color="violet")

        if top_cities.empty:
            st.info(
                "Não foi possível gerar o ranking: verifique se o CSV possui colunas "
                "de cidade (`cidade`) e valor/receita (`receita` ou `valor`)."
            )
        else:
            fig_cities = px.bar(
                top_cities,
                x="receita",
                y="cidade",
                orientation="h",
                text="receita",
            )
            fig_cities.update_traces(
                marker_color="#cba6f7",
                texttemplate="R$ %{text:,.2f}",
                textposition="outside",
                cliponaxis=False,
            )
            fig_cities.update_layout(
                height=340,
                margin={"l": 20, "r": 90, "t": 20, "b": 16},
                hovermode="y unified",
                xaxis_title=None,
                yaxis_title=None,
            )
            fig_cities.update_xaxes(tickprefix="R$ ", tickformat="~s")

            st.plotly_chart(
                fig_cities,
                width="stretch",
                config={"displayModeBar": False, "scrollZoom": False},
            )


def data_chat(df: pd.DataFrame | None = None):
    target_df = df if df is not None else load_data()
    st.markdown(
        """
        <style>
        [data-testid="stChatMessage"] p { font-size: 1.15rem; line-height: 1.7; }
        [data-testid="stChatInput"] textarea { font-size: 1.1rem; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.title(":material/forum: :violet[Converse com os dados]", anchor=False)
    st.caption("Pergunte sobre os indicadores calculados no painel.")

    messages = st.session_state.setdefault("data_chat_messages", [])
    for message in messages:
        with st.chat_message(message["role"], avatar=message.get("avatar")):
            st.write(message["content"])

    if question := st.chat_input(
        "Faça uma pergunta sobre os dados",
        submit_mode="disable",
    ):
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant", avatar=":material/robot_2:"):
            with st.spinner("Consultando os dados..."):
                answer = ask_openrouter(question, target_df)
            st.write(answer)
        messages.append(
            {"role": "assistant", "content": answer, "avatar": ":material/robot_2:"}
        )


def main():
    st.set_page_config(
        page_title="DataPilot",
        page_icon=":material/bar_chart:",
        layout="wide",
    )

    df = load_data()

    nav_options = ["painel", "chat"]
    nav_labels = {
        "painel": ":material/space_dashboard: Painel",
        "chat": ":material/forum: Chat com os dados",
    }

    with st.sidebar:
        st.markdown(
            """
            <style>
            [data-testid="stSidebar"] [data-testid="stSegmentedControl"] > div {
                display: flex;
                flex-direction: column;
                gap: 0.45rem;
                width: 100%;
            }
            [data-testid="stSidebar"] [data-testid="stSegmentedControl"] button {
                width: 100%;
                min-height: 2.6rem;
                justify-content: flex-start;
                padding: 0.5rem 0.75rem;
                border-radius: 0.65rem;
                box-sizing: border-box;
            }
            </style>
            """,
            unsafe_allow_html=True,
        )

        page = st.segmented_control(
            "Navegação",
            options=nav_options,
            format_func=lambda k: nav_labels[k],
            default="painel",
            selection_mode="single",
            key="nav_page",
        )
        if not page:
            page = "painel"

        categories = st.pills(
            "Categorias",
            sorted(df["categoria"].unique()),
            selection_mode="multi",
            width="stretch",
            key="categories",
        )

    filtered_df = df[df["categoria"].isin(categories)] if categories else df

    badge_text = "Painel de vendas" if page == "painel" else "Chat com os dados"
    badge_icon = ":material/space_dashboard:" if page == "painel" else ":material/forum:"

    with st.container(
        horizontal=True,
        horizontal_alignment="distribute" if page == "painel" else "right",
        vertical_alignment="center",
    ):
        if page == "painel":
            with st.container(gap="xxsmall"):
                st.title(":material/space_dashboard: :violet[DataPilot]", anchor=False)
                st.caption("Visão consolidada das vendas por categoria e período")
        st.badge(badge_text, icon=badge_icon, color="violet")
    st.space("small")

    if page == "painel":
        render_dashboard(filtered_df)
    else:
        data_chat(filtered_df)


if __name__ == "__main__":
    main()
