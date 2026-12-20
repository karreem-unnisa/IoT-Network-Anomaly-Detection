
import streamlit as st
import pandas as pd
import plotly.express as px

from predict import predict_intrusion, FEATURE_COLUMNS
from evaluation import render_evaluation


st.set_page_config(
    page_title="IoT Network Security Monitor",
    page_icon="🛡️",
    layout="wide"
)



st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 700;
        color: #ffffff;
    }

    .subtitle {
        color: #9ca3af;
        font-size: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: #1c2333;
        border: 1px solid #30394d;
        padding: 18px;
        border-radius: 12px;
    }
</style>
""", unsafe_allow_html=True)


st.markdown(
    '<div class="main-title">🛡️ IoT Network Security Monitor</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Machine Learning Based Intrusion Detection | CIC-IDS2017'
    '</div>',
    unsafe_allow_html=True
)

st.divider()


st.sidebar.title("Navigation")

page = st.sidebar.radio(
    "Select Page",
    ["Intrusion Detection", "Model Performance"]
)
if page == "Model Performance":
    render_evaluation()
    st.stop()

st.sidebar.title("System Information")
st.sidebar.success("Detection Model Active")

st.sidebar.write("**Algorithm:** Random Forest")
st.sidebar.write("**Input Features:** 78")
st.sidebar.write("**Threshold:** 0.002")
st.sidebar.write("**Dataset:** CIC-IDS2017")

st.sidebar.divider()
st.sidebar.caption("IoT Network Intrusion Detection Project")


col1, col2, col3 = st.columns(3)

col1.metric("ML Algorithm", "Random Forest")
col2.metric("Input Features", "78")
col3.metric("Detection Threshold", "0.002")

st.divider()



st.subheader("Network Traffic Analysis")

uploaded_file = st.file_uploader(
    "Upload a network traffic CSV file",
    type=["csv"],
    key="traffic_upload"
)


if uploaded_file is None:
    st.session_state.pop("detection_output", None)
    st.session_state.pop("uploaded_file_id", None)

else:

    current_file_id = (
        uploaded_file.name,
        uploaded_file.size
    )

    if st.session_state.get("uploaded_file_id") != current_file_id:

        st.session_state.pop("detection_output", None)
        st.session_state["uploaded_file_id"] = current_file_id


if uploaded_file is not None:

    try:

        data = pd.read_csv(uploaded_file)

        if data.empty:
            st.error("The uploaded CSV file is empty.")

        else:

            # Check required model features

            missing_features = [
                feature
                for feature in FEATURE_COLUMNS
                if feature not in data.columns
            ]

            if missing_features:

                st.error(
                    f"Missing {len(missing_features)} required features."
                )

                st.write(missing_features)

            else:

                st.success(
                    f"Successfully uploaded {len(data):,} network records."
                )

                if st.button(
                    "Run Intrusion Detection",
                    type="primary",
                    use_container_width=True
                ):

                    with st.spinner("Analyzing network traffic..."):

                        

                        results = predict_intrusion(
                            data.loc[:, FEATURE_COLUMNS]
                        )


                        output = data.reset_index(drop=True).copy()

                        output = output.drop(
                            columns=[
                                "Prediction",
                                "Attack_Probability"
                            ],
                            errors="ignore"
                        )

                        output["Prediction"] = (
                            results["Prediction"].to_numpy()
                        )

                        output["Attack_Probability"] = (
                            results["Attack_Probability"].to_numpy()
                        )

                        

                        st.session_state["detection_output"] = output


                output = st.session_state.get("detection_output")

                if output is not None:

                    total = len(output)

                    attacks = int(
                        output["Prediction"].eq("ATTACK").sum()
                    )

                    benign = total - attacks

                    attack_percentage = (
                        attacks / total * 100
                    )

                    benign_percentage = (
                        benign / total * 100
                    )


                    st.divider()
                    st.subheader("Detection Overview")

                    c1, c2, c3, c4 = st.columns(4)

                    c1.metric(
                        "Total Records",
                        f"{total:,}"
                    )

                    c2.metric(
                        "Attacks Detected",
                        f"{attacks:,}"
                    )

                    c3.metric(
                        "Benign Traffic",
                        f"{benign:,}"
                    )

                    c4.metric(
                        "Attack Traffic",
                        f"{attack_percentage:.2f}%"
                    )


                    if attacks > 0:

                        st.error(
                            f"⚠️ {attacks:,} potentially malicious "
                            "network records detected."
                        )

                    else:

                        st.success(
                            "No records exceeded the configured "
                            "attack detection threshold."
                        )


                    st.divider()
                    st.subheader("Traffic Classification")

                    chart1, chart2 = st.columns(2)

                    with chart1:

                        traffic_counts = pd.DataFrame({
                            "Traffic Type": [
                                "BENIGN",
                                "ATTACK"
                            ],
                            "Records": [
                                benign,
                                attacks
                            ]
                        })

                        fig = px.pie(
                            traffic_counts,
                            names="Traffic Type",
                            values="Records",
                            hole=0.55,
                            color="Traffic Type",
                            color_discrete_map={
                                "BENIGN": "#22c55e",
                                "ATTACK": "#ef4444"
                            },
                            title="Network Traffic Distribution"
                        )

                        fig.update_layout(
                            template="plotly_dark"
                        )

                        st.plotly_chart(
                            fig,
                            use_container_width=True
                        )

                    with chart2:

                        probability_fig = px.histogram(
                            output,
                            x="Attack_Probability",
                            color="Prediction",
                            nbins=30,
                            color_discrete_map={
                                "BENIGN": "#22c55e",
                                "ATTACK": "#ef4444"
                            },
                            title="Attack Probability Distribution"
                        )

                        probability_fig.update_layout(
                            template="plotly_dark",
                            xaxis_title="Attack Probability",
                            yaxis_title="Number of Records"
                        )

                        st.plotly_chart(
                            probability_fig,
                            use_container_width=True
                        )


                    st.divider()
                    st.subheader("Attack Category Analysis")

                    if "Label" in output.columns:

                        category_data = output.loc[
                            output["Prediction"].eq("ATTACK"),
                            "Label"
                        ]

                        if not category_data.empty:

                            category_counts = (
                                category_data
                                .value_counts()
                                .rename_axis("Original Dataset Label")
                                .reset_index(name="Records")
                            )

                            fig_category = px.bar(
                                category_counts,
                                x="Original Dataset Label",
                                y="Records",
                                color="Records",
                                text="Records",
                                title=(
                                    "Original Labels Among "
                                    "Records Flagged as ATTACK"
                                )
                            )

                            fig_category.update_layout(
                                template="plotly_dark",
                                xaxis_title="Original Dataset Label",
                                yaxis_title="Number of Records",
                                xaxis_tickangle=-35
                            )

                            st.plotly_chart(
                                fig_category,
                                use_container_width=True
                            )

                            st.dataframe(
                                category_counts,
                                use_container_width=True,
                                hide_index=True
                            )

                            st.caption(
                                "These counts use the original Label "
                                "column. They are not attack-category "
                                "predictions from the binary classifier. "
                                "BENIGN labels in this chart represent "
                                "false-positive detections."
                            )

                        else:

                            st.success(
                                "No records were flagged as attacks."
                            )

                    else:

                        st.info(
                            "Attack category analysis requires a labelled "
                            "CSV containing the original Label column."
                        )



                    st.divider()
                    st.subheader("Detailed Detection Results")

                    filter_type = st.selectbox(
                        "Filter traffic",
                        ["ALL", "ATTACK", "BENIGN"]
                    )

                    if filter_type == "ATTACK":

                        filtered = output.loc[
                            output["Prediction"].eq("ATTACK")
                        ]

                    elif filter_type == "BENIGN":

                        filtered = output.loc[
                            output["Prediction"].eq("BENIGN")
                        ]

                    else:

                        filtered = output

                    display_columns = [
                        "Prediction",
                        "Attack_Probability"
                    ]

                    if "Label" in filtered.columns:
                        display_columns.insert(0, "Label")

                    st.dataframe(
                        filtered[display_columns],
                        use_container_width=True,
                        hide_index=True
                    )


                    st.divider()

                    csv_data = output.to_csv(
                        index=False
                    ).encode("utf-8")

                    st.download_button(
                        "Download Detection Report",
                        data=csv_data,
                        file_name="intrusion_detection_results.csv",
                        mime="text/csv",
                        use_container_width=True
                    )

    except Exception as error:

        st.error(f"Error processing file: {error}")


else:

    st.info(
        "Upload a CSV containing the 78 required network "
        "features to begin intrusion detection."
    )


st.divider()

st.caption(
    "IoT Network Intrusion Detection System | "
    "Random Forest | CIC-IDS2017"
)
