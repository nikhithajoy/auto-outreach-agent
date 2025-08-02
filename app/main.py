from langchain_community.document_loaders import WebBaseLoader
from app.db import PortfolioDB
from app.email_generator import ColdEmailGenerator
from app.utils import setup_logger

logger = setup_logger("Main")

def main():
    try:
        logger.info("Loading webpage content")
        loader = WebBaseLoader("https://careers.nike.com/retail-lead/job/R-63690")
        page_content = loader.load().pop().page_content
        logger.info("Web page content loaded")

        portfolio_db = PortfolioDB()
        portfolio_db.load_data_to_chroma()

        generator = ColdEmailGenerator()
        job = generator.extract_job_description(page_content)
        logger.debug(f"Job JSON: {job}")

        links = portfolio_db.query_links(str(job))
        logger.debug(f"Portfolio Links: {links}")

        email = generator.generate_email(job, links)

        print("\n📩 Generated Cold Email:\n")
        print(email)

    except Exception as e:
        logger.exception("Unhandled exception occurred in main")

if __name__ == "__main__":
    main()
