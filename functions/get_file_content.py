import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Read file contents in the specified directory along with the size, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file to read contents from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_file_content(working_directory, file_path):
    try:
        working_dir = os.path.abspath(working_directory)
        target_dir = os.path.abspath(os.path.join(working_directory, file_path))
        common_path = os.path.commonpath([working_dir, target_dir])
        if common_path != working_dir:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_dir):
            return f'Error: File not found or is not a regular file: "{file_path}"'

        MAX_CHARS = 10000
        FILE_SIZE = os.path.getsize(target_dir)

        with open(target_dir, "r") as f:
            file_content_string = f.read(MAX_CHARS)
            if FILE_SIZE > MAX_CHARS:
                file_content_string += (
                    f'\n...File "{file_path}" truncated at 10000 characters'
                )

        return file_content_string

    except Exception as e:
        return f"Error: {str(e)}"
