import streamlit as st
from run_script import run_query
from get_sql_openai import ask_chatgpt_validated
from get_sql_lfm2 import ask_liquid_validated
from get_sql_lfm2_copy import ask_liquid2_validated

st.set_page_config(layout="wide")

st.markdown("""
<div style='
    width: 100%;
    background: linear-gradient(90deg, #ff6b6b, #c0392b);
    padding: 30px;
    border-radius: 10px;
    text-align: center;
    margin-bottom: 20px;
'>
    <h1 style='color: white; margin: 0; font-size: 50px;'>
         Telecel Ghana Conversational Business Intelligence System (cbi v1.0)
    </h1>
</div>
""", unsafe_allow_html=True)

user_prompt = st.text_input("Please enter your prompt")

btn_send_prompt = st.button("Send Prompt")

# Session state
if "response" not in st.session_state:
    st.session_state.response = None

if "narration" not in st.session_state:
    st.session_state.narration = None

if btn_send_prompt:

    if not user_prompt.strip():
        st.warning("Please enter your request for processing")

    else:

        try:

            result = ask_liquid2_validated(user_prompt)

            # result = ask_chatgpt_validated(user_prompt)

            # Forbidden request
            if result["request_type"] == "FORBIDDEN":

                st.session_state.response = None
                st.session_state.narration = result["narration"]

            # Read request
            else:

                sql_query = result["sql"]

                df = run_query(sql_query)

                st.session_state.response = df
                st.session_state.narration = result["narration"]

        except Exception as e:

            st.session_state.response = None
            st.session_state.narration = None

            st.error(f"Request failed: {str(e)}")

# Display narration
if st.session_state.narration:

    st.info(st.session_state.narration)

# Display results
if st.session_state.response is not None:

    df = st.session_state.response

    st.write("Top 5 rows:")

    st.dataframe(df.head())

    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="⬇️ Download CSV",
        data=csv,
        file_name="cbi_export.csv",
        mime="text/csv"
    )