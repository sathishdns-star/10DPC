import streamlit as st

st.title("BMI Calculator")
st.header("Calculate your Body Mass Index (BMI)")

Name = st.text_input("Enter your name:")
Height = st.slider("Enter your height (in cms):", min_value=0.0, max_value=250.0, format="%.2f")
Weight = st.slider("Enter your weight (in kilograms):", min_value=0.0, max_value=200.0, format="%.2f")

submit_button = st.button("Calculate BMI")
if submit_button and Height > 0 and Weight > 0:
    BMI = Weight / ((Height / 100) ** 2)
    st.write(f"{Name}, your BMI is: {BMI:.2f}")

    if BMI < 18.5:
        st.warning("You are underweight.")
    elif 18.5 <= BMI < 24.9:
        st.success("You have a normal weight.")
    elif 25 <= BMI < 29.9:
        st.warning("You are overweight.")
    else:
        st.error("You are obese.")


