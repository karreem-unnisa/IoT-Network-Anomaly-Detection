
import streamlit as st
import pandas as pd
import plotly.express as px
import joblib
from pathlib import Path


def render_evaluation():

    st.title("📊 Model Performance Evaluation")

    st.caption(
        "Random Forest | CIC-IDS2017 | Wednesday held-out capture"
    )

    st.divider()


    st.subheader("Classification Performance")

    metrics = {
        "Accuracy": "93.26%",
        "Precision": "87.58%",
        "Recall": "94.69%",
        "F1-Score": "90.99%",
        "F2-Score": "93.17%",
        "ROC-AUC": "0.9804",
        "PR-AUC": "0.9715"
    }

    cols = st.columns(4)

    for i, (name, value) in enumerate(metrics.items()):
        with cols[i % 4]:
            st.metric(name, value)

    st.divider()


    st.subheader("Confusion Matrix")

    confusion_matrix = pd.DataFrame(
        [
            [406457, 33157],
            [13117, 233732]
        ],
        index=["Actual BENIGN", "Actual ATTACK"],
        columns=["Predicted BENIGN", "Predicted ATTACK"]
    )

    fig = px.imshow(
        confusion_matrix,
        text_auto=True,
        color_continuous_scale="Blues",
        aspect="auto",
        title="Held-out Test Confusion Matrix"
    )

    fig.update_layout(
        template="plotly_dark",
        xaxis_title="Predicted Class",
        yaxis_title="Actual Class"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.divider()


    st.subheader("Detection Error Analysis")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "False Positives",
            "33,157",
            help="Benign records incorrectly flagged as attacks."
        )

    with col2:
        st.metric(
            "False Negatives",
            "13,117",
            help="Attack records incorrectly classified as benign."
        )

    st.info(
        "The operating threshold of 0.002 was selected using "
        "the Tuesday validation capture to prioritize attack recall."
    )

    st.divider()


    st.subheader("Threshold Comparison")

    threshold_data = pd.DataFrame({
        "Threshold": [0.002, 0.020, 0.075],
        "Precision": [0.8758, 0.9466, 0.9905],
        "Recall": [0.9469, 0.8272, 0.7615],
        "F1-Score": [0.9099, 0.8829, 0.8610],
        "F2-Score": [0.9317, 0.8486, 0.7984]
    })

    st.dataframe(
        threshold_data.style.format({
            "Threshold": "{:.3f}",
            "Precision": "{:.2%}",
            "Recall": "{:.2%}",
            "F1-Score": "{:.2%}",
            "F2-Score": "{:.2%}"
        }),
        use_container_width=True,
        hide_index=True
    )

    fig_threshold = px.line(
        threshold_data,
        x="Threshold",
        y=["Precision", "Recall", "F1-Score", "F2-Score"],
        markers=True,
        title="Performance Across Decision Thresholds"
    )

    fig_threshold.update_layout(
        template="plotly_dark",
        yaxis_title="Score",
        xaxis_title="Decision Threshold"
    )

    st.plotly_chart(
        fig_threshold,
        use_container_width=True
    )

    st.caption(
        "Evaluation results are from a held-out capture within "
        "CIC-IDS2017. They are not independent external-network "
        "deployment results."
    )


    st.divider()
    st.subheader("Top 20 Important Features")

    MODEL_DIR = Path(__file__).parent / "models"

    MODEL_PATH = MODEL_DIR / "random_forest_model.pkl"
    CONFIG_PATH = MODEL_DIR / "model_config.pkl"

    try:
        model = joblib.load(MODEL_PATH)
        config = joblib.load(CONFIG_PATH)

        feature_names = config["feature_columns"]

        importance_df = pd.DataFrame({
            "Feature": feature_names,
            "Importance": model.feature_importances_
        })

        importance_df = importance_df.sort_values(
            "Importance",
            ascending=False
        ).head(20)

        fig_importance = px.bar(
            importance_df.sort_values("Importance"),
            x="Importance",
            y="Feature",
            orientation="h",
            title="Random Forest Feature Importance",
            text_auto=".3f"
        )

        fig_importance.update_layout(
            template="plotly_dark",
            xaxis_title="Importance Score",
            yaxis_title="Network Traffic Feature",
            height=650,
            showlegend=False
        )

        st.plotly_chart(
            fig_importance,
            use_container_width=True
        )

        st.dataframe(
            importance_df.reset_index(drop=True),
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Feature importance is calculated using impurity-based "
            "importance from the trained Random Forest. It indicates "
            "model reliance, not causal influence."
        )

    except FileNotFoundError as error:
        st.error(f"Model file not found: {error}")

    except Exception as error:
        st.error(f"Feature importance error: {error}")
