from openai import OpenAI
import os
from dotenv import load_dotenv
import base64


load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY")
)

MODEL_NAME = "deepseek/deepseek-chat-v3-0324"

def generate_response(prompt):

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_tokens=1000
    )

    return response.choices[0].message.content

def explain_figure(image_path):

    with open(image_path, "rb") as image_file:

        image_base64 = base64.b64encode(
            image_file.read()
        ).decode("utf-8")

    response = client.chat.completions.create(

        model="qwen/qwen3-vl-32b-instruct",

        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """
                        Explain this figure from a research paper.

                        Include:
                        1. What the figure shows
                        2. Important components
                        3. Main takeaway
                        4. Simple explanation for students
                        """
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url":
                            f"data:image/png;base64,{image_base64}"
                        }
                    }
                ]
            }
        ]
    )

    return (
        response
        .choices[0]
        .message
        .content
    )