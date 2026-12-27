from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import networkx as nx
from core.analysis import load_and_score, account_summary, detect_chains

ROOT=Path(__file__).parent
st.set_page_config(page_title="TRACE Lite | QUATATHON 2027",page_icon="🔎",layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.6rem;max-width:1500px}
[data-testid="stAppViewContainer"]{background:linear-gradient(135deg,#08111f,#101b2c)}
[data-testid="stMetric"]{background:#14243a;padding:14px;border:1px solid #263c59;border-radius:12px}
h1,h2,h3{letter-spacing:-.03em}
</style>""",unsafe_allow_html=True)
st.title("TRACE Lite")
st.caption("TRANSACTION RISK ANALYSIS & CONNECTION EXPLORER · QUATATHON 2027 · CASE 2")
st.info("Аналитическая система поддержки расследований. Risk score указывает на необходимость проверки, но не доказывает нарушение и не является вероятностью мошенничества.")
uploaded=st.sidebar.file_uploader("Загрузить транзакции CSV",type=["csv"])
source=uploaded if uploaded is not None else ROOT/"data"/"transactions.csv"
try:
    df,validation=load_and_score(source)
except Exception as e:
    st.error(f"Не удалось обработать CSV: {e}")
    st.stop()
pages=["Обзор","Транзакции и риск","Аккаунты","Граф переводов","Цепочки","Методология"]
page=st.sidebar.radio("Раздел",pages)
st.sidebar.caption(f"Проверка данных: {'OK' if validation['valid'] else 'есть замечания'}")
if not validation["valid"]:
    for issue in validation["issues"]: st.sidebar.warning(issue)
    st.error("Исправьте ошибки CSV или загрузите корректный файл, прежде чем продолжить анализ.")
    st.stop()
if page=="Обзор":
    st.header("Панель мониторинга")
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Транзакции",f"{len(df):,}")
    c2.metric("Аккаунты",f"{pd.unique(df[['sender_account','receiver_account']].values.ravel()).size:,}")
    c3.metric("Высокий риск",int((df.risk_level=="High").sum()))
    c4.metric("Сумма переводов",f"{df.amount.sum():,.0f}")
    a,b=st.columns(2)
    with a:
        st.subheader("Распределение риска")
        st.plotly_chart(px.histogram(df,x="risk_level",category_orders={"risk_level":["Low","Medium","High"]},color="risk_level"),use_container_width=True)
    with b:
        st.subheader("Динамика операций")
        daily=df.assign(day=df.timestamp.dt.date).groupby("day",as_index=False).agg(transactions=("transaction_id","count"),amount=("amount","sum"))
        st.plotly_chart(px.line(daily,x="day",y="transactions",markers=True),use_container_width=True)
    st.subheader("Приоритетные транзакции")
    st.dataframe(df.sort_values(["risk_score","timestamp"],ascending=[False,True])[["transaction_id","timestamp","sender_account","receiver_account","amount","risk_score","risk_level","risk_reasons"]].head(15),use_container_width=True,hide_index=True)
elif page=="Транзакции и риск":
    st.header("Исследование транзакций")
    q=st.text_input("Поиск по ID или аккаунту")
    levels=st.multiselect("Уровень риска",["Low","Medium","High"],default=["Low","Medium","High"])
    view=df[df.risk_level.isin(levels)]
    if q: view=view[view.astype(str).apply(lambda c:c.str.contains(q,case=False,na=False)).any(axis=1)]
    st.caption(f"Показано {len(view):,} операций")
    st.dataframe(view[["transaction_id","timestamp","sender_account","receiver_account","amount","channel","city","risk_score","risk_level","risk_reasons"]],use_container_width=True,hide_index=True)
    st.download_button("Скачать результаты (results.csv)",df[["transaction_id","risk_score"]].to_csv(index=False).encode("utf-8"),"results.csv","text/csv")
elif page=="Аккаунты":
    st.header("Account Intelligence")
    accounts=account_summary(df)
    selected=st.selectbox("Аккаунт",accounts.account)
    row=accounts[accounts.account==selected].iloc[0]
    c1,c2,c3,c4=st.columns(4)
    c1.metric("Account score",int(row.account_score)); c2.metric("Входящий поток",f"{row.inflow:,.0f}"); c3.metric("Исходящий поток",f"{row.outflow:,.0f}"); c4.metric("Контрагенты",int(row.counterparties))
    st.dataframe(df[(df.sender_account==selected)|(df.receiver_account==selected)].sort_values("timestamp"),use_container_width=True,hide_index=True)
    st.dataframe(accounts.sort_values("account_score",ascending=False).head(30),use_container_width=True,hide_index=True)
elif page=="Граф переводов":
    st.header("Направленный граф денежных потоков")
    min_amount=st.slider("Минимальная сумма ребра",0,int(max(1,df.amount.max())),0,step=max(1,int(df.amount.max()/100)))
    edges=df[df.amount>=min_amount].groupby(["sender_account","receiver_account"],as_index=False).amount.sum()
    G=nx.from_pandas_edgelist(edges,"sender_account","receiver_account",edge_attr="amount",create_using=nx.DiGraph)
    st.caption(f"{G.number_of_nodes()} узлов · {G.number_of_edges()} направленных связей. Толщина/сумма ребра отражает агрегированный объём.")
    if G.number_of_nodes():
        pos=nx.spring_layout(G,seed=17,k=0.8)
        edge_x=[];edge_y=[]
        for u,v in G.edges():
            edge_x += [pos[u][0],pos[v][0],None];edge_y += [pos[u][1],pos[v][1],None]
        node_x=[pos[n][0] for n in G.nodes];node_y=[pos[n][1] for n in G.nodes]
        node_frame=pd.DataFrame({"account":list(G.nodes),"x":node_x,"y":node_y})
        fig=px.scatter(node_frame,x="x",y="y",hover_name="account",labels={"x":"","y":""})
        fig.add_scatter(x=edge_x,y=edge_y,mode="lines",line=dict(width=1,color="#4b83a8"),hoverinfo="skip")
        fig.update_layout(showlegend=False,xaxis_visible=False,yaxis_visible=False)
        st.plotly_chart(fig,use_container_width=True)
    st.dataframe(edges.sort_values("amount",ascending=False).head(100),use_container_width=True,hide_index=True)
elif page=="Цепочки":
    st.header("Кандидатные цепочки движения средств")
    chains=detect_chains(df)
    st.caption("Цепочки формируются только при согласованной временной последовательности; совпадение аккаунтов само по себе не является доказательством.")
    if chains: st.dataframe(pd.DataFrame(chains),use_container_width=True,hide_index=True)
    else: st.success("По заданным критериям временно согласованные цепочки не найдены.")
elif page=="Методология":
    st.header("Объяснимая методология")
    st.markdown("""
**Transaction score (0–100)** складывается из независимых наблюдаемых сигналов:
- необычная сумма относительно только предыдущей истории отправителя;
- всплеск активности отправителя относительно предыдущего часа;
- повторяющиеся переводы той же паре;
- молодой аккаунт отправителя как слабый контекстный сигнал;
- небольшой ночной модификатор только при наличии другого сигнала.

**Account score** рассчитывается отдельно по активности, доле высокорисковых операций, концентрации контрагентов и возрастному контексту. Он не копирует максимальный transaction score.

**Ограничения:** в наборе нет подтверждённых меток нарушений. Поэтому система не заявляет accuracy, precision, recall, fraud probability или оптимальность порогов. Цепочки и циклы — постфактум-кандидаты, а не доказательство сговора. Требуется ручная проверка.
    """)
    st.write("Пороги: Low 0–39 · Medium 40–69 · High 70–100.")
st.divider()
st.caption("TRACE Lite · Explainable analytics · Human-in-the-loop · No automated enforcement")
