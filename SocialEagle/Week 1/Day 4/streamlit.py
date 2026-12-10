import streamlit as st

st.title("My First Streamlit App")
st.write("Welcome to my Streamlit app!")

name = st.text_input("Enter your name:")
st.write(f"Hello, {name}!")
if name == "":
    st.warning("Please enter your name to proceed.")

age = st.selectbox("Select your age:", list(range(0, 101)), index=25 )
st.write(f"You are {age} years old.")
if age < 18:
    st.warning("You are a minor.")

agree = st.checkbox("I agree to the terms and conditions.")
if agree:
    st.write("Thank you for agreeing to the terms and conditions.")
    if agree == "":
        st.warning("You must agree to the terms and conditions to submit your information.")
             
submit_button = st.button("Submit")
if submit_button and name == "":
        st.warning("Please enter your name to proceed.")

if submit_button and age == "":
        st.warning("Please enter your age to proceed.")

if submit_button and not agree:
        st.warning("You must agree to the terms and conditions to submit your information.")

if submit_button and agree and name and age != "":
        st.warning(f"Thank you, {name}, for submitting your information!")
               

