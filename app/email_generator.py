import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.utils import setup_logger

logger = setup_logger("ColdEmailGenerator")

class ColdEmailGenerator:
    def __init__(self):
        logger.info("Initializing ColdEmailGenerator")
        load_dotenv()
        groq_api_key = os.getenv("GROQ_API_KEY")
        if not groq_api_key:
            logger.critical("Missing GROQ_API_KEY in .env")
            raise EnvironmentError("GROQ_API_KEY not found.")

        self.llm = ChatGroq(
            temperature=0,
            groq_api_key=groq_api_key,
            model_name="llama3-70b-8192"
        )
        self.json_parser = JsonOutputParser()
        logger.info("LLM initialized with LLaMA3 model")

    def extract_job_description(self, page_data: str) -> dict:
        logger.info("Invoking LLM to extract job description")
        prompt = PromptTemplate.from_template("""
        ### SCRAPED TEXT FROM WEBSITE:
        {page_data}
        ### INSTRUCTION:
        Extract the job posting and return JSON: 'role', 'experience', 'skills', 'description'.
        ### VALID JSON:
        """)
        chain = prompt | self.llm
        response = chain.invoke({"page_data": page_data})
        try:
            job_json = self.json_parser.parse(response.content)
            logger.info("Job description successfully parsed")
            return job_json
        except Exception as e:
            logger.error("Failed to parse job description", exc_info=True)
            raise

    def generate_email(self, job_json: dict, link_list: list) -> str:
        logger.info("Generating cold email from job description and portfolio links")
        prompt = PromptTemplate.from_template("""
        ### JOB DESCRIPTION:
        {job_description}

        ### INSTRUCTION:
        You are Ethen, a BDE at ABC Solutions — an AI SaaS company.
        Write a professional cold email highlighting ABC's capabilities.
        Include relevant examples from: {link_list}

        ### EMAIL:
        """)
        chain = prompt | self.llm
        response = chain.invoke({
            "job_description": str(job_json),
            "link_list": "\n".join(link_list)
        })
        logger.info("Cold email successfully generated")
        return response.content
