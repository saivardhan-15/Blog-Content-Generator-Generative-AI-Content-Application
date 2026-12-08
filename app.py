import torch
import os
import streamlit as st
from langchain.prompts import PromptTemplate
from langchain.llms import CTransformers
import psutil
import time

## Function To get response from LLaMA 2 model
def getLLamaresponse(input_text, no_words, blog_style):
    l1=[]
    # Load the LLaMA 2 GGML model using CTransformers
    llm = CTransformers(model='models\llama-2-7b-chat.ggmlv3.q4_K_S.bin',
                        model_type='llama',
                        config={'max_new_tokens': 256,
                                'temperature': 0.01})

    # Prompt Template
    template = """
        Write a blog with catchy title for {blog_style} job profile for a topic {input_text}
        within {no_words} words.
    """
    prompt = PromptTemplate(input_variables=["blog_style", "input_text", 'no_words'],
                            template=template)

    # Generate the response from the LLaMA 2 model
    response = llm(prompt.format(blog_style=blog_style, input_text=input_text, no_words=no_words))
    print(response)
    start_time = time.time()
    response = llm(prompt.format(blog_style=blog_style, input_text=input_text, no_words=no_words))
    inference_time = time.time() - start_time  # Time taken for response generation
    
    # Calculate token usage
    token_usage = len(response.split())  # Approximate token count by word count
    
    print(response)
    l1.append(response)
    l1.append(inference_time)
    l1.append(token_usage)
    return l1

def evaluate_performance(inference_time, token_usage):
    print()
    print("******************************************************************************************************")

    print("Performance Evaluation Matrix for LLaMA 2 7B Model")
    print()

    # Display inference time
    print("Inference Time (seconds):", round(inference_time, 2))
    
    # Display token usage
    print("Token Usage:", token_usage)
    
    # Display memory usage (using psutil)
    memory_info = psutil.virtual_memory()
    memory_usage_percent = memory_info.percent  # Percentage of memory used
    print("Memory Utilization:", f"{memory_usage_percent}%")
    print()

    # Provide a summary score based on inference time, token usage, and memory utilization
    performance_score = 100 - (inference_time * 0.001 + token_usage * 0.1 + memory_usage_percent * 0.5)
    print("Before: ",performance_score)
    performance_score = max(0, min(performance_score, 100))  # Ensure score is between 0 and 100
    print("After: ",performance_score)
    print("Overall Performance Score:", round(performance_score, 2))
    print()
    # Explanation for each metric
    print("Performance Criteria Explanations:")
    print()
    print("Inference Time: Time taken by the model to generate a response.")
    print("Token Usage: Approximate token count based on word count.")
    print("Memory Utilization: Percentage of system memory used during inference.")
    print("Overall Performance Score: Calculated score based on all performance metrics.")
    print()
    print("****************************************************************************************************")

# Streamlit UI
st.set_page_config(page_title="Generate Blogs",
                   page_icon='🤖',
                   layout='centered',
                   initial_sidebar_state='collapsed')

st.header("🌏 Bloggenesis 🤖")
st.header("☘️🌿🌏 454 🪴 486 🪴 519 🪴 525 🌏🌿☘️")

input_text = st.text_input("Enter the Blog Topic")

# Creating two more columns for additional fields
col1, col2 = st.columns([5, 5])

with col1:
    no_words = st.text_input('No of Words')
with col2:
    blog_style = st.selectbox('Writing the blog for',
                              ('Researcher', 'Data Scientist', 'Common People','student'), index=0)

submit = st.button("Generate")



# Final response
# inference_time = 0
# token_usage = 0

if submit:
    response = getLLamaresponse(input_text, no_words, blog_style)
    st.write(response[0])
    evaluate_performance(response[1], response[2])
    # if st.button("click"):
    #     st.write(evaluate_performance(response[1], response[2]))
# print("Outer_",e_p)       
    


