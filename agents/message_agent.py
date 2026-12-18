
def create_listing_prompt(product_details):
    """
    Create an AI prompt for generating
    professional e-commerce product listings.
    """

    prompt = f"""
    You are an expert e-commerce product listing writer.

    Based on the following product details,
    generate a professional product listing.

    Product Details:
    {product_details}

    Generate the following:

    1. Product Title
    2. Product Description
    3. Key Features (at least 5)
    4. Suggested Product Category
    5. SEO Keywords
    6. Marketing Highlights

    Instructions:
    - Use simple and attractive language.
    - Make the description professional.
    - Highlight the product benefits.
    - Do not invent specifications that are not provided.

    Format the output clearly.
    """

    return prompt


def format_listing_response(response):
    """
    Format the generated AI response.
    """

    return {
        "status": "success",
        "listing": response
    }
