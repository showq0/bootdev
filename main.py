import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types

from prompt import system_prompt
from functions.available_functions import available_functions
from functions.call_function import call_function

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
get_file_info = "get_file_content"

def main():
    if api_key is None:
        raise RuntimeError("GEMINI_API_KEY Not Found")

    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str)
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    messages: list[types.Content] = [
        types.Content(
            role="user",
            parts=[types.Part(text=args.user_prompt)]
        )
    ]

    for _ in range(20):

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=messages,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0,
                tools=[available_functions],
            ),
        )
        if response.candidates:
            for candidate in response.candidates:
                print(candidate,"||")
                messages.append(candidate.content)

        function_results = []

        if response.function_calls:
            for function_call in response.function_calls:

                if args.verbose:
                    print(f"- {function_call.name} \n{ get_file_info}")

                function_call_result = call_function(function_call, args.verbose)

                part = function_call_result.parts[0]

                if args.verbose:
                    print(f"-> {part.function_response.response}")

                function_results.append(part)
                

            messages.append(
                types.Content(role="tool", parts=function_results)
            )


        print(response.text)
        break

    else:
        print("Error: model did not produce a final response within the iteration limit.")
        exit(1)


if __name__ == "__main__":
    main()