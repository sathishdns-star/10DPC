import streamlit as st

st.title("Calculator App")
st.header("Perform basic arithmetic operations")

num1 = st.number_input("Enter the first number:", value=0)
num2 = st.number_input("Enter the second number:", value=0)
operation = st.selectbox("Select an operation:", ("Add", "Subtract", "Multiply", "Divide"))
submit_button = st.button("Calculate")

if submit_button:
    if operation == "Add":
        result = num1 + num2
    elif operation == "Subtract":
        result = num1 - num2
    elif operation == "Multiply":
        result = num1 * num2
    elif operation == "Divide":
        if num2 != 0:
            result = num1 / num2
        else:
            st.error("Error: Division by zero is not allowed.")
    st.write(f"The result is: {result}")

    