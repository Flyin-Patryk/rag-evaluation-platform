from datetime import date, datetime, time, timedelta  # noqa: N999

import pandas as pd
import plotly.express as px
from sqlalchemy import case, func

import streamlit as st
from rag_project.app.database import SessionLocal
from rag_project.app.models import Chat, Documents, Evaluations

# =====================================
# CUSTOM CSS
# =====================================


def apply_statistics_style():

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    /* =====================================
       MAIN APPLICATION
    ===================================== */

    .stApp {
        background: #08090a !important;
        color: #FFFFFF !important;
        font-family: 'DM Sans', sans-serif;
    }

    [data-testid="stSidebar"] * {
        color: #F3ECFA;
    }

    [data-testid="stAppViewContainer"],
    [data-testid="stMain"] {
        background: #08090a !important;
    }

    [data-testid="stMainBlockContainer"] {
        background: transparent !important;
        padding: 2rem 2.5rem;
        max-width: 1600px;
    }

    /* =====================================
       SIDEBAR - SAME AS OTHER PAGES
    ===================================== */

    [data-testid="stSidebar"] {
        background-color: #21152F !important;
    }

    [data-testid="stSidebar"] > div {
        background-color: #21152F !important;
    }

    [data-testid="stSidebar"] * {
        color: #F3ECFA;
    }

    /* Sidebar header */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
        text-align: center;
    }

    /* Navigation container */
    [data-testid="stSidebar"] [data-testid="stRadio"] {
        width: 100%;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        width: 100%;
        gap: 12px;
    }

    /* Navigation tiles */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        box-sizing: border-box;
        width: 100%;
        min-width: 100%;
        height: 54px;
        min-height: 54px;
        display: flex;
        align-items: center;
        justify-content: flex-start;
        background-color: #2D203B;
        border: 1px solid #443253;
        border-radius: 10px;
        padding: 0 18px;
        font-size: 17px;
        font-weight: 500;
        margin: 0;
    }

    /* Hover */
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #382748;
    }

    /* Selected tile */
    [data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
        background-color: #68418A;
        border-color: #8A62AD;
    }

    /* Hide radio circles */
    [data-testid="stSidebar"] [data-testid="stRadio"] input {
        display: none;
    }

    /* Sidebar buttons */
    [data-testid="stSidebar"] [data-testid="stButton"] button[kind="secondary"] {
        background-color: #000000;
        color: #FFFFFF;
    }

    /* =====================================
       HEADINGS
    ===================================== */

    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif;
        color: #ffffff !important;
    }

    /* =====================================
       KPI CARDS
    ===================================== */

    .kpi-card {
        background: #141618 !important;
        border: 1px solid #292d2f;
        border-radius: 14px;
        padding: 22px;
        min-height: 115px;
    }

    .kpi-card.documents {
        border-left: 4px solid #08c160;
    }

    .kpi-card.today {
        border-left: 4px solid #68418A;
    }
    .kpi-card.retrieval {
        border-left: 4px solid #08c160;
    }

    .kpi-card.generation {
        border-left: 4px solid #68418A;
    }

    .kpi-card.documents-used {
        border-left: 4px solid #d1a66b;
    }

    .kpi-card.end-to-end {
        border-left: 4px solid #3995d6;
    }

    .kpi-label {
        color: #9da3a5;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 12px;
    }

    .kpi-value {
        color: #ffffff;
        font-family: 'Space Grotesk', sans-serif;
        font-size: 30px;
        font-weight: 700;
    }

    .kpi-card.faithfulness {
        border-left: 4px solid #08c160;
    }

    .kpi-card.context-relevance {
        border-left: 4px solid #68418A;
    }

    .kpi-card.answer-relevancy {
        border-left: 4px solid #3995d6;
    }

    /* =====================================
       DATAFRAME
    ===================================== */

    [data-testid="stDataFrame"] {
        border: 1px solid #292d2f;
        border-radius: 12px;
        background: #141618;
    }

    hr {
        border-color: #292d2f !important;
    }

    </style>
    """, unsafe_allow_html=True)

# =====================================
# HELPER FUNCTIONS
# =====================================

def status_label(value):

    if value is True:
        return "Success"

    if value is False:
        return "Failed"

    return "Pending"


# =====================================
# DOCUMENT STATISTICS
# =====================================

def documents_statistics():

    apply_statistics_style()

    db = SessionLocal()

    try:

        # =====================================
        # 1. KPI - DOCUMENTS
        # =====================================

        total_documents = (
            db.query(func.count(Documents.id)).scalar() or 0
        )

        today_start = datetime.combine(date.today(), time.min)
        tomorrow_start = today_start + timedelta(days=1)

        documents_today = (
            db.query(func.count(Documents.id))
            .filter(
                Documents.created_at >= today_start,
                Documents.created_at < tomorrow_start
            )
            .scalar() or 0
        )

        st.title("Documents")
        st.caption("Overview of uploaded documents and processing performance.")

        col1, col2 = st.columns(2)

        with col1:
            st.markdown(
                f"""
                <div class="kpi-card documents">
                    <div class="kpi-label">TOTAL DOCUMENTS</div>
                    <div class="kpi-value">{total_documents:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                f"""
                <div class="kpi-card today">
                    <div class="kpi-label">DOCUMENTS TODAY</div>
                    <div class="kpi-value">{documents_today:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")
        st.divider()

        # =====================================
        # 2. PROCESSING STATUS
        # =====================================

        status_columns = {
            "PDF Loading": Documents.status_load_pdf,
            "PDF Parsing": Documents.status_prase_pdf,
            "Vector Creation": Documents.status_create_vector
        }

        status_data = []

        for stage, status_column in status_columns.items():

            result = db.query(
                func.count(
                    case((status_column.is_(True), 1))
                ).label("success"),

                func.count(
                    case((status_column.is_(False), 1))
                ).label("failed"),

                func.count(
                    case((status_column.is_(None), 1))
                ).label("pending")

            ).one()

            status_data.append({
                "Stage": stage,
                "Success": result.success,
                "Failed": result.failed,
                "Pending": result.pending
            })

        df_status = pd.DataFrame(status_data)

        fig_status = px.bar(
            df_status,
            x="Stage",
            y=["Success", "Failed", "Pending"],
            barmode="group",
            labels={
                "value": "Number of documents",
                "variable": "Status",
                "Stage": "Processing Stage"
            },
            color_discrete_map={
                "Success": "#08c160",
                "Failed": "#d94b4b",
                "Pending": "#d1a66b"
            }
        )

        fig_status.update_layout(
            height=350,
            paper_bgcolor="#141618",
            plot_bgcolor="#141618",
            font_color="#aab0b2",
            margin={"l": 20, "r": 20, "t": 30, "b": 20},
            xaxis={"showgrid": False},
            yaxis={
                "gridcolor": "#292d2f",
                "zeroline": False
            },
            legend={
                "orientation": "h",
                "yanchor": "bottom",
                "y": 1.02,
                "xanchor": "right",
                "x": 1
            }
        )

        # =====================================
        # 3. AVERAGE PROCESSING TIME
        # =====================================

        time_columns = {
            "PDF Loading": Documents.time_load_pdf,
            "PDF Parsing": Documents.time_prase_pdf,
            "Vector Creation": Documents.time_create_vector
        }

        time_data = []

        for stage, time_column in time_columns.items():

            avg_time = (
                db.query(func.avg(time_column))
                .filter(time_column.isnot(None))
                .scalar()
            )

            time_data.append({
                "Stage": stage,
                "Average Time (s)": (
                    round(avg_time, 2)
                    if avg_time is not None
                    else 0
                )
            })

        df_time = pd.DataFrame(time_data)

        fig_time = px.bar(
            df_time,
            x="Stage",
            y="Average Time (s)",
            text_auto=".2f",
            color_discrete_sequence=["#08c160"]
        )

        fig_time.update_traces(
            textposition="outside"
        )

        fig_time.update_layout(
            height=350,
            paper_bgcolor="#141618",
            plot_bgcolor="#141618",
            font_color="#aab0b2",
            margin={"l": 20, "r": 20, "t": 30, "b": 20},
            showlegend=False,
            xaxis={"showgrid": False},
            yaxis={
                "title": "Seconds",
                "gridcolor": "#292d2f",
                "zeroline": False
            }
        )

        # =====================================
        # 4. CHARTS SIDE BY SIDE
        # =====================================

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Processing Status")
            st.caption("Document processing results by stage")

            st.plotly_chart(
                fig_status,
                use_container_width=True
            )

        with col2:

            st.subheader("Processing Time")
            st.caption("Average processing time by stage")

            st.plotly_chart(
                fig_time,
                use_container_width=True
            )

        st.divider()

        # =====================================
        # 5. RECENT DOCUMENTS TABLE
        # =====================================

        st.subheader("Daily Document Statistics")
        st.caption("Daily document uploads and processing performance")

        daily_data = (
            db.query(
                func.date(Documents.created_at).label("Date"),

                func.count(Documents.id).label("Documents"),

                func.sum(
                    case((Documents.status_load_pdf.is_(True), 1), else_=0)
                ).label("PDF Loading Success"),

                func.sum(
                    case((Documents.status_load_pdf.is_(False), 1), else_=0)
                ).label("PDF Loading Failed"),

                func.sum(
                    case((Documents.status_prase_pdf.is_(True), 1), else_=0)
                ).label("PDF Parsing Success"),

                func.sum(
                    case((Documents.status_prase_pdf.is_(False), 1), else_=0)
                ).label("PDF Parsing Failed"),

                func.sum(
                    case((Documents.status_create_vector.is_(True), 1), else_=0)
                ).label("Vector Creation Success"),

                func.sum(
                    case((Documents.status_create_vector.is_(False), 1), else_=0)
                ).label("Vector Creation Failed"),

            )
            .group_by(func.date(Documents.created_at))
            .order_by(func.date(Documents.created_at).desc())
            .limit(30)
            .all()
        )

        df_daily = pd.DataFrame(daily_data)

        if not df_daily.empty:

            df_daily["Date"] = pd.to_datetime(
                df_daily["Date"]
            ).dt.strftime("%d.%m.%Y")

            st.dataframe(
                df_daily,
                hide_index=True,
                use_container_width=True,
                column_config={
                    "Date": st.column_config.TextColumn("Date"),
                    "Documents": st.column_config.NumberColumn(
                        "Documents",
                        format="%d"
                    ),
                    "PDF Loading Success": st.column_config.NumberColumn(
                        "PDF Loading ✓",
                        format="%d"
                    ),
                    "PDF Loading Failed": st.column_config.NumberColumn(
                        "PDF Loading ✗",
                        format="%d"
                    ),
                    "PDF Parsing Success": st.column_config.NumberColumn(
                        "PDF Parsing ✓",
                        format="%d"
                    ),
                    "PDF Parsing Failed": st.column_config.NumberColumn(
                        "PDF Parsing ✗",
                        format="%d"
                    ),
                    "Vector Creation Success": st.column_config.NumberColumn(
                        "Vector Creation ✓",
                        format="%d"
                    ),
                    "Vector Creation Failed": st.column_config.NumberColumn(
                        "Vector Creation ✗",
                        format="%d"
                    )
                }
            )

        else:
            st.info("No documents have been uploaded yet.")


    finally:
        db.close()


def chat_statistics():

    apply_statistics_style()

    db = SessionLocal()

    try:

        # =====================================
        # 1. KPI - CHAT
        # =====================================

        # Total questions
        total_questions = (
            db.query(func.count(Chat.id)).scalar() or 0
        )

        # Retrieval success
        retrieval_success = (
            db.query(func.count(Chat.id))
            .filter(Chat.status_retrieve.is_(True))
            .scalar() or 0
        )

        # Generation success
        generation_success = (
            db.query(func.count(Chat.id))
            .filter(Chat.status_generate_answer.is_(True))
            .scalar() or 0
        )

        # Unique documents used in chat
        documents_used = (
            db.query(func.count(func.distinct(Chat.document_id)))
            .scalar() or 0
        )

        # End-to-end success
        end_to_end_success = (
            db.query(func.count(Chat.id))
            .filter(
                Chat.status_retrieve.is_(True),
                Chat.status_generate_answer.is_(True)
            )
            .scalar() or 0
        )

        # =====================================
        # 2. CALCULATE SUCCESS RATES
        # =====================================

        if total_questions > 0:

            retrieval_rate = (
                retrieval_success / total_questions
            ) * 100

            generation_rate = (
                generation_success / total_questions
            ) * 100

            end_to_end_rate = (
                end_to_end_success / total_questions
            ) * 100

        else:
            retrieval_rate = 0
            generation_rate = 0
            end_to_end_rate = 0

        # =====================================
        # 3. PAGE HEADER
        # =====================================

        st.title("Chat Statistics")

        st.caption(
            "Overview of chat activity and RAG pipeline performance."
        )

        # =====================================
        # 4. KPI CARDS - FIRST ROW
        # =====================================

        col1, col2, col3 = st.columns(3)

        with col1:

            st.markdown(
                f"""
                <div class="kpi-card documents">
                    <div class="kpi-label">TOTAL QUESTIONS</div>
                    <div class="kpi-value">{total_questions:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown(
                f"""
                <div class="kpi-card retrieval">
                    <div class="kpi-label">RETRIEVAL SUCCESS</div>
                    <div class="kpi-value">{retrieval_rate:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col3:

            st.markdown(
                f"""
                <div class="kpi-card generation">
                    <div class="kpi-label">GENERATION SUCCESS</div>
                    <div class="kpi-value">{generation_rate:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")

        # =====================================
        # 5. KPI CARDS - SECOND ROW
        # =====================================

        col1, col2 = st.columns(2)

        with col1:

            st.markdown(
                f"""
                <div class="kpi-card documents-used">
                    <div class="kpi-label">DOCUMENTS USED</div>
                    <div class="kpi-value">{documents_used:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:

            st.markdown(
                f"""
                <div class="kpi-card end-to-end">
                    <div class="kpi-label">END-TO-END SUCCESS</div>
                    <div class="kpi-value">{end_to_end_rate:.1f}%</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")
        st.divider()

        daily_chat_data = (
            db.query(
                func.date(Chat.created_at).label("day"),
                Chat.question,
                Chat.answer
            )
            .filter(Chat.created_at.isnot(None))
            .all()
        )

        if daily_chat_data:
            daily_df = pd.DataFrame(
                daily_chat_data,
                columns=["day", "question", "answer"]
            )

            daily_df["day"] = pd.to_datetime(daily_df["day"])

            # Count words in questions and answers
            daily_df["question_words"] = daily_df["question"].apply(
                lambda value: len(str(value).split()) if value else 0
            )

            daily_df["answer_words"] = daily_df["answer"].apply(
                lambda value: len(str(value).split()) if value else 0
            )

            # Aggregate data per day
            daily_stats = (
                daily_df.groupby("day")
                .agg(
                    queries=("question", "count"),
                    question_words=("question_words", "sum"),
                    answer_words=("answer_words", "sum")
                )
                .reset_index()
                .sort_values("day")
            )

            # Convert dates to categorical labels
            daily_stats["day_label"] = daily_stats["day"].dt.strftime(
                "%Y-%m-%d"
            )

            chart_col1, chart_col2 = st.columns(2)

            with chart_col1:
                st.subheader("Queries per Day")

                fig_queries = px.bar(
                    daily_stats,
                    x="day_label",
                    y="queries",
                    labels={
                        "day_label": "Date",
                        "queries": "Number of Queries"
                    },
                    template="plotly_dark"
                )

                fig_queries.update_layout(
                    plot_bgcolor="#141618",
                    paper_bgcolor="#141618",
                    font_color="white",
                    margin={"l": 20, "r": 20, "t": 30, "b": 70},
                    xaxis={
                        "title": "Date",
                        "type": "category",
                        "tickmode": "array",
                        "tickvals": daily_stats["day_label"].tolist(),
                        "ticktext": daily_stats["day_label"].tolist(),
                        "tickangle": -45
                    },
                    yaxis_title="Number of Queries",
                    showlegend=False
                )

                st.plotly_chart(
                    fig_queries,
                    use_container_width=True
                )

            with chart_col2:
                st.subheader("Words per Day")

                words_df = daily_stats.melt(
                    id_vars=["day_label"],
                    value_vars=["question_words", "answer_words"],
                    var_name="type",
                    value_name="words"
                )

                words_df["type"] = words_df["type"].map({
                    "question_words": "Question",
                    "answer_words": "Answer"
                })

                fig_words = px.line(
                    words_df,
                    x="day_label",
                    y="words",
                    color="type",
                    markers=True,
                    labels={
                        "day_label": "Date",
                        "words": "Number of Words",
                        "type": "Content"
                    },
                    template="plotly_dark"
                )

                fig_words.update_layout(
                    plot_bgcolor="#141618",
                    paper_bgcolor="#141618",
                    font_color="white",
                    margin={"l": 20, "r": 20, "t": 30, "b": 70},
                    xaxis={
                        "title": "Date",
                        "type": "category",
                        "tickmode": "array",
                        "tickvals": daily_stats["day_label"].tolist(),
                        "ticktext": daily_stats["day_label"].tolist(),
                        "tickangle": -45
                    },
                    yaxis_title="Number of Words",
                    legend_title=""
                )

                st.plotly_chart(
                    fig_words,
                    use_container_width=True
                )

        else:
            st.info("No chat data available yet.")

        st.divider()

    finally:
        db.close()

def evaluation_statistics():
    apply_statistics_style()

    db = SessionLocal()

    try:
        evaluation_data = (
            db.query(
                func.date(Evaluations.created_at).label("day"),
                Evaluations.faithfulness,
                Evaluations.context_relevance,
                Evaluations.answer_relevancy,
                Evaluations.time_evaluate
            )
            .filter(
                Evaluations.created_at.isnot(None),
                Evaluations.status_evaluation.is_(True)
            )
            .all()
        )

        st.title("Evaluation Statistics")
        st.caption(
            "Overview of RAG evaluation metrics and daily performance."
        )

        if not evaluation_data:
            st.info("No completed evaluations available yet.")
            return

        df = pd.DataFrame(
            evaluation_data,
            columns=[
                "day",
                "faithfulness",
                "context_relevance",
                "answer_relevancy",
                "time_evaluate"
            ]
        )

        df["day"] = pd.to_datetime(df["day"])

        total_evaluations = len(df)

        avg_faithfulness = df["faithfulness"].mean()
        avg_context_relevance = df["context_relevance"].mean()
        avg_answer_relevancy = df["answer_relevancy"].mean()

        def format_metric(value):
            return f"{value:.3f}" if pd.notna(value) else "N/A"

        st.subheader("Evaluation Overview")

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(
                f"""
                <div class="kpi-card documents">
                    <div class="kpi-label">TOTAL EVALUATIONS</div>
                    <div class="kpi-value">{total_evaluations:,}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col2:
            st.markdown(
                f"""
                <div class="kpi-card faithfulness">
                    <div class="kpi-label">AVG. FAITHFULNESS</div>
                    <div class="kpi-value">
                        {format_metric(avg_faithfulness)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col3:
            st.markdown(
                f"""
                <div class="kpi-card context-relevance">
                    <div class="kpi-label">AVG. CONTEXT RELEVANCE</div>
                    <div class="kpi-value">
                        {format_metric(avg_context_relevance)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        with col4:
            st.markdown(
                f"""
                <div class="kpi-card answer-relevancy">
                    <div class="kpi-label">AVG. ANSWER RELEVANCY</div>
                    <div class="kpi-value">
                        {format_metric(avg_answer_relevancy)}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.write("")

        # Daily aggregation
        daily_stats = (
            df.groupby("day")
            .agg(
                evaluations=("day", "count"),
                faithfulness=("faithfulness", "mean"),
                context_relevance=("context_relevance", "mean"),
                answer_relevancy=("answer_relevancy", "mean"),
            )
            .reset_index()
            .sort_values("day")
        )

        daily_stats["day_label"] = daily_stats["day"].dt.strftime(
            "%Y-%m-%d"
        )

        # Metrics chart
        st.subheader("Evaluation Metrics")

        metrics_df = daily_stats.melt(
            id_vars=["day_label"],
            value_vars=[
                "faithfulness",
                "context_relevance",
                "answer_relevancy"
            ],
            var_name="metric",
            value_name="score"
        )

        metrics_df["metric"] = metrics_df["metric"].map({
            "faithfulness": "Faithfulness",
            "context_relevance": "Context Relevance",
            "answer_relevancy": "Answer Relevancy"
        })

        fig_metrics = px.line(
            metrics_df,
            x="day_label",
            y="score",
            color="metric",
            markers=True,
            labels={
                "day_label": "Date",
                "score": "Average Score",
                "metric": "Metric"
            },
            template="plotly_dark"
        )

        fig_metrics.update_layout(
            plot_bgcolor="#141618",
            paper_bgcolor="#141618",
            font_color="white",
            margin={"l": 20, "r": 20, "t": 30, "b": 70},
            xaxis={
                "title": "Date",
                "type": "category",
                "tickangle": -45
            },
            yaxis={
                "title": "Average Score",
                "rangemode": "tozero"
            },
            legend_title=""
        )

        st.plotly_chart(
            fig_metrics,
            use_container_width=True
        )

        st.divider()

        # Daily summary table
        st.subheader("Daily Evaluation Summary")

        summary_df = daily_stats[
            [
                "day_label",
                "evaluations",
                "faithfulness",
                "context_relevance",
                "answer_relevancy"
            ]
        ].copy()

        summary_df.columns = [
            "Date",
            "Evaluations",
            "Faithfulness",
            "Context Relevance",
            "Answer Relevancy"
        ]

        summary_df[
            [
                "Faithfulness",
                "Context Relevance",
                "Answer Relevancy"
            ]
        ] = summary_df[
            [
                "Faithfulness",
                "Context Relevance",
                "Answer Relevancy"
            ]
        ].round(3)

        st.dataframe(
            summary_df,
            use_container_width=True,
            hide_index=True
        )

    finally:
        db.close()

# =====================================
# STATISTICS PAGE
# =====================================

def statistics():
    documents_statistics()