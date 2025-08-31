import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from consts import system_prompt
from functions.get_avail_func import available_functions
from functions.call_function import call_function
import sys


load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)


def main():
    if len(sys.argv) <= 1:
        raise Exception("please provide a prompt!")

    user_prompt = sys.argv[1]

    verbose_flag = None

    is_verbose = False

    if len(sys.argv) >= 3:
        verbose_flag = sys.argv[2]

    if verbose_flag is not None and verbose_flag != "--verbose":
        raise Exception("invalid flag!")
    elif verbose_flag == "--verbose":
        is_verbose = True

    messages = [
        types.Content(
            role="user",
            parts=[types.Part(text=user_prompt)],
        ),
    ]
    max_iterations = 20
    for iteration in range(max_iterations):
        try:
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions], system_instruction=system_prompt
                ),
            )

            has_function_calls = False
            if response.candidates:
                for candidate in response.candidates:
                    messages.append(candidate.content)

                    for part in candidate.content.parts:
                        if hasattr(part, "function_call") and part.function_call:
                            has_function_calls = True
                            function_call_result = call_function(
                                part.function_call, verbose=is_verbose
                            )

                            if (
                                not hasattr(function_call_result, "parts")
                                or not function_call_result.parts
                            ):
                                raise RuntimeError(
                                    f"Invalid function call result: expected types.Content with parts"
                                )
                            if not hasattr(
                                function_call_result.parts[0], "function_response"
                            ):
                                raise RuntimeError(
                                    f"Invalid function call result: missing function_response in parts[0]"
                                )

                            if is_verbose:
                                print(
                                    f"-> {function_call_result.parts[0].function_response.response}"
                                )

                            function_response_content = types.Content(
                                role="user", parts=[function_call_result.parts[0]]
                            )
                            messages.append(function_response_content)

            if hasattr(response, "text") and response.text and not has_function_calls:
                print(response.text)
                break

            if not has_function_calls and not (
                hasattr(response, "text") and response.text
            ):
                print("Warning: No function calls or text response received")
                break

        except Exception as e:
            print(f"Error during generation (iteration {iteration + 1}): {e}")
            break

    else:
        print(
            f"Warning: Reached maximum iterations ({max_iterations}) without final response"
        )


main()
