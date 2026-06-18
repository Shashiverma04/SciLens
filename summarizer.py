from llm import generate_response

def summarize_chunk(chunk):

    prompt = f"""
    Summarize this section of a research paper.

    Focus on:
    - Important ideas
    - Methods
    - Results

    Text:

    {chunk}
    """

    return generate_response(prompt)