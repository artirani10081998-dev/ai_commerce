
import streamlit as st
import json

from database.db import (
    create_tables,
    insert_products,
    get_all_products,
    save_order,
    get_all_orders
)

from components.ai_assistant import get_ai_response

# -------------------------------
# 1. Page Configuration
# -------------------------------

st.set_page_config(
    page_title="AI E-Commerce Store",
    page_icon="🛒",
    layout="wide"
)

# -------------------------------
# 2. Load Products
# -------------------------------

with open("data/products.json", "r") as file:
    products = json.load(file)

# Create database tables
create_tables()

# Insert JSON products into SQLite
insert_products(products)

# -------------------------------
# 3. Initialize Session State
# -------------------------------

if "cart" not in st.session_state:
    st.session_state.cart = []

if "last_order_id" not in st.session_state:
    st.session_state.last_order_id = None

# -------------------------------
# 4. Application Heading
# -------------------------------

st.title("🛒 AI E-Commerce Store")

st.write("Welcome to our online shopping store!")

st.divider()

# -------------------------------
# 5. Product Selection
# -------------------------------

st.subheader("Select Your Product")

product_names = [p["name"] for p in products]

selected_product = st.selectbox(
    "Choose a product",
    product_names
)

quantity = st.number_input(
    "Select Quantity",
    min_value=1,
    max_value=10,
    value=1,
    step=1
)

# -------------------------------
# 6. Add to Cart
# -------------------------------

if st.button("Add to Cart"):

    product = next(
        p for p in products
        if p["name"] == selected_product
    )

    # Check if product already exists
    existing_item = next(
        (
            item for item in st.session_state.cart
            if item["id"] == product["id"]
        ),
        None
    )

    if existing_item:

        existing_item["quantity"] += quantity

        existing_item["amount"] = (
            existing_item["price"] *
            existing_item["quantity"]
        )

    else:

        cart_item = {
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "quantity": quantity,
            "amount": product["price"] * quantity
        }

        st.session_state.cart.append(cart_item)

    # Reset previous order confirmation
    st.session_state.last_order_id = None

    st.success("Product added to cart!")

# -------------------------------
# 7. Display Shopping Cart
# -------------------------------

st.divider()

st.subheader("🛒 Your Shopping Cart")

if st.session_state.cart:

    total_amount = 0

    for index, item in enumerate(st.session_state.cart):

        col1, col2 = st.columns([4, 1])

        with col1:

            st.write(f"**{item['name']}**")

            st.write(
                f"Price: ₹{item['price']} | "
                f"Quantity: {item['quantity']} | "
                f"Amount: ₹{item['amount']}"
            )

        with col2:

            if st.button(
                "Remove",
                key=f"remove_{index}"
            ):

                st.session_state.cart.pop(index)

                st.rerun()

        total_amount += item["amount"]

        st.divider()

    # -------------------------------
    # 8. Customer Information
    # -------------------------------

    st.subheader("Customer Information")

    customer_name = st.text_input(
        "Enter Your Name",
        placeholder="Enter customer name"
    )

    # -------------------------------
    # 9. Order Summary
    # -------------------------------

    st.subheader("Order Summary")

    st.success(f"Grand Total: ₹{total_amount}")

    # -------------------------------
    # 10. Buy All Products
    # -------------------------------

    if st.button("🛒 Buy All Products", type="primary"):

        if not customer_name.strip():

            st.warning("Please enter your name!")

        elif not st.session_state.cart:

            st.warning("Your shopping cart is empty!")

        else:

            try:

                # Save order in SQLite database
                order_id = save_order(
                    customer_name.strip(),
                    st.session_state.cart
                )

                # Store order ID
                st.session_state.last_order_id = order_id

                # Clear shopping cart after successful purchase
                st.session_state.cart.clear()

                st.rerun()

            except Exception as e:

                st.error(f"Order could not be saved: {e}")

else:

    st.info("Your shopping cart is empty!")

# -------------------------------
# 11. Order Confirmation
# -------------------------------

if st.session_state.last_order_id is not None:

    st.success("🎉 Your order has been placed successfully!")

    st.write(
        f"Your Order ID is: "
        f"**{st.session_state.last_order_id}**"
    )

# -------------------------------
# 12. Database Information
# -------------------------------

st.divider()

st.subheader("Database Information")

# Get products from SQLite
db_products = get_all_products()

st.write("Total Products:", len(db_products))

# Get previous orders
orders = get_all_orders()

st.write("Total Orders:", len(orders))

# -------------------------------
# 13. Previous Orders
# -------------------------------

st.divider()

st.subheader("📋 Previous Orders")

if orders:

    for order in orders:

        st.write(f"**Order ID:** {order[0]}")

        st.write(f"Customer: {order[1]}")

        st.write(f"Order Date: {order[2]}")

        st.write(f"Total Amount: ₹{order[3]}")

        st.divider()

else:

    st.info("No orders found!")


# -------------------------------
# 14. AI Shopping Assistant
# -------------------------------

st.divider()

st.header("🤖 AI Shopping Assistant")

st.write(
    "Ask me anything about our products. "
    "I can help you choose the right product!"
)

# Initialize chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display previous messages
for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):
        st.write(message["content"])

# Customer question
user_question = st.chat_input(
    "Ask about our products..."
)

if user_question:

    # Display customer message
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })

    with st.chat_message("user"):
        st.write(user_question)

    # Get AI response
    with st.chat_message("assistant"):

        with st.spinner("AI is thinking..."):

            try:

                answer = get_ai_response(
                    user_question,
                    products
                )

                st.write(answer)

                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(f"AI Assistant Error: {e}")
