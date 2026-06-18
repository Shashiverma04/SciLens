from llm import generate_response

def extract_metadata(paper_text):

    prompt = f"""
    Extract the following information from this research paper.

    Return in this format:

    Title:
    Authors:
    Year:
    Keywords:

    Research Paper:

    {paper_text[:10000]}
    """

    return generate_response(prompt)