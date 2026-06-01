from dotenv import load_dotenv
from openai import OpenAI
from validations import validate_sql
from prompts import system_prompt, reinforncement_prompt
import logging
import json 

load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

client = OpenAI()

system_prompt = system_prompt

def ask_chatgpt(user_question):
    
    response = client.responses.create(
        model="gpt-4.1-mini",
        temperature=0,
        input=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_question
            }
        ]
    )

    return response.output_text



def ask_chatgpt_validated(user_question: str, max_retries: int = 2) -> dict:

    logger.info(
        f"ask_chatgpt_validated called with user_question: {user_question[:100]}..."
    )

    def call_model(user_prompt: str) -> dict:

        resp = client.responses.create(
            model="gpt-4.1-mini",
            temperature=0,
            input=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ]
        )

        raw_response = resp.output_text

        logger.info(f"Raw model response: {raw_response}")

        try:
            return json.loads(raw_response)

        except json.JSONDecodeError:

            logger.error("Model returned invalid JSON")

            raise ValueError("Invalid JSON returned by model")

    current_prompt = user_question

    for attempt in range(max_retries + 1):

        logger.info(
            f"--- Attempt {attempt + 1}/{max_retries + 1} ---"
        )

        result = call_model(current_prompt)

        request_type = result.get("request_type")
        narration = result.get("narration", "")
        sql = result.get("sql", "")

        logger.info(f"Request Type: {request_type}")

        # FORBIDDEN requests never reach SQL validation
        if request_type == "FORBIDDEN":

            logger.info(
                "Forbidden request detected. Returning narration only."
            )

            return {
                "request_type": "FORBIDDEN",
                "narration": narration,
                "sql": ""
            }

        try:

            logger.info(f"Validating SQL: {sql}")

            validate_sql(sql)

            logger.info("✓ SQL validation passed")

            return {
                "request_type": "READ",
                "narration": narration,
                "sql": sql
            }

        except ValueError as e:

            logger.warning(f"✗ Validation failed: {e}")

            if attempt == max_retries:
                raise

            current_prompt = f"""
            {reinforncement_prompt}

            IMPORTANT:
            Return valid JSON only.

            User request:
            {user_question}
            """