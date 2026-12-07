import pandas as pd  # noqa: N999
import plotly.express as px
from sqlalchemy import func

import streamlit as st
from rag_project.app.database import SessionLocal
from rag_project.app.models import Chat, Evaluations
from rag_project.streamlit.Statistic import apply_statistics_style


def chat_usage():
    apply_statistics_style()

    db = SessionLocal()

    try:
        st.title("Chat Usage")
        st.caption("Token consumption and processing time.")

        # =====================================
        # 1. TOTAL TOKEN USAGE - KPI
        # =====================================

        token_totals = (
            db.query(
                func.coalesce(func.sum(Chat.input_tokens), 0),
                func.coalesce(func.sum(Chat.output_tokens), 0),
                func.coalesce(func.sum(Chat.reasoning_tokens), 0),
                func.coalesce(func.sum(Chat.total_tokens), 0)
            )
            .one()
        )

        input_tokens = int(token_totals[0])
        output_tokens = int(token_totals[1])
        reasoning_tokens = int(token_totals[2])
        total_tokens = int(token_totals[3])

        st.subheader("Total Token Usage")

        col1, col2, col3, col4 = st.columns(4)

        kpis = [
            (col1, "INPUT TOKENS", input_tokens, "documents"),
            (col2, "OUTPUT TOKENS", output_tokens, "retrieval"),
            (col3, "REASONING TOKENS", reasoning_tokens, "generation"),
            (col4, "TOTAL TOKENS", total_tokens, "end-to-end")
        ]

        for col, label, value, css_class in kpis:
            with col:
                st.markdown(
                    f"""
                    <div class="kpi-card {css_class}">
                        <div class="kpi-label">{label}</div>
                        <div class="kpi-value">{value:,}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        st.write("")
        st.divider()

        # =====================================
        # 2. AVAILABLE DATES
        # =====================================

        available_dates = (
            db.query(func.date(Chat.created_at))
            .filter(Chat.created_at.isnot(None))
            .distinct()
            .order_by(func.date(Chat.created_at))
            .all()
        )

        available_dates = [
            pd.to_datetime(row[0]).date()
            for row in available_dates
            if row[0] is not None
        ]

        if not available_dates:
            st.info("No chat usage data available yet.")
            return

        selected_date = st.date_input(
            "Select date",
            value=available_dates[-1],
            min_value=available_dates[0],
            max_value=available_dates[-1],
            key="chat_usage_date"
        )

        # =====================================
        # 3. DATA FOR SELECTED DAY
        # =====================================

        daily_data = (
            db.query(
                Chat.input_tokens,
                Chat.output_tokens,
                Chat.reasoning_tokens,
                Chat.total_tokens,
                Chat.time_retriever,
                Chat.time_generate_answer
            )
            .filter(
                func.date(Chat.created_at) == selected_date
            )
            .all()
        )

        if not daily_data:
            st.info("No data available for the selected date.")
            return

        df = pd.DataFrame(
            daily_data,
            columns=[
                "input_tokens",
                "output_tokens",
                "reasoning_tokens",
                "total_tokens",
                "time_retriever",
                "time_generate_answer"
            ]
        )

        # =====================================
        # 4. CHARTS
        # =====================================

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Token Usage")

            token_data = pd.DataFrame({
                "Token Type": [
                    "Input",
                    "Output",
                    "Reasoning",
                    "Total"
                ],
                "Tokens": [
                    df["input_tokens"].sum(),
                    df["output_tokens"].sum(),
                    df["reasoning_tokens"].sum(),
                    df["total_tokens"].sum()
                ]
            })

            token_data["Tokens"] = token_data["Tokens"].fillna(0)

            fig_tokens = px.bar(
                token_data,
                x="Token Type",
                y="Tokens",
                labels={
                    "Token Type": "Token Type",
                    "Tokens": "Number of Tokens"
                },
                template="plotly_dark"
            )

            fig_tokens.update_layout(
                plot_bgcolor="#141618",
                paper_bgcolor="#141618",
                font_color="white",
                margin={"l": 20, "r": 20, "t": 30, "b": 30},
                showlegend=False
            )

            st.plotly_chart(
                fig_tokens,
                use_container_width=True
            )

        with chart_col2:
            st.subheader("Average Processing Time")
            processing_data = pd.DataFrame({
                "Processing Stage": [
                    "Retrieval",
                    "Generation"
                ],
                "Time (s)": [
                    df["time_retriever"].mean(),
                    df["time_generate_answer"].mean()
                ]
            })

            processing_data["Time (s)"] = (
                processing_data["Time (s)"].fillna(0)
            )

            fig_time = px.bar(
                processing_data,
                x="Processing Stage",
                y="Time (s)",
                labels={
                    "Processing Stage": "Processing Stage",
                    "Time (s)": "Average Time (seconds)"
                },
                template="plotly_dark"
            )

            fig_time.update_layout(
                plot_bgcolor="#141618",
                paper_bgcolor="#141618",
                font_color="white",
                margin={"l": 20, "r": 20, "t": 30, "b": 30},
                showlegend=False
            )

            st.plotly_chart(
                fig_time,
                use_container_width=True
            )

        st.divider()
        ## tab
        st.divider()
        st.subheader("Daily Usage Statistics")

        daily_stats = (
            db.query(
                func.date(Chat.created_at).label("date"),
                func.count(Chat.id).label("total_queries"),
                func.coalesce(func.sum(Chat.input_tokens), 0).label("input_tokens"),
                func.coalesce(func.sum(Chat.output_tokens), 0).label("output_tokens"),
                func.coalesce(func.sum(Chat.reasoning_tokens), 0).label("reasoning_tokens"),
                func.coalesce(func.sum(Chat.total_tokens), 0).label("total_tokens"),
                func.avg(Chat.time_retriever).label("avg_retrieval"),
                func.avg(Chat.time_generate_answer).label("avg_generation")
            )
            .group_by(func.date(Chat.created_at))
            .order_by(func.date(Chat.created_at).desc())
            .all()
        )

        daily_df = pd.DataFrame([
            {
                "Date": row.date,
                "Queries": row.total_queries,
                "Input Tokens": int(row.input_tokens),
                "Output Tokens": int(row.output_tokens),
                "Reasoning Tokens": int(row.reasoning_tokens),
                "Total Tokens": int(row.total_tokens),
                "Avg Retrieval (s)": row.avg_retrieval,
                "P95 Retrieval (s)": (
                    db.query(Chat.time_retriever)
                    .filter(
                        func.date(Chat.created_at) == row.date,
                        Chat.time_retriever.isnot(None)
                    )
                    .all()
                ),
                "Avg Generation (s)": row.avg_generation,
                "P95 Generation (s)": (
                    db.query(Chat.time_generate_answer)
                    .filter(
                        func.date(Chat.created_at) == row.date,
                        Chat.time_generate_answer.isnot(None)
                    )
                    .all()
                )
            }
            for row in daily_stats
        ])

        # Calculate P95 from individual query times
        for index, row in daily_df.iterrows():
            retrieval_values = [
                value[0] for value in row["P95 Retrieval (s)"]
            ]
            generation_values = [
                value[0] for value in row["P95 Generation (s)"]
            ]

            daily_df.at[index, "P95 Retrieval (s)"] = (
                pd.Series(retrieval_values).quantile(0.95)
                if retrieval_values else None
            )

            daily_df.at[index, "P95 Generation (s)"] = (
                pd.Series(generation_values).quantile(0.95)
                if generation_values else None
            )

        st.dataframe(
            daily_df,
            use_container_width=True,
            hide_index=True
        )

    finally:
        db.close()


def evaluation_usage():
    apply_statistics_style()

    db = SessionLocal()

    try:
        st.title("Evaluation Usage")
        st.caption("Token consumption and processing time for RAGAS metrics.")

        # =====================================
        # 1. TOKEN KPI FOR EACH METRIC
        # =====================================

        metrics = {
            "Faithfulness": {
                "input": Evaluations.faithfulness_input_tokens,
                "output": Evaluations.faithfulness_output_tokens,
                "reasoning": Evaluations.faithfulness_reasoning_tokens,
                "total": Evaluations.faithfulness_total_tokens,
                "css": "faithfulness"
            },
            "Context Relevance": {
                "input": Evaluations.context_relevance_input_tokens,
                "output": Evaluations.context_relevance_output_tokens,
                "reasoning": Evaluations.context_relevance_reasoning_tokens,
                "total": Evaluations.context_relevance_total_tokens,
                "css": "context-relevance"
            },
            "Answer Relevancy": {
                "input": Evaluations.answer_relevancy_input_tokens,
                "output": Evaluations.answer_relevancy_output_tokens,
                "reasoning": Evaluations.answer_relevancy_reasoning_tokens,
                "total": Evaluations.answer_relevancy_total_tokens,
                "css": "answer-relevancy"
            }
        }

        st.subheader("Token Usage by Metric")

        for metric_name, fields in metrics.items():
            token_values = db.query(
                func.coalesce(func.sum(fields["input"]), 0),
                func.coalesce(func.sum(fields["output"]), 0),
                func.coalesce(func.sum(fields["reasoning"]), 0),
                func.coalesce(func.sum(fields["total"]), 0)
            ).one()

            st.markdown(f"**{metric_name}**")

            cols = st.columns(4)

            kpis = [
                ("INPUT TOKENS", token_values[0], "documents"),
                ("OUTPUT TOKENS", token_values[1], "retrieval"),
                ("REASONING TOKENS", token_values[2], "generation"),
                ("TOTAL TOKENS", token_values[3], "end-to-end")
            ]

            for col, (label, value, css_class) in zip(cols, kpis):
                with col:
                    st.markdown(
                        f"""
                        <div class="kpi-card {css_class}">
                            <div class="kpi-label">{label}</div>
                            <div class="kpi-value">{int(value):,}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.write("")

        st.divider()

        # =====================================
        # 2. AVAILABLE DATES
        # =====================================

        available_dates = (
            db.query(func.date(Evaluations.created_at))
            .filter(Evaluations.created_at.isnot(None))
            .distinct()
            .order_by(func.date(Evaluations.created_at))
            .all()
        )

        available_dates = [
            pd.to_datetime(row[0]).date()
            for row in available_dates
            if row[0] is not None
        ]

        if not available_dates:
            st.info("No evaluation usage data available yet.")
            return

        selected_date = st.date_input(
            "Select date",
            value=available_dates[-1],
            min_value=available_dates[0],
            max_value=available_dates[-1],
            key="evaluation_usage_date"
        )

        # =====================================
        # 3. DATA FOR SELECTED DAY
        # =====================================

        daily_data = (
            db.query(
                Evaluations.faithfulness_input_tokens,
                Evaluations.faithfulness_output_tokens,
                Evaluations.faithfulness_reasoning_tokens,
                Evaluations.faithfulness_total_tokens,

                Evaluations.context_relevance_input_tokens,
                Evaluations.context_relevance_output_tokens,
                Evaluations.context_relevance_reasoning_tokens,
                Evaluations.context_relevance_total_tokens,

                Evaluations.answer_relevancy_input_tokens,
                Evaluations.answer_relevancy_output_tokens,
                Evaluations.answer_relevancy_reasoning_tokens,
                Evaluations.answer_relevancy_total_tokens,

                Evaluations.time_faithfulness,
                Evaluations.time_context_relevance,
                Evaluations.time_answer_relevancy
            )
            .filter(func.date(Evaluations.created_at) == selected_date)
            .all()
        )

        if not daily_data:
            st.info("No data available for the selected date.")
            return

        columns = [
            "faithfulness_input",
            "faithfulness_output",
            "faithfulness_reasoning",
            "faithfulness_total",

            "context_input",
            "context_output",
            "context_reasoning",
            "context_total",

            "answer_input",
            "answer_output",
            "answer_reasoning",
            "answer_total",

            "time_faithfulness",
            "time_context_relevance",
            "time_answer_relevancy"
        ]

        df = pd.DataFrame(daily_data, columns=columns)

        # =====================================
        # 4. CHARTS
        # =====================================

        chart_col1, chart_col2 = st.columns(2)

        with chart_col1:
            st.subheader("Token Usage")

            token_data = pd.DataFrame([
                {
                    "Metric": "Faithfulness",
                    "Input": df["faithfulness_input"].sum(),
                    "Output": df["faithfulness_output"].sum(),
                    "Reasoning": df["faithfulness_reasoning"].sum()
                },
                {
                    "Metric": "Context Relevance",
                    "Input": df["context_input"].sum(),
                    "Output": df["context_output"].sum(),
                    "Reasoning": df["context_reasoning"].sum()
                },
                {
                    "Metric": "Answer Relevancy",
                    "Input": df["answer_input"].sum(),
                    "Output": df["answer_output"].sum(),
                    "Reasoning": df["answer_reasoning"].sum()
                }
            ])

            token_data = token_data.fillna(0)

            token_data = token_data.melt(
                id_vars="Metric",
                var_name="Token Type",
                value_name="Tokens"
            )

            fig_tokens = px.bar(
                token_data,
                x="Metric",
                y="Tokens",
                color="Token Type",
                barmode="group",
                template="plotly_dark"
            )

            fig_tokens.update_layout(
                plot_bgcolor="#141618",
                paper_bgcolor="#141618",
                font_color="white",
                margin={"l": 20, "r": 20, "t": 30, "b": 30}
            )

            st.plotly_chart(
                fig_tokens,
                use_container_width=True
            )

        with chart_col2:
            st.subheader("Average Processing Time")

            processing_data = pd.DataFrame({
                "Processing Stage": [
                    "Faithfulness",
                    "Context Relevance",
                    "Answer Relevancy"
                ],
                "Time (s)": [
                    df["time_faithfulness"].mean(),
                    df["time_context_relevance"].mean(),
                    df["time_answer_relevancy"].mean()
                ]
            })

            processing_data["Time (s)"] = (
                processing_data["Time (s)"].fillna(0)
            )

            fig_time = px.bar(
                processing_data,
                x="Processing Stage",
                y="Time (s)",
                template="plotly_dark"
            )

            fig_time.update_layout(
                plot_bgcolor="#141618",
                paper_bgcolor="#141618",
                font_color="white",
                margin={"l": 20, "r": 20, "t": 30, "b": 30},
                showlegend=False
            )

            st.plotly_chart(
                fig_time,
                use_container_width=True
            )

        # =====================================
        # 5. DAILY EVALUATION STATISTICS
        # =====================================

        st.divider()
        st.subheader("Daily Evaluation Statistics")

        daily_stats = (
            db.query(
                func.date(Evaluations.created_at).label("date"),
                func.count(Evaluations.id).label("evaluations"),

                func.coalesce(
                    func.sum(Evaluations.faithfulness_total_tokens), 0
                ).label("faithfulness_tokens"),

                func.coalesce(
                    func.sum(Evaluations.context_relevance_total_tokens), 0
                ).label("context_tokens"),

                func.coalesce(
                    func.sum(Evaluations.answer_relevancy_total_tokens), 0
                ).label("answer_tokens"),

                func.avg(Evaluations.time_evaluate).label("avg_evaluation")
            )
            .group_by(func.date(Evaluations.created_at))
            .order_by(func.date(Evaluations.created_at).desc())
            .all()
        )

        daily_times = (
            db.query(
                func.date(Evaluations.created_at).label("date"),
                Evaluations.time_evaluate,
                Evaluations.time_faithfulness,
                Evaluations.time_context_relevance,
                Evaluations.time_answer_relevancy
            )
            .all()
        )

        times_df = pd.DataFrame(
            daily_times,
            columns=[
                "Date",
                "Evaluation",
                "Faithfulness",
                "Context Relevance",
                "Answer Relevancy"
            ]
        )

        daily_rows = []

        for row in daily_stats:
            day_times = times_df[
                times_df["Date"] == row.date
            ]

            daily_rows.append({
                "Date": row.date,
                "Evaluations": row.evaluations,
                "Faithfulness Tokens": int(row.faithfulness_tokens),
                "Context Relevance Tokens": int(row.context_tokens),
                "Answer Relevancy Tokens": int(row.answer_tokens),
                "Total Tokens": int(
                    row.faithfulness_tokens
                    + row.context_tokens
                    + row.answer_tokens
                ),
                "Avg Evaluation (s)": row.avg_evaluation,
                "P95 Evaluation (s)": day_times["Evaluation"].quantile(0.95),
                "Avg Faithfulness (s)": day_times["Faithfulness"].mean(),
                "P95 Faithfulness (s)": day_times["Faithfulness"].quantile(0.95),
                "Avg Context Relevance (s)": day_times["Context Relevance"].mean(),
                "P95 Context Relevance (s)": day_times["Context Relevance"].quantile(0.95),
                "Avg Answer Relevancy (s)": day_times["Answer Relevancy"].mean(),
                "P95 Answer Relevancy (s)": day_times["Answer Relevancy"].quantile(0.95)
            })

        daily_df = pd.DataFrame(daily_rows)

        st.dataframe(
            daily_df,
            use_container_width=True,
            hide_index=True
        )

    finally:
        db.close()
