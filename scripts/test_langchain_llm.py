"""Test PromptTemplate -> local LangChain LLM -> string parser."""

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from ai.langchain_llm import get_langchain_llm

prompt = PromptTemplate.from_template("Answer in one short sentence. Question: {question}\nAnswer:")
chain = prompt | get_langchain_llm() | StrOutputParser()
print(chain.invoke({"question": "Why should I take medicine on time?"}))
print("LANGCHAIN LLM TEST PASSED")
