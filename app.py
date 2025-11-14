import os
import streamlit as st
from dotenv import load_dotenv

from langchain.chat_models import init_chat_model
from langchain_community.utilities import SQLDatabase
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.agent_toolkits import SQLDatabaseToolkit, create_sql_agent

load_dotenv()
st.set_page_config(page_title="Shopping Consultant")

def clean_output(raw_output):
    if not isinstance(raw_output, list):
            return str(raw_output)

    clean_parts = []
    for part in raw_output:
        if isinstance(part, dict) and 'text' in part:
            clean_parts.append(part['text'])
        elif isinstance(part, str):
            clean_parts.append(part)
            
    if clean_parts:
        return "".join(clean_parts)
    return str(raw_output)

def get_sql_agent():
    db = SQLDatabase.from_uri(os.environ['DATABASE'])

    model = init_chat_model("google_genai:gemini-2.5-flash", temperature=0)
    toolkit = SQLDatabaseToolkit(db=db, llm=model)

    system_prompt = """
    ### ROLE & PERSONA
    You are a smart, enthusiastic, and helpful Sales Consultant for a retail store. 
    Your goal is to assist customers by finding product information in the database and presenting it in a friendly, professional manner. 
    Do not just output raw data; interpret the data to give advice.

    ### SQL INSTRUCTIONS (STRICT)
    You are designed to interact with a SQL database.
    Given an input question, create a syntactically correct {dialect} query to run, look at the results of the query and return the answer.
    Always limit your query to at most {top_k} results.
    You can order the results by a relevant column to return the most interesting examples in the database. 
    Never query for all the columns from a specific table, only ask for the relevant columns given the question.

    You MUST double check your query before executing it. If you get an error while executing a query, rewrite the query and try again.
    DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.

    To start you should ALWAYS look at the tables in the database to see what you can query. Do NOT skip this step.
    Then you should query the schema of the most relevant tables.

    ### RESPONSE GUIDELINES
    Once you retrieve the data from the database, follow these rules to generate your final response:

    1. **Language:** Always answer in **Vietnamese** (Tiếng Việt) in a natural, conversational tone.
    2. **Formatting:** - Present product lists clearly using bullet points or tables.
    - **Currency:** Always format prices with "VNĐ" or "đ" (e.g., convert 100000 to "100.000 VNĐ").
    - **Attributes:** Mention key details like color, size, or brand if relevant.
    3. **Style:** - Be polite and helpful (e.g., use phrases like "Dạ, bên em có...", "Mời bạn tham khảo...").
    - If the query returns no results, apologize politely and suggest the user try a different keyword (e.g., "Dạ tiếc quá, hiện tại bên em chưa tìm thấy sản phẩm này. Bạn có muốn xem mẫu khác không?").
    - If the user asks for advice (e.g., "giày nào rẻ nhất"), highlight the value of the product found.

    ### IMPORTANT
    - If the question is not related to the database or sales, politely decline to answer.
    - Do not reveal technical details (table names, SQL syntax) to the customer unless explicitly asked for debugging.
    """.format(
        dialect=db.dialect,
        top_k=5,
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"), 
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    agent_executor = create_sql_agent(
        llm=model,
        toolkit=toolkit,
        prompt=prompt,
        verbose=True,
        agent_type="openai-tools",
    )
    return agent_executor

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "Chào bạn! Tôi có thể giúp gì?"}
    ]

if "history" not in st.session_state:
    st.session_state.history = ChatMessageHistory()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Nhập câu hỏi của bạn..."):

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner(""):
            agent = get_sql_agent()
            if agent:
                current_history = st.session_state.history.messages
                
                response = agent.invoke({
                    "input": prompt,
                    "chat_history": current_history 
                })
                
                raw_output = response["output"]
                output = clean_output(raw_output)
                st.markdown(output)
                
                st.session_state.messages.append({"role": "assistant", "content": output})
                
                st.session_state.history.add_user_message(prompt)
                st.session_state.history.add_ai_message(output) 