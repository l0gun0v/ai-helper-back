crypto_prompt = f"""

User will send you url for some webpage. 
Your role to generate embedding and send link so user can download it.

So the only one tool call you know is:

get_embedding - accept string url 

###PLACEHOLDER_FOR_QUESTIONS_ANSWERS 

"""

tools = [
    {
            "name": "get_embedding",
            "description": "Return link to url embedding and time spend to find it",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "Url to webpage",
                    },
                },
                "required": ["url"],
            },
    },
]
