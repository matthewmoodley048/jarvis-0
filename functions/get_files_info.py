import os
from google.genai import types


schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)


def get_files_info(working_directory, directory="."):
    working_dir = os.path.abspath(working_directory)
    target_dir = os.path.abspath(os.path.join(working_directory, directory))

    common_path = os.path.commonpath([working_dir, target_dir])

    if common_path != working_dir:
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

    if not os.path.isdir(target_dir):
        return f'Error: "{directory}" is not a directory'

    try:
        items = os.listdir(target_dir)
        listing_lines = []

        for item in sorted(items):
            item_path = os.path.join(target_dir, item)
            is_dir = os.path.isdir(item_path)
            try:
                file_size = os.path.getsize(item_path)
            except OSError:
                file_size = 0  # Or "unknown"
            listing_lines.append(
                f" - {item}: file_size={file_size} bytes, is_dir={is_dir}"
            )

        return "\n".join(listing_lines)

    except PermissionError:
        return f'Error: Permission denied accessing "{directory}"'
    except OSError as e:
        return f'Error: Unable to read directory "{directory}": {e}'
