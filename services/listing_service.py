
import requests
import re
import os

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

session = requests.Session()


# ----------------------------------
# 1. Clean SEO Keywords
# ----------------------------------

def clean_keywords(text):

    keywords = [
        item.strip()
        for item in text.split(",")
        if item.strip()
    ]

    unique = []
    seen = set()

    for keyword in keywords:

        key = keyword.lower()

        if key not in seen:
            seen.add(key)
            unique.append(keyword)

        if len(unique) == 8:
            break

    return ", ".join(unique)


# ----------------------------------
# 2. Extract Sections
# ----------------------------------

def extract_section(text, heading, next_heading=None):

    pattern = (
        re.escape(heading)
        + r"\s*(.*?)"
    )

    if next_heading:
        pattern += (
            r"(?="
            + re.escape(next_heading)
            + r"|$)"
        )
    else:
        pattern += r"$"

    match = re.search(
        pattern,
        text,
        re.IGNORECASE | re.DOTALL
    )

    return match.group(1).strip() if match else ""


# ----------------------------------
# 3. Validate Generated Listing
# ----------------------------------

def validate_listing(result, product_details):

    warnings = []

    title = extract_section(
        result,
        "PRODUCT TITLE:",
        "PRODUCT DESCRIPTION:"
    )

    description = extract_section(
        result,
        "PRODUCT DESCRIPTION:",
        "KEY FEATURES:"
    )

    features = extract_section(
        result,
        "KEY FEATURES:",
        "SEO KEYWORDS:"
    )

    keywords = extract_section(
        result,
        "SEO KEYWORDS:"
    )

    # Check required sections

    sections = {
        "Product Title": title,
        "Product Description": description,
        "Key Features": features,
        "SEO Keywords": keywords
    }

    for name, content in sections.items():

        if not content:
            warnings.append(f"Missing {name} section.")

    # Check description length

    if description:

        word_count = len(description.split())

        if not 50 <= word_count <= 70:
            warnings.append(
                f"Description contains {word_count} words. "
                "Expected 50-70 words."
            )

    # Check exactly five features

    if features:

        feature_lines = [
            line for line in features.splitlines()
            if re.match(r"^\s*[-*•]\s+", line)
        ]

        if len(feature_lines) != 5:
            warnings.append(
                f"Found {len(feature_lines)} features. "
                "Expected exactly 5."
            )

    # Check SEO keyword count

    if keywords:

        keyword_list = [
            item.strip()
            for item in keywords.split(",")
            if item.strip()
        ]

        if not 5 <= len(keyword_list) <= 8:
            warnings.append(
                "SEO keywords should contain 5-8 items."
            )

        if len(set(k.lower() for k in keyword_list)) != len(keyword_list):
            warnings.append("Duplicate SEO keywords detected.")

    # Check numerical specifications

    # Every numerical specification in the output
    # should be supported by the product input.

    input_numbers = set(
        re.findall(r"\b\d+(?:\.\d+)?\s*[a-zA-Z]*", product_details.lower())
    )

    output_numbers = set(
    re.findall(
        r"\b\d+(?:\.\d+)?\s*[a-zA-Z]*",
        (title + " " + description + " " + features).lower()
    )
)
    )

    unsupported_numbers = output_numbers - input_numbers

    if unsupported_numbers:

        warnings.append(
            "Verify these numerical specifications: "
            + ", ".join(sorted(unsupported_numbers))
        )

    # Check potentially unsupported promotional claims

    risky_phrases = [
        "unparalleled",
        "cutting-edge",
        "best in class",
        "industry-leading",
        "waterproof",
        "all-day battery",
        "long-lasting battery",
        "military-grade"
    ]

    input_lower = product_details.lower()
    result_lower = description.lower()

    for phrase in risky_phrases:

        if phrase in result_lower and phrase not in input_lower:

            warnings.append(
                f"Verify unsupported claim: {phrase}"
            )

    return warnings


# ----------------------------------
# 4. Format Final Listing
# ----------------------------------

def format_listing(result, product_details):

    result = result.strip()

    # Remove markdown formatting

    result = re.sub(
        r"\*\*(.*?)\*\*",
        r"\1",
        result
    )

    result = result.replace("###", "").replace("##", "")

    # Normalize headings

    headings = [
        "PRODUCT TITLE:",
        "PRODUCT DESCRIPTION:",
        "KEY FEATURES:",
        "SEO KEYWORDS:"
    ]

    for heading in headings:

        result = re.sub(
            rf"(?i)\s*{re.escape(heading)}\s*",
            "\n\n" + heading + "\n",
            result
        )

    result = re.sub(r"\n{3,}", "\n\n", result)

    # Clean SEO keywords

    keywords = extract_section(
        result,
        "SEO KEYWORDS:"
    )

    if keywords:

        result = re.sub(
            r"(?is)SEO KEYWORDS:.*$",
            "SEO KEYWORDS:\n" + clean_keywords(keywords),
            result
        )

    # Run validation

    warnings = validate_listing(result, product_details)

    if warnings:

        result += "\n\nQUALITY CHECK:\n"

        for warning in warnings:

            result += "- " + warning + "\n"

    else:

        result += "\n\nQUALITY CHECK: All automatic checks passed."

    return result.strip()


# ----------------------------------
# 5. Generate AI Listing
# ----------------------------------

def generate_listing(product_details):

    if not product_details or not product_details.strip():

        return "Please enter product details."

    prompt = f"""
/no_think

You are a professional e-commerce product listing generator.

Use ONLY the following product information:

{product_details}

Generate exactly these four sections:

PRODUCT TITLE:
One attractive, SEO-friendly product title.

PRODUCT DESCRIPTION:
Write 50-70 words.
Use simple professional language.
Mention only supported product information.
Do not invent benefits or specifications.

KEY FEATURES:
Write exactly 5 bullet points.
Use only provided information.
Do not repeat features.

SEO KEYWORDS:
Write 5-8 relevant keywords separated by commas.
Avoid duplicate keywords.

STRICT RULES:

1. Never invent product specifications.
2. Do not assume missing product details.
3. Avoid unsupported promotional claims.
4. Never invent battery performance or product quality.
5. Do not add introductory or concluding statements.
6. Follow the exact section headings.
7. Do not use standalone numbers as keywords.

Generate the final listing.
"""

    
    try:

        if not GEMINI_API_KEY:
            return "AI Error: Gemini API key is missing."

        response = session.post(
            GEMINI_URL,
            headers={
                "x-goog-api-key": GEMINI_API_KEY,
                "Content-Type": "application/json"
            },
            json={
                "contents": [
                    {
                        "parts": [
                            {"text": prompt}
                        ]
                    }
                ],
                "generationConfig": {
                "maxOutputTokens": 2048
                }
                
            },
            timeout=180
        )

        response.raise_for_status()

        data = response.json()

        result = data["candidates"][0]["content"]["parts"][0]["text"].strip()

        if not result:
            return "AI Error: Empty response received."

        return format_listing(result, product_details)

    except requests.Timeout:
        return "AI Error: Generation timed out."

    except requests.HTTPError as e:
        return f"Gemini API Error: {e.response.text[:500]}"

    except requests.RequestException as e:
        return f"AI Error: {str(e)}"

    except (ValueError, KeyError, IndexError, TypeError):
        return "AI Error: Invalid Gemini response."
