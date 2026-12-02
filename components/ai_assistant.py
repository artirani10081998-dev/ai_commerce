
import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

# Load API key from .env
load_dotenv()

# Create OpenAI model
llm = ChatOpenAI(
    model="gpt-6-luna"
)

# Create AI prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are a helpful AI shopping assistant.

        Recommend products only from the following product catalogue.

        Product Catalogue:
        {product_catalogue}

        Rules:
        1. Answer in simple English.
        2. Recommend products according to customer needs.
        3. Always use the actual product prices.
        4. Do not invent products or prices.
        5. If a product is not available, politely say so.
        """
    ),
    (
        "human",
        "{question}"
    )
])

# Create LangChain chain
shopping_chain = prompt | llm


def get_ai_response(question, products):

    # Convert product list into readable text
    product_catalogue = ""

    for product in products:
        product_catalogue += (
            f"\nName: {product['name']}"
            f"\nPrice: ₹{product['price']}"
            f"\nCategory: {product['category']}"
            f"\nDescription: {product['description']}\n"
        )

    # Send question and catalogue to AI
    response = shopping_chain.invoke({
        "product_catalogue": product_catalogue,
        "question": question
    })

    return response.content
